import os
import re
import subprocess
import sys
from pathlib import Path

import clingo
import pytest

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

UUID = r"[0-9a-f]{8}_[0-9a-f]{4}_[0-9a-f]{4}_[0-9a-f]{4}_[0-9a-f]{12}"


def expand(program: str, **kwargs) -> SymbolicProgram:
    return Template.expand_program(SymbolicProgram.parse(program), **kwargs)


def optimum(program: SymbolicProgram) -> list[int]:
    control = clingo.Control(["--opt-mode=opt", "--warn=none"])
    control.add("base", [], str(program))
    control.ground([("base", [])])
    costs = []
    control.solve(on_model=lambda model: costs.append(list(model.cost)))
    return costs[-1]


# ---------------------------------------------------------------------------------------------------------------------
# statements inside and outside templates
# ---------------------------------------------------------------------------------------------------------------------

def test_weak_constraint_over_local_predicate_is_renamed():
    program = expand("""
__template__("penalize").
    __bad(X) :- selected(X), not good(X).
    :~ __bad(X). [1@1,X]
__end__.
__apply_template__("penalize", (selected, pick), (good, fine)).
    """, prefix="t")
    assert [str(rule) for rule in program] == [
        "__bad_t_2(X) :- pick(X); not fine(X).",
        ':~ __bad_t_2(X). [1@1,X,"__application_t_2"]',
    ]


def test_minimize_over_local_and_mapped_predicates_is_renamed():
    program = expand("""
__template__("cheap").
    __cost(X,C) :- selected(X), price(X,C).
    #minimize{ C,X : __cost(X,C); 1,X : selected(X), not price(X,_) }.
__end__.
__apply_template__("cheap", (selected, pick)).
    """, prefix="t")
    assert [str(rule) for rule in program] == [
        "__cost_t_2(X,C) :- pick(X); price(X,C).",
        ':~ __cost_t_2(X,C). [C@0,X,"__application_t_2"]',
        ':~ pick(X); not price(X,_). [1@0,X,"__application_t_2"]',
    ]


def test_directives_inside_templates_are_renamed():
    program = expand("""
__template__("show local").
    __x(X) :- input(X).
    #show __x/1.
    #show output(X) : __x(X).
    #defined input/1.
__end__.
__apply_template__("show local", (input, item)).
    """, prefix="t")
    assert [str(rule) for rule in program] == [
        "__x_t_2(X) :- item(X).",
        "#show __x_t_2/1.",
        "#show output(X) : __x_t_2(X).",
        "#defined item/1.",
    ]


def test_plain_program_with_directives_and_pools_is_unchanged():
    source = """
#const n = 2.
p(a;b).
-q(1).
{ s(X) : p(X) } = 1.
:~ s(X). [1@1,X]
#minimize{ 1,X : s(X) }.
#show s/1.
#external e.
#program other.
o.
    """
    program = expand(source)
    assert [str(rule) for rule in program] == [str(rule) for rule in SymbolicProgram.parse(source)]


def test_pools_and_aggregates_in_templates():
    program = expand("""
__template__("pick one").
    __option(a;b;c).
    { selected(X) : __option(X) } = 1.
    count(N) :- N = #count{ X : selected(X), __option(X) }.
__end__.
__apply_template__("pick one", (selected, chosen)).
    """, prefix="t")
    assert str(program) == "\n".join([
        "__option_t_2(a;b;c).",
        "1 = { chosen(X): __option_t_2(X) }.",
        "count(N) :- N = #count { X: chosen(X), __option_t_2(X) }.",
    ])


# ---------------------------------------------------------------------------------------------------------------------
# applications do not share cost tuples
# ---------------------------------------------------------------------------------------------------------------------

PENALIZE = """
__template__("penalize").
    :~ bad(X). [1@1,X]
__end__.
"""


def test_template_with_weak_constraint_applied_twice_adds_costs():
    program = expand(PENALIZE + """
a(1). b(1).
__apply_template__("penalize", (bad, a)).
__apply_template__("penalize", (bad, b)).
    """)
    assert optimum(program) == [2]


def test_same_mapping_applied_twice_adds_costs():
    program = expand(PENALIZE + """
a(1).
__apply_template__("penalize", (bad, a)).
__apply_template__("penalize", (bad, a)).
    """)
    assert optimum(program) == [2]


def test_two_templates_penalizing_the_same_tuple_add_costs():
    program = expand(PENALIZE + """
__template__("penalize too").
    #minimize{ 1@1,X : bad(X) }.
__end__.
a(1).
__apply_template__("penalize", (bad, a)).
__apply_template__("penalize too", (bad, a)).
    """)
    assert optimum(program) == [2]


def test_nested_applications_add_costs():
    program = expand(PENALIZE + """
__template__("penalize twice").
    :~ bad(X). [1@1,X]
    __apply_template__("penalize").
    __apply_template__("penalize").
__end__.
a(1).
__apply_template__("penalize twice", (bad, a)).
__apply_template__("penalize twice", (bad, a)).
    """)
    assert optimum(program) == [6]


def test_weak_constraints_of_the_program_are_not_changed():
    program = expand(PENALIZE + """
a(1).
:~ a(X). [1@1,X]
:~ a(X). [1@1,X]
__apply_template__("penalize", (bad, a)).
    """)
    assert ":~ a(X). [1@1,X]" in [str(rule) for rule in program]
    assert optimum(program) == [2]


def test_shared_costs():
    program = expand("""
__template__("penalize once").
    __shared_costs__.
    :~ bad(X). [1@1,X]
__end__.
a(1).
__apply_template__("penalize once", (bad, a)).
__apply_template__("penalize once", (bad, a)).
    """)
    assert optimum(program) == [1]
    assert '"__application_' not in str(program)


