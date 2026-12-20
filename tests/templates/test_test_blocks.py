from pathlib import Path

import pytest

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

DOUBLE = """
__template__("@test/double").
    __doc__("Double the numbers in `number/1`.").
    __topic__("utilities").
    __input__(number, 1, "the numbers").
    __output__(double, 1, "twice the numbers").
    __example__.
        n(1).
        __apply_template__("@test/double", (number, n), (double, d)).
        __expect_model__(d(2)).
    __end_example__.
    __test__("doubles").
        n(1). n(3).
        __apply_template__("@test/double", (number, n), (double, d)).
        __expect_model__(d(2), d(6)).
    __end_test__.
    double(2*X) :- number(X).
__end__.
"""


def user_template(source: str = DOUBLE, name: str = "@test/double") -> Template:
    program, templates = Template.expand_program(SymbolicProgram.parse(source), return_templates=True)
    assert len(program) == 0
    return templates[name]


def block(body: str) -> Template.TestCase:
    return Template.TestCase(body, "block")


def passes(template: Template, body: str) -> bool:
    try:
        template.run_test(block(body))
        return True
    except Template.TestFailure:
        return False


def test_test_blocks_are_metadata_of_the_template():
    template = user_template()
    assert [test.name for test in template.metadata.tests] == ["doubles"]
    assert template.metadata.example.split("\n")[0] == "n(1)."
    assert "__expect" not in str(template.program) and "n(3)" not in str(template.program)
    assert template.lint() == ()
    template.run_tests()


def test_test_blocks_are_not_expanded_when_reading_the_template():
    test = user_template().metadata.tests[0]
    assert '__apply_template__("@test/double"' in test.program


GUESS = """
{a; b}. c :- a. :- not a, not b.
__project__(a, b).
"""


@pytest.mark.parametrize("expectations, expected", [
    ("__expect__(sat).", True),
    ("__expect__(unsat).", False),
    ("__expect_models__(3).", True),
    ("__expect_models__(2).", False),
    ("__expect_possible__(a, b).", True),
    ("__expect_possible__(d).", False),
    ("__expect_true__(a).", False),
    ("__expect_false__(d).", True),
    ("__expect_false__(c).", False),
    ("__expect_model__(a).", False),
    ("__expect_cost__.", True),
])
def test_expectations_on_three_models(expectations, expected):
    assert passes(user_template(), GUESS + expectations) == expected


@pytest.mark.parametrize("expectations, expected", [
    ("__expect_true__(a, c).", True),
    ("__expect_model__(a).", True),           # compares a/0 and b/0, the projected predicates
    ("__expect_model__(a, c).", True),        # c is compared because it is in the arguments
    ("__expect_model__(a, b).", False),
    ("__expect_models__(1).", True),
])
def test_expectations_on_one_model(expectations, expected):
    assert passes(user_template(), GUESS + ":- b.\n" + expectations) == expected


def test_projection_merges_answer_sets():
    template = user_template()
    program = "{x}. a.\n"
    assert passes(template, program + "__expect_models__(2).")
    assert passes(template, program + "__project__(a). __expect_models__(1).")
    assert passes(template, program + "__expect_model__(a).")  # x is not compared


def test_expect_model_without_projection_compares_all_visible_predicates():
    template = user_template()
    assert passes(template, "a. __hidden. __expect_model__(a).")
    assert passes(template, "__hidden. __expect_model__.")
    assert not passes(template, "a. __expect_model__.")


def test_expectations_other_than_unsat_need_an_answer_set():
    template = user_template()
    for expectation in ("__expect__(sat).", "__expect_model__.", "__expect_true__(a).", "__expect_false__(a).",
                        "__expect_cost__."):
        assert not passes(template, ":- not a. " + expectation)
    assert passes(template, ":- not a. __expect__(unsat).")
    assert passes(template, ":- not a. __expect_models__(0).")


def test_expect_cost_uses_optimal_answer_sets():
    template = user_template()
    program = "{a; b; c}. :- not a, not b. :~ a. [3@1] :~ b. [2@1] :~ c. [1@2]\n"
    assert passes(template, program + "__expect_cost__(0, 2). __expect_model__(b).")
    assert not passes(template, program + "__expect_cost__(0, 3).")


def test_expectation_arguments_can_be_compound_terms():
    template = user_template()
    assert passes(template, 'p((1,2), "s", -3). __expect_true__(p((1,2), "s", -3)).')
    assert passes(template, '-q(1). __expect_model__(-q(1)).')


