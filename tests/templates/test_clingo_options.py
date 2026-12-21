import pytest

from dumbo_asp.cli import main
from dumbo_asp.primitives.clingo_options import resolve, suggestion
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

TEMPLATES = """
__template__("@t/a").
    __clingo_option__("--opt-strategy", "usc", 2).
    __clingo_option__("--heuristic", "Vsids").
    p.
__end__.
__template__("@t/b").
    __clingo_option__("--opt-strategy", "bb").
    __clingo_option__("--heuristic", "Berkmin").
    __apply_template__("@t/a").
    q.
__end__.
"""


def test_resolution_as_weak_constraints():
    assert resolve([suggestion("--opt-strategy", "usc", 2), suggestion("--opt-strategy", "bb")]) == \
        (("--opt-strategy=usc",), ())
    # the highest priority wins, whatever the weights at lower priorities
    assert resolve([suggestion("--heuristic", "Vsids", 9), suggestion("--heuristic", "Berkmin", 1, 1)]) == \
        (("--heuristic=Berkmin",), ())
    # ties at a priority are broken at the next one
    assert resolve([suggestion("--heuristic", "Vsids", 1, 1), suggestion("--heuristic", "Berkmin", 1, 1),
                    suggestion("--heuristic", "Vsids", 1, 0)]) == (("--heuristic=Vsids",), ())
    chosen, conflicts = resolve([suggestion("--heuristic", "Vsids"), suggestion("--heuristic", "Berkmin")])
    assert chosen == () and conflicts == ("--heuristic: --heuristic=Berkmin, --heuristic=Vsids are equally suggested",)
    assert resolve([suggestion("--eq-dfs")]) == (("--eq-dfs",), ())


def test_the_largest_weight_counts_not_the_sum():
    assert resolve([suggestion("--heuristic", "Vsids", 2), suggestion("--heuristic", "Berkmin", 1),
                    suggestion("--heuristic", "Berkmin", 1)]) == (("--heuristic=Vsids",), ())
    # a template applied many times does not count more
    expansion = Template.expand(SymbolicProgram.parse(TEMPLATES + '__apply_template__("@t/a").' * 3 +
                                                      '__clingo_option__("--heuristic", "Berkmin").'))
    assert expansion.clingo_option_conflicts


def test_suggestions_are_inherited_and_the_program_overrides_them():
    expansion = Template.expand(SymbolicProgram.parse(TEMPLATES + '__apply_template__("@t/b").'))
    assert expansion.clingo_options == ("--opt-strategy=usc",)
    assert expansion.clingo_option_conflicts == (
        "--heuristic: --heuristic=Berkmin, --heuristic=Vsids are equally suggested",)
    expansion = Template.expand(SymbolicProgram.parse(TEMPLATES + '__apply_template__("@t/b").\n'
                                                                  '__clingo_option__("--heuristic", "Vsids", 1, 1).'))
    assert expansion.clingo_options == ("--heuristic=Vsids", "--opt-strategy=usc")
    assert expansion.clingo_option_conflicts == ()


def test_suggestions_in_str_and_lint():
    _, templates = Template.expand_program(SymbolicProgram.parse(TEMPLATES), return_templates=True)
    text = str(templates["@t/b"])
    assert '__clingo_option__("--opt-strategy", "usc", 2, 0).' in text
    _, again = Template.expand_program(SymbolicProgram.parse(text), return_templates=True)
    assert again["@t/b"].clingo_options == templates["@t/b"].clingo_options
    assert any("conflicting clingo options" in message for message in templates["@t/b"].lint())
    assert not any("conflicting clingo options" in message for message in templates["@t/a"].lint())