def test_shared_costs_must_be_in_a_template():
    with pytest.raises(ValueError):
        expand("__shared_costs__.")


def test_maximize_in_template_adds_costs():
    program = expand("""
__template__("reward").
    #maximize{ 1,X : good(X) }.
__end__.
a(1).
__apply_template__("reward", (good, a)).
__apply_template__("reward", (good, a)).
    """)
    assert optimum(program) == [-2]


# ---------------------------------------------------------------------------------------------------------------------
# reproducible local names
# ---------------------------------------------------------------------------------------------------------------------

SPANNING_TREE = """
road(1,2). road(2,3). road(1,3).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, road), (output, city)).
__apply_template__("@dumbo/spanning tree of undirected graph", (node, city), (link, road), (tree, built)).
__apply_template__("@dumbo/connected undirected graph", (node, city), (link, built)).
"""


def local_names(program: SymbolicProgram) -> set[str]:
    return set(re.findall(r"\b__[a-z]\w*", str(program))) - {"__debug__", "__debug_off__"}


def test_same_program_and_prefix_give_the_same_text():
    first = expand(SPANNING_TREE, prefix="p")
    second = expand(SPANNING_TREE, prefix="p")
    assert str(first) == str(second)
    assert not re.search(UUID, str(first))
    assert "__start_dumbo_" in str(first)


def test_same_program_and_prefix_give_the_same_text_in_another_process():
    script = (
        "from dumbo_asp.primitives.programs import SymbolicProgram\n"
        "from dumbo_asp.primitives.templates import Template\n"
        f"print(Template.expand_program(SymbolicProgram.parse({SPANNING_TREE!r}), prefix='p'), end='')\n"
    )
    # run where the tested dumbo_asp package is, so that the child process imports it (also when the tests
    # run from another directory, or dumbo_asp is not installed)
    import dumbo_asp
    root = Path(dumbo_asp.__file__).resolve().parent.parent
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(root), os.environ.get("PYTHONPATH", "")])}
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, cwd=root, env=env)
    assert result.returncode == 0, result.stderr
    assert result.stdout == str(expand(SPANNING_TREE, prefix="p"))


def test_prefix_names_are_numbered_in_order_of_application():
    program = expand("""
__template__("t").
    __x(X) :- a(X).
__end__.
__apply_template__("t").
__apply_template__("t").
    """, prefix="run")
    # run_1 is the static id of the template, applications are run_2 and run_3
    assert str(program) == "__x_run_2(X) :- a(X).\n__x_run_3(X) :- a(X)."


def test_different_prefixes_give_disjoint_local_names():
    first = local_names(expand(SPANNING_TREE, prefix="p"))
    second = local_names(expand(SPANNING_TREE, prefix="q"))
    assert first and second
    assert first.isdisjoint(second)


def test_without_prefix_local_names_are_unique():
    first = expand(SPANNING_TREE)
    second = expand(SPANNING_TREE)
    assert re.search(UUID, str(first))
    assert local_names(first).isdisjoint(local_names(second))


def test_auto_prefix():
    program = SymbolicProgram.parse(SPANNING_TREE)
    other = SymbolicProgram.parse(SPANNING_TREE + "road(3,4).\n")
    assert Template.auto_prefix(program) == Template.auto_prefix(SymbolicProgram.parse(SPANNING_TREE))
    assert Template.auto_prefix(program) != Template.auto_prefix(other)
    assert re.fullmatch(r"h[0-9a-f]{16}", Template.auto_prefix(program))
    assert str(expand(SPANNING_TREE, prefix="auto")) == str(expand(SPANNING_TREE, prefix="auto"))
    assert local_names(expand(SPANNING_TREE, prefix="auto")).isdisjoint(
        local_names(Template.expand_program(other, prefix="auto")))


def test_prefix_must_be_an_identifier_suffix():
    with pytest.raises(ValueError):
        expand(SPANNING_TREE, prefix="bad-prefix")


def test_application_ids_follow_the_prefix():
    program = expand(PENALIZE + """
__apply_template__("penalize", (bad, a)).
    """, prefix="p")
    assert str(program) == ':~ a(X). [1@1,X,"__application_p_2"]'


# ---------------------------------------------------------------------------------------------------------------------
# applications are facts
# ---------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("rule, name", [
    ('{__apply_template__("t")} = 1.', "__apply_template__"),
    ('{b; __apply_template__("t") : a}.', "__apply_template__"),
    ('b; __apply_template__("t").', "__apply_template__"),
    ('__apply_template__("t") : a.', "__apply_template__"),
    ('__apply_template__("t";"u").', "__apply_template__"),
    ('-__apply_template__("t").', "__apply_template__"),
    ('__template__("u"). {__apply_template__("t")}. __end__.', "__apply_template__"),
    ('{__template__("u")}.', "__template__"),
    ('__template__("u"). {__end__}. __end__.', "__end__"),
])
def test_applications_cannot_be_alternatives(rule, name):
    with pytest.raises(ValueError, match=f"{name} must be a fact, without alternatives"):
        expand(f'__template__("t"). q(X) :- p(X). __end__. a. {rule}')


def test_other_alternatives_are_unchanged():
    source = '{ __x(X) : p(X) } = 1. a; -b(1;2). c(1;2). &sum{ x } <= 1. b :- not __apply_template__("t").'
    program = SymbolicProgram.parse(source)
    assert [str(rule) for rule in Template.expand_program(program)] == [str(rule) for rule in program]
