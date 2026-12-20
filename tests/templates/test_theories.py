import dataclasses
import re
import subprocess
import sys
from pathlib import Path

import pytest

from dumbo_asp.primitives import theories
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.rules import SymbolicRule
from dumbo_asp.primitives.templates import Template

SCHEDULE = """
__theory__(dl).
task(a;b). duration(a,3). duration(b,2). before(a,b).
&diff{ end(T) - start(T) } <= D :- duration(T,D).
&diff{ start(T) - end(T) } <= -D :- duration(T,D).
&diff{ 0 - start(T) } <= 0 :- task(T).
&diff{ end(X) - start(Y) } <= 0 :- before(X,Y).
"""


def outcomes(program: str, **kwargs):
    return [(outcome.test, outcome.kind, outcome.passed) for outcome in
            Template.test_program(SymbolicProgram.parse(program), **kwargs)]


def failure(program: str, **kwargs) -> str:
    return next(outcome.failure for outcome in Template.test_program(SymbolicProgram.parse(program), **kwargs)
                if not outcome.passed)


def test_values_of_theory_variables():
    assert outcomes(SCHEDULE + """
__test__("values").
    __expect_value__(start(a), 0).
    __expect_value__(end(b), 5).
    __expect_true__(__value__(start(b), 3)).
__end_test__.
__test__("values are not part of the models").
    __expect_model__(task(a), task(b), duration(a,3), duration(b,2), before(a,b)).
__end_test__.
__test__("unless projected").
    __project__(__value__).
    __expect_model__(__value__(start(a),0), __value__(end(a),3), __value__(start(b),3), __value__(end(b),5)).
__end_test__.
""") == [("values", "", True), ("values are not part of the models", "", True), ("unless projected", "", True)]


def test_wrong_value():
    assert "expected __value__(start(b),4) in every answer set" in failure(SCHEDULE + """
__test__. __expect_value__(start(b), 4). __end_test__.
""")


def test_theory_constraints_make_the_program_unsatisfiable():
    assert outcomes(SCHEDULE + """
__test__. &diff{ end(b) - 0 } <= 4. __expect__(unsat). __end_test__.
""") == [("#1", "", True)]


def test_incremental_program_with_a_theory():
    assert outcomes(SCHEDULE + """
__test__.
    #program check(t).
    #external query(t).
    &diff{ end(b) - 0 } <= t :- query(t).
    __expect_horizon__(5).
__end_test__.
""") == [("#1", "", True)]


def test_theory_in_a_worker_process():
    assert outcomes(SCHEDULE + """
__test__. __timeout__(30). __expect_value__(end(b), 5). __end_test__.
""") == [("#1", "", True)]


def test_theory_atoms_need_a_theory():
    message = failure(SCHEDULE.replace("__theory__(dl).", "") + "__test__. __expect__(sat). __end_test__.")
    assert "the program has theory atoms, but no theory" in message


def test_one_theory_per_test():
    message = failure("__theory__(dl). __theory__(lpx).\n__test__. __expect__(sat). __end_test__.")
    assert "a test can use one theory, but it needs dl, lpx" in message


def test_unknown_theory():
    with pytest.raises(ValueError, match="unknown theory smt"):
        Template.expand_program(SymbolicProgram.parse("__theory__(smt)."))


def test_missing_theory_package(monkeypatch):
    monkeypatch.setitem(theories.THEORIES, "dl", ("no_such_module", "Theory", "clingo-dl"))
    test = Template.test_program(SymbolicProgram.parse(SCHEDULE + "__test__. __expect__(sat). __end_test__."))[0]
    assert test.kind == "__theory__"
    assert "the theory dl needs the package clingo-dl: install it, or dumbo-asp[dl]" in test.failure


def test_clingcon_enumerates_assignments():
    assert outcomes("""
__theory__(clingcon).
&dom{ 1..2 } = x.
&dom{ 1..2 } = y.
&distinct{ x; y }.
__test__.
    __project__(__value__).
    __expect_models__(2).
    __expect_answer_set__(__value__(x,1), __value__(y,2)).
    __expect_no_answer_set__(__value__(x,1), __value__(y,1)).
__end_test__.
__test__("a missing assignment").
    __project__(__value__).
    __expect_answer_set__(__value__(x,1), __value__(y,1)).
__end_test__.
""") == [("#1", "", True), ("a missing assignment", "__expect_answer_set__", False)]