def test_failure_message_names_the_test():
    template = user_template()
    with pytest.raises(Template.TestFailure, match=r"@test/double, test 'block': expected d\(4\)\.\nfound    d\(2\)\."):
        template.run_test(block('n(1). __apply_template__("@test/double", (number, n), (double, d)). '
                                '__expect_model__(d(4)).'))


@pytest.mark.parametrize("body, error", [
    ("a.", "no expectation"),
    ("a. __expect_everything__.", "unknown expectation __expect_everything__"),
    ("a. __expect_true__(a) :- a.", "must be a fact"),
    ("a. __expect_true__(X).", "must be ground"),
    ("a. __expect__(maybe).", "sat or unsat"),
    ("a. __expect_models__(a).", "non-negative integer"),
    ("a. __expect_cost__(a).", "integers"),
    ("a. __expect_true__(1).", "atoms"),
    ("a. __project__(p(1)). __expect__(sat).", "predicate names"),
])
def test_malformed_tests_fail(body, error):
    with pytest.raises(Template.TestFailure, match=error):
        user_template().run_test(block(body))


def test_too_many_answer_sets_fail(monkeypatch):
    monkeypatch.setattr(Template, "MAX_TEST_ANSWER_SETS", 5)
    with pytest.raises(Template.TestFailure, match="more than 5 answer sets"):
        user_template().run_test(block("{a; b; c}. __expect_true__(a)."))
    user_template().run_test(block("{a; b; c}. __expect__(sat)."))  # decided by the first answer set


def test_lint_checks_test_blocks():
    source = DOUBLE.replace("__expect_model__(d(2), d(6)).", "") + """
__template__("@test/other").
    __doc__("Copy.").
    __topic__("utilities").
    __input__(number, 1).
    __output__(copy, 1).
    __example__.
        __apply_template__("@test/other").
    __end_example__.
    __test__("twice").
        __expect__(sat).
    __end_test__.
    __test__("twice").
        __expect_all__.
    __end_test__.
    copy(X) :- number(X).
__end__.
"""
    assert user_template(source).lint() == ("test 'doubles' has no expectation",)
    assert user_template(source, "@test/other").lint() == (
        "duplicate test 'twice'", "test 'twice': unknown expectation __expect_all__, expected one of "
        + ", ".join(Template.EXPECTATIONS))


@pytest.mark.parametrize("source", [
    '__template__("@test/t"). __test__("open"). a. __end__.',
    '__template__("@test/t"). __example__. a. __end__.',
    '__template__("@test/t"). __end_test__. __end__.',
    '__template__("@test/t"). __end_example__. __end__.',
    '__template__("@test/t"). __example__("named"). __end_example__. __end__.',
    '__template__("@test/t"). __example__. __end_example__. __example__. __end_example__. __end__.',
    '__example__. __end_example__.',
])
def test_malformed_test_blocks_are_rejected(source):
    with pytest.raises(ValueError):
        Template.expand_program(SymbolicProgram.parse(source))


def test_unnamed_test_blocks():
    template = user_template(DOUBLE.replace('__test__("doubles").', '__test__.'))
    assert template.metadata.tests[0].name == ""
    assert template.lint() == ()
    template.run_tests()
    with pytest.raises(Template.TestFailure, match="@test/double, unnamed test: expected d"):
        template.run_test(Template.TestCase('n(1). __apply_template__("@test/double", (number, n), (double, d)). '
                                            '__expect_model__(d(3)).'))


def test_describe_shows_test_blocks():
    assert "Test 'gaps and order':" in Template.describe("@dumbo/runs in line")


USER_PROGRAM = (Path(__file__).parent / "user_templates.asp").read_text()


def test_test_program_runs_templates_and_program_tests():
    outcomes = Template.test_program(SymbolicProgram.parse(USER_PROGRAM))
    assert [(outcome.template, outcome.test, outcome.passed) for outcome in outcomes] == [
        ("@my/double", "example", True),
        ("@my/quadruple", "example", True),  # applies @my/double, defined in the same program
        ("@my/quadruple", "wrong on purpose", False),
        ("", "sizes are quadrupled", True),
        ("", "#2", True),
    ]
    assert "expected q(5).\nfound    q(4)." in outcomes[2].failure
    assert str(outcomes[0]) == "PASS @my/double, example"
    assert str(outcomes[2]).startswith("FAIL @my/quadruple, wrong on purpose: ")


def test_test_program_reports_lint_and_errors():
    outcomes = Template.test_program(SymbolicProgram.parse("""
__template__("@my/undocumented").
    __example__.
        __apply_template__("@my/undocumented").
        __expect__(sat).
    __end_example__.
    __test__("broken").
        __apply_template__("@my/unknown").
        __expect__(sat).
    __end_test__.
    a.
__end__.
    """))
    failures = [(outcome.test, outcome.failure) for outcome in outcomes if not outcome.passed]
    assert ("lint", "missing __doc__") in failures
    assert any(test == "broken" and "Unknown template: @my/unknown" in failure for test, failure in failures)
    assert all(outcome.test != "lint" for outcome in Template.test_program(SymbolicProgram.parse("""
__template__("@my/undocumented"). __example__. __end_example__. a. __end__.
    """), lint=False))


