from pathlib import Path

import pytest

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

DOUBLE = """
__template__("@test/double").
    __doc__("Double the numbers in `number/1`.").
    __topic__("utilities").
    __input__("number", 1, "the numbers").
    __output__("double", 1, "twice the numbers").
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
    __input__("number", 1).
    __output__("copy", 1).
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