def test_rational_values_are_strings():
    assert outcomes("""
__theory__(lpx).
&sum{ 3*x } <= 1.
&sum{ 3*x } >= 1.
__test__. __expect_value__(x, "1/3"). __end_test__.
""") == [("#1", "", True)]


def test_theory_variables_of_a_rule():
    rule = SymbolicRule.parse(":- &sum{ 2*x; y : p(y) } > end(f(a)).")
    assert [f"{variable.name}/{variable.arity}" for variable in rule.theory_variables] == ["x/0", "y/0", "end/1"]
    assert rule.has_theory_atoms
    assert not SymbolicRule.parse("a :- b.").has_theory_atoms
    assert str(rule.apply_theory_variable_renaming({"end": "finish", "y": "z", "p": "q", "f": "g"})) == \
        "#false :- &sum { (2 * x); z: p(y) } > finish(f(a))."


DL_TEMPLATE = """
__template__("@test/dl").
    __doc__("Some doc.").
    __topic__("scheduling").
    __theory__(dl).
    __input__(task, 1, "the tasks").
    __variable__(start, 1, "the start times").
    __example__.
        task(a).
        __apply_template__("@test/dl").
        __expect_value__(start(a), 0).
    __end_example__.
    &diff{ 0 - start(T) } <= 0 :- task(T).
    &diff{ start(T) - __shadow(T) } <= 0 :- task(T).
__end__.
"""


def test_theory_variables_are_mapped_and_local_ones_renamed():
    program, used, _ = Template.expand_program_with_theories(SymbolicProgram.parse(DL_TEMPLATE + """
job(a).
__apply_template__("@test/dl", (task, job), (start, begins)).
__apply_template__("@test/dl", (task, job)).
"""))
    assert used == ("dl",)
    rules = [str(rule) for rule in program if "&diff" in str(rule)]
    assert "begins(T)" in rules[0] and "begins(T)" in rules[1]
    assert "start(T)" in rules[2] and "start(T)" in rules[3]
    shadows = {variable.name for rule in program for variable in rule.theory_variables
               if variable.name.startswith("__shadow")}
    assert len(shadows) == 2


def test_user_templates_with_theories_are_tested_with_them():
    assert outcomes(DL_TEMPLATE) == [("example", "", True)]


def test_lint_of_theory_variables():
    _, templates = Template.expand_program(SymbolicProgram.parse(DL_TEMPLATE.replace(
        '__variable__(start, 1, "the start times").', '__variable__(begin, 1, "the start times").').replace(
        "__theory__(dl).", "")), return_templates=True)
    assert templates["@test/dl"].lint() == (
        "start/1 is a theory variable not declared by __variable__",
        "begin/1 is declared by __variable__ but not used in theory atoms",
        "theory atoms without a theory: add __theory__(dl), __theory__(clingcon) or __theory__(lpx)",
    )


def test_names_in_metadata_can_be_constants_or_strings():
    _, templates = Template.expand_program(SymbolicProgram.parse(DL_TEMPLATE.replace(
        '__input__(task, 1,', '__input__("task", 1,')), return_templates=True)
    assert templates["@test/dl"].lint() == ()
    with pytest.raises(ValueError, match="Expected a name"):
        Template.expand_program(SymbolicProgram.parse(DL_TEMPLATE.replace("__input__(task,", "__input__(f(x),")))


def test_templates_applying_a_theory_template_need_its_theory():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/plan").
    __apply_template__("@dumbo/dl task times").
__end__.
"""), return_templates=True)
    assert templates["@test/plan"].theories == ("dl",)
    assert "__theory__(dl)." in str(templates["@test/plan"])


def test_describe_and_search_show_theories_and_variables():
    assert "Theory: dl" in Template.describe("@dumbo/dl task times")
    assert "variables start/1, end/1" in Template.search("dl task times")


def test_readme_theory_example():
    readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()
    match = re.search(r"### External theories\n.*?```\n(.*?)```", readme, re.DOTALL)
    assert match
    assert outcomes(match.group(1)) == [("b first", "", True)]


def test_expanded_program_runs_with_the_theory_solver(tmp_path):
    program = Template.expand_program(SymbolicProgram.parse("""