@pytest.mark.parametrize("declaration, error", [
    ('__clingo_option__("--enum-mode", "brave").', "cannot be suggested"),
    ('__clingo_option__("--models", "1").', "cannot be suggested"),
    ('__clingo_option__("--solve-limit", "10").', "cannot be suggested"),
    ('__clingo_option__("--configuration", "my.cfg").', "malformed value"),
    ('__clingo_option__("--configuration", "mycfg").', "expects one of"),
    ('__clingo_option__("opt-strategy", "usc").', "malformed"),
    ('__clingo_option__("--opt-strategy=usc").', "malformed"),
    ('__clingo_option__("--opt-strategy", "us c").', "malformed value"),
    ('__clingo_option__("--heuristic", "x.cfg").', "malformed value"),
    ('__clingo_option__("--restarts", "../x").', "malformed value"),
    ('__clingo_option__(usc).', "as a string"),
    ('__clingo_option__("--opt-strategy", usc).', "as a string"),
    ('__clingo_option__("--opt-strategy", "usc", 1, 2, 3).', "arity"),
    ('__clingo_option__("--opt-strategy", "usc,kk").', "does not accept"),
    ('__clingo_option__("--heuristic", "Nope").', "does not accept"),
    ('__clingo_option__("--seed", "1", -1).', "non-negative"),
    ('__clingo_option__("--seed", "1", a).', "integers"),
])
def test_malformed_suggestions(declaration, error):
    with pytest.raises(ValueError, match=error):
        Template.expand(SymbolicProgram.parse(declaration))


def test_tests_use_the_suggestions():
    outcomes = Template.test_program(SymbolicProgram.parse("""
__clingo_option__("--opt-strategy", "usc").
__clingo_option__("--configuration", "tweety").
{a(1..4)}. :~ a(X). [X@1,X]
__test__. __expect_cost__(0). __expect_models__(1). __end_test__.
__test__("bad value"). __clingo_option__("--heuristic", "Nope"). __expect__(sat). __end_test__.
"""), lint=False)
    assert [(outcome.test, outcome.kind, outcome.passed) for outcome in outcomes] == \
        [("#1", "", True), ("bad value", "error", False)]
    assert "clingo does not accept --heuristic=Nope" in outcomes[1].failure


def test_preferred_keeps_the_domain_heuristic():
    outcomes = Template.test_program(SymbolicProgram.parse("""
__clingo_option__("--heuristic", "Vsids").
{a;b}. :- not a, not b. #heuristic a. [1,false] #heuristic b. [1,false]
__test__. __preferred__. __expect_models__(2). __end_test__.
"""), lint=False)
    assert [outcome.passed for outcome in outcomes] == [True]


def test_expand_prints_what_the_program_needs(tmp_path, capsys):
    (tmp_path / "p.asp").write_text(TEMPLATES + '__apply_template__("@t/b").\n__theory__(dl).\n')
    assert main(["expand", str(tmp_path / "p.asp")]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[:3] == ["% theory: dl", "% clingo options: --opt-strategy=usc",
                         "% conflicting clingo options (left to the default): --heuristic: --heuristic=Berkmin, "
                         "--heuristic=Vsids are equally suggested"]


def test_core_templates_suggest_measured_options():
    assert Template.core_template("@dumbo/traveling salesperson").clingo_options == (
        ("opt-strategy", "usc,oll,stratify", 1, 0),)
    assert Template.core_template("@dumbo/knapsack").clingo_options == (
        ("configuration", "crafty", 1, 0), ("opt-strategy", "bb", 1, 0))
    # usc is much worse for knapsack: combined, the strategy is left to clingo's default (bb), and lint reports it
    expansion = Template.expand(SymbolicProgram.parse("""
__apply_template__("@dumbo/knapsack").
__apply_template__("@dumbo/traveling salesperson").
"""))
    assert expansion.clingo_options == ("--configuration=crafty",)
    assert expansion.clingo_option_conflicts == (
        "--opt-strategy: --opt-strategy=bb, --opt-strategy=usc,oll,stratify are equally suggested",)
    assert "Suggested clingo options: --opt-strategy=usc,oll,stratify (1@0)" in Template.describe("@dumbo/traveling salesperson")


def test_negated_flags():
    assert suggestion("--no-init-moms") == suggestion("--init-moms", "no") == ("init-moms", "no", 1, 0)
    expansion = Template.expand(SymbolicProgram.parse("""
__clingo_option__("--no-init-moms", 2).
__clingo_option__("--init-moms").
__clingo_option__("--sign-fix").
"""))
    assert expansion.clingo_options == ("--no-init-moms", "--sign-fix")
    assert Template.expand(SymbolicProgram.parse('__clingo_option__("--no-init-moms"). __clingo_option__("--init-moms").'
                                                 )).clingo_option_conflicts == (
        "--init-moms: --init-moms, --no-init-moms are equally suggested",)
    with pytest.raises(ValueError, match="takes no value"):
        suggestion("--no-init-moms", "yes")
    with pytest.raises(ValueError, match="cannot be suggested"):
        suggestion("--dom-mod", "level,show")