def test_program_test_blocks_are_not_part_of_the_expansion():
    program = Template.expand_program(SymbolicProgram.parse(USER_PROGRAM), prefix="p")
    assert "__expect" not in str(program) and "size(c,5)" not in str(program)
    assert "size(a,1)." in str(program)


def test_program_test_failure_names_the_test():
    outcomes = Template.test_program(SymbolicProgram.parse("a. __test__(\"no b\"). __expect_true__(b). __end_test__."))
    assert not outcomes[0].passed
    assert outcomes[0].failure.startswith("program, test 'no b': expected b in every answer set")


def _outcomes(program: str, **kwargs):
    return [(outcome.test, outcome.kind, outcome.passed)
            for outcome in Template.test_program(SymbolicProgram.parse(program), lint=False, **kwargs)]


def test_const_setting_overrides_the_definition():
    assert _outcomes("""
#const n=1. p(n).
__test__("default"). __expect_true__(p(1)). __end_test__.
__test__("two"). __const__(n, 2). __expect_true__(p(2)). __expect_false__(p(1)). __end_test__.
__test__("a term"). __const__(n, f(a)). __expect_true__(p(f(a))). __end_test__.
__test__("a worker"). __timeout__(10). __const__(n, 3). __expect_true__(p(3)). __end_test__.
""") == [("default", "", True), ("two", "", True), ("a term", "", True), ("a worker", "", True)]


def test_const_setting_in_incremental_programs():
    assert _outcomes("""
#const goal=3.
#program step(t). at(t).
#program check(t). #external query(t). :- query(t), t < goal.
__test__. __const__(goal, 2). __expect_horizon__(2). __end_test__.
""") == [("#1", "", True)]


@pytest.mark.parametrize("settings", ["__const__(n, 2). __const__(n, 3).", "__const__(f(x), 2).", "__const__(n)."])
def test_malformed_const_settings(settings):
    assert _outcomes(f"p. __test__. {settings} __end_test__.") == [("#1", "malformed", False)]


PYTHON_SCRIPT = """
#script (python)
from clingo import Number
def double(x):
    return Number(x.number * 2)
#end.
"""


def test_harmless_python_scripts():
    assert _outcomes(PYTHON_SCRIPT + """
p(@double(3)).
__test__. __expect_true__(p(6)). __end_test__.
__test__("a worker"). __timeout__(10). __expect_true__(p(6)). __end_test__.
__template__("t"). q(@double(X)) :- p(X). __end__.
__test__("a template"). __apply_template__("t"). __expect_true__(q(12)). __end_test__.
""") == [("example", "", True), ("#1", "", True), ("a worker", "", True), ("a template", "", True)]


def test_scripts_that_may_not_be_harmless_run_only_if_trusted(tmp_path, monkeypatch):
    marker = tmp_path / "ran"
    script = f"""
#script (python)
open({str(marker)!r}, "w").write("ran")
#end.
p.
"""
    assert _outcomes(script + "__test__. __expect_true__(p). __end_test__.") == [("#1", "__script__", False)]
    (tmp_path / "in.lp").write_text(script)
    assert _outcomes('__test__. __input_file__("in.lp"). __expect_true__(p). __end_test__.', base_path=tmp_path) == \
        [("#1", "__script__", False)]
    with pytest.raises(ValueError):
        _outcomes(script + "q( __test__. __expect_true__(p). __end_test__.")
    assert not marker.exists()
    monkeypatch.setattr(Template, "TRUST_SCRIPTS", True)
    assert _outcomes(script + "__test__. __expect_true__(p). __end_test__.") == [("#1", "", True)]
    assert marker.exists()


def test_cli_trusts_scripts_only_when_asked(tmp_path, capsys):
    from dumbo_asp.cli import main  # noqa: PLC0415
    (tmp_path / "s.asp").write_text('#script (python)\nopen("/dev/null")\n#end.\np.\n'
                                    '__test__. __expect_true__(p). __end_test__.\n')
    try:
        assert main(["test", str(tmp_path / "s.asp")]) == 1
        assert "--trust-scripts" in capsys.readouterr().out
        assert main(["test", "--trust-scripts", str(tmp_path / "s.asp")]) == 0
    finally:
        Template.TRUST_SCRIPTS = False