job(a). job(b). len(a,3). len(b,2). first(a,b).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
__apply_template__("@dumbo/dl task precedences", (before, first)).
    """))
    (tmp_path / "schedule.lp").write_text(str(program))
    result = subprocess.run([sys.executable, "-m", "clingodl", str(tmp_path / "schedule.lp")],
                            capture_output=True, text=True)
    assert "SATISFIABLE" in result.stdout
    assert "start(b)=3" in result.stdout


def test_clingcon_objectives_keep_only_optimal_answer_sets():
    assert outcomes("""
__theory__(clingcon). &dom{1..5} = x. &maximize{ x }.
__test__. __expect_value__(x, 5). __project__(__value__). __expect_models__(1). __end_test__.
""") == [("#1", "", True)]
    assert outcomes("""
__theory__(clingcon). &dom{1..5} = x. &minimize{ x }. {p}. &sum{ x } >= 3 :- p.
__test__. __expect_value__(x, 1). __expect_false__(p). __end_test__.
""") == [("#1", "", True)]


def test_clingcon_answer_sets_are_enumerated_by_boolean_part_unless_values_are_compared():
    assert outcomes("""
__theory__(clingcon). &dom{1..20000} = x. {p}.
__test__. __expect_models__(2). __expect_possible__(p). __end_test__.
""") == [("#1", "", True)]
    assert outcomes("""
__theory__(clingcon). &dom{1..3} = x. {p}.
__test__. __project__(__value__, p). __expect_models__(6). __end_test__.
""") == [("#1", "", True)]


def test_a_program_with_its_own_theory_needs_no_theory():
    program = """
#theory t { term { }; &a/0 : term, any }. &a{ x }.
__test__. __expect__(sat). __end_test__.
"""
    assert outcomes(program, lint=False) == [("#1", "", True)]
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("own theory").
    __doc__("A theory of its own.").
    #theory t { term { }; &a/0 : term, any }.
    &a{ x }.
__end__.
"""), return_templates=True)
    assert not any("theory" in message for message in templates["own theory"].lint())


def test_input_files_with_theory_atoms_need_a_theory(tmp_path):
    (tmp_path / "in.lp").write_text("&diff{ 0 - y } <= -7.\n")
    program = '__test__. __input_file__("in.lp"). __expect__(sat). __end_test__.'
    assert outcomes(program, base_path=tmp_path) == [("#1", "__theory__", False)]
    assert outcomes("__theory__(dl). " + program, base_path=tmp_path) == [("#1", "", True)]


def test_failures_of_expect_value_show_the_value():
    assert "found __value__(x,2)" in failure("""
__theory__(clingcon). &dom{2..2} = x.
__test__. __expect_value__(x, 1). __end_test__.
""")


def test_expect_value_takes_values_as_written():
    assert 'write rationals as strings, as "1/3"' in failure("""
__theory__(lpx). &sum{ 3*x } = 1.
__test__. __expect_value__(x, 1/3). __end_test__.
""")


def test_theory_variables_with_primes_and_arity_in_mapping():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("t").
    __theory__(dl).
    &diff{ clue'(T) - 0 } <= 5 :- task(T).
    &diff{ x(T) - 0 } <= 5 :- task(T).
__end__.
"""), return_templates=True)
    program = str(templates["t"].instantiate(**{"clue'": Predicate.parse("z"), "x/1": Predicate.parse("y")}))
    assert "z(T)" in program and "y(T)" in program and "clue'" not in program


def test_constants_are_not_theory_variables():
    rule = SymbolicRule.parse("#const n=3.")
    assert rule.constant_names == ("n",)
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("t").
    __doc__("A domain.").
    __theory__(clingcon).
    __variable__(x, 0, "the variable").
    #const n=3.
    &dom{ 1..n } = x.
__end__.
"""), return_templates=True)
    assert not any("n/0" in message for message in templates["t"].lint())
    program = str(templates["t"].instantiate(n=Predicate.parse("m"), x=Predicate.parse("y")))
    assert "#const n = 3." in program and "(1 .. n)" in program and "= y." in program


def test_lint_reports_templates_needing_two_theories():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("two").
    __doc__("Two theories.").
    __apply_template__("@dumbo/dl task times").
    __apply_template__("@dumbo/csp all different").
__end__.
"""), return_templates=True)
    assert any("a test can use only one" in message for message in templates["two"].lint())


def test_catalogue_shows_the_theory():
    assert "theory dl" in Template.search("dl task times")


def test_dl_no_overlapping_tasks_of_duration_zero():
    assert outcomes("""
job(a;b;c). len(a,0). len(b,0). len(c,0). on(a,m). on(b,m). on(c,m).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
__apply_template__("@dumbo/dl no overlapping tasks", (uses, on)).
__test__. __project__(ordered). __expect_models__(6). __end_test__.
""") == [("#1", "", True)]


def test_expect_no_answer_set_with_values():
    assert outcomes(SCHEDULE + """
__test__("no such values"). __expect_no_answer_set__(__value__(start(b), 0)). __end_test__.
__test__("these values").
    __expect_no_answer_set__(__value__(start(a), 0), __value__(end(a), 3), __value__(start(b), 3), __value__(end(b), 5)).
__end_test__.
""") == [("no such values", "", True), ("these values", "__expect_no_answer_set__", False)]


def test_values_cannot_be_decided_beyond_the_enumeration_cap(monkeypatch):
    monkeypatch.setattr(Template, "MAX_TEST_ANSWER_SETS", 3)
    assert "cannot be decided" in failure("""
__theory__(clingcon). &dom{1..10} = x.
__test__. __expect_answer_set__(__value__(x, 9)). __end_test__.
""")


STRICT_TEMPLATE = """
__template__("@test/positive").
    __doc__("`x` is positive.").
    __theory__(lpx, "--strict").
    __variable__(x, 0, "the variable").
    &sum{ x } > 0.
__end__.
"""


def test_theory_options():
    assert outcomes("""
__theory__(lpx, "--strict"). &sum{ x } > 0. &sum{ x } <= 1.
__test__. __expect_false__(__value__(x, 0)). __end_test__.
""") == [("#1", "", True)]
    assert outcomes("""
__theory__(lpx). &sum{ x } > 0.
__test__. __expect__(sat). __end_test__.
""") == [("#1", "error", False)]


def test_theory_options_of_templates_are_inherited():
    program, used, options = Template.expand_program_with_theories(SymbolicProgram.parse(STRICT_TEMPLATE + """
__template__("@test/outer").
    __apply_template__("@test/positive").
__end__.
__apply_template__("@test/outer").
"""))
    assert used == ("lpx",) and options == ("--strict",)
    _, templates = Template.expand_program(SymbolicProgram.parse(STRICT_TEMPLATE), return_templates=True)
    assert '__theory__(lpx, "--strict").' in str(templates["@test/positive"])
    assert outcomes(STRICT_TEMPLATE + """
__test__. __apply_template__("@test/positive"). __expect__(sat). __end_test__.
""", lint=False)[-1] == ("#1", "", True)


def test_describe_shows_theory_options(monkeypatch):
    original = Template.core_template
    with_options = dataclasses.replace(original("@dumbo/lpx maximize"), theory_options=("--strict",))
    monkeypatch.setattr(Template, "core_template",
                        lambda name: with_options if name == "@dumbo/lpx maximize" else original(name))
    assert "Theory: lpx (--strict)" in Template.describe("@dumbo/lpx maximize")


@pytest.mark.parametrize("declaration, error", [
    ('__theory__(lpx, strict).', "as strings"),
    ('__theory__(lpx, "strict").', "malformed theory option"),
    ('__theory__(dl, "--propagate=full", "--propagate=zero").', "conflicting theory options"),
])
def test_malformed_theory_options(declaration, error):
    with pytest.raises(ValueError, match=error):
        Template.expand_program_with_theories(SymbolicProgram.parse(declaration))


def test_options_rejected_by_the_theory():
    assert outcomes("""
__theory__(dl, "--no-such-option"). &diff{ x - 0 } <= 1.
__test__. __expect__(sat). __end_test__.
""") == [("#1", "__theory__", False)]
