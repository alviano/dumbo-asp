import time

import pytest

from dumbo_asp.cli import main
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template
from tests.templates.test_test_blocks import block, passes, user_template


def program_outcomes(source: str, **kwargs):
    return Template.test_program(SymbolicProgram.parse(source), **kwargs)


# answer sets as wholes

@pytest.mark.parametrize("body, expected", [
    ("{a; b}. __expect_answer_set__(a, b).", True),
    ("{a; b}. __expect_answer_set__.", True),
    ("{a; b}. :- a, b. __expect_answer_set__(a, b).", False),
    ("{a; b}. __project__(a). __expect_answer_set__(a).", True),
    ("{a; b}. __expect_answer_set__(c).", False),
    ("a. __expect_answer_set__.", False),
    ("{a; b}. __expect_no_answer_set__(a, b).", False),
    ("{a; b}. :- a, b. __expect_no_answer_set__(a, b).", True),
    ("a. :- a. __expect_no_answer_set__(a).", True),
    ("a. :- a. __expect_answer_set__(a).", False),
])
def test_expect_answer_set(body, expected):
    assert passes(user_template(), body) == expected


def test_answer_sets_and_count_state_the_whole_set():
    body = "1 {a; b} 1. __expect_answer_set__(a). __expect_answer_set__(b). __expect_models__(2)."
    assert passes(user_template(), body)


def test_answer_set_compares_the_predicates_of_its_arguments_and_projection():
    assert passes(user_template(), "{p(1..2)}. q. __expect_answer_set__(p(1)).")  # q is not compared
    assert not passes(user_template(), "{p(1..2)}. q. __project__(q). __expect_answer_set__(p(1)).")
    assert passes(user_template(), "{p(1..2)}. q. __project__(q). __expect_answer_set__(p(1), q).")


def test_answer_set_under_optimization_must_be_optimal():
    body = "{a; b}. :~ a. [1@1] :~ not b. [1@1] __expect_answer_set__(%s)."
    assert passes(user_template(), body % "b")
    assert not passes(user_template(), body % "a, b")
    assert passes(user_template(), "{a; b}. :~ a. [1@1] :~ not b. [1@1] __expect_no_answer_set__(a, b).")


def test_answer_set_does_not_enumerate():
    start = time.monotonic()
    assert passes(user_template(), "{p(1..60)}. __expect_answer_set__(p(1), p(30)). "
                                   "__expect_no_answer_set__(p(1), p(61)).")
    assert time.monotonic() - start < 10


# ranges of models

@pytest.mark.parametrize("body, expected", [
    ("{a; b}. __expect_models__(1, 4).", True),
    ("{a; b}. __expect_models__(4, 4).", True),
    ("{a; b}. __expect_models__(5, 9).", False),
    ("{a; b}. __expect_models__(0, 3).", False),
    ("{a; b}. __expect_models__(2, #sup).", True),
    ("{a; b}. __expect_models__(5, #sup).", False),
    ("{p(1..60)}. __expect_models__(3, #sup).", True),
])
def test_expect_models_range(body, expected):
    assert passes(user_template(), body) == expected


@pytest.mark.parametrize("body", ["a. __expect_models__(3, 2).", "a. __expect_models__(1, a).",
                                  "a. __timeout__(0).", "a. __timeout__(1). __timeout__(2). __expect__(sat).",
                                  'a. __input_file__(a). __expect__(sat).'])
def test_malformed_settings_fail(body):
    with pytest.raises(Template.TestFailure) as failure:
        user_template().run_test(block(body))
    assert failure.value.kind == "malformed"


# timeouts

PIGEONS = "pigeon(1..13). hole(1..12). {in(P,H) : hole(H)} = 1 :- pigeon(P). :- in(P,H), in(Q,H), P < Q."


def test_timeout_of_a_test():
    start = time.monotonic()
    with pytest.raises(Template.TestFailure, match="timeout: not finished in 1 seconds") as failure:
        user_template().run_test(block(PIGEONS + " __timeout__(1). __expect__(unsat)."))
    assert failure.value.kind == "__timeout__"
    assert time.monotonic() - start < 10


def test_timeout_reports_the_best_cost():
    body = "p(1..40). {q(X) : p(X)}. :~ q(X), q(Y), X < Y, (X+Y) \\ 7 != 0. [1@1,X,Y] :~ not q(X), p(X). [1@1,X] " \
           "__timeout__(1). __expect_cost__(0)."
    with pytest.raises(Template.TestFailure, match=r"best cost found: \[\d+\]") as failure:
        user_template().run_test(block(body))
    assert failure.value.found and failure.value.found[0].startswith("[")


def test_default_timeout_of_test_program():
    outcomes = program_outcomes(f"__test__. {PIGEONS} __expect__(unsat). __end_test__.", timeout=1)
    assert [outcome.kind for outcome in outcomes] == ["__timeout__"]
    outcomes = program_outcomes(f"__test__. {PIGEONS} __timeout__(1). __expect__(unsat). __end_test__.", timeout=600)
    assert [outcome.kind for outcome in outcomes] == ["__timeout__"]


# input files

def test_input_file(tmp_path):
    (tmp_path / "instance.lp").write_text("n(1). n(3).\n")
    body = '__input_file__("instance.lp"). __apply_template__("@test/double", (number, n), (double, d)). ' \
           '__expect_model__(d(2), d(6)).'
    user_template().run_test(block(body), base_path=tmp_path)
    with pytest.raises(Template.TestFailure) as failure:
        user_template().run_test(block(body))  # relative to the current directory
    assert failure.value.kind == "__input_file__"
    user_template().run_test(block(body.replace("instance.lp", str(tmp_path / "instance.lp"))))


def test_input_file_is_not_a_program(tmp_path):
    (tmp_path / "bad.lp").write_text("n(1")
    with pytest.raises(Template.TestFailure, match="not a valid program"):
        user_template().run_test(block('__input_file__("bad.lp"). __expect__(sat).'), base_path=tmp_path)


def test_input_file_relative_to_the_file_of_the_test(tmp_path, monkeypatch, capsys):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "instance.lp").write_text("n(1). n(3).\n")
    (tmp_path / "tests" / "program.asp").write_text(
        'double(2*X) :- n(X).\n__test__. __input_file__("instance.lp"). __expect_model__(n(1), n(3), double(2), '
        'double(6)). __end_test__.\n')
    monkeypatch.chdir(tmp_path)
    assert main(["test", "tests/program.asp"]) == 0
    assert "1 passed, 0 failed" in capsys.readouterr().out


# cost without ground weak constraints

def test_cost_without_ground_weak_constraints():
    body = "{a}. :~ p(X). [1@1,X] __expect_cost__(%s)."
    assert passes(user_template(), body % "0")
    assert passes(user_template(), body % "0, 0")
    assert not passes(user_template(), body % "1")
    assert not passes(user_template(), "{a}. :~ a. [1@1] :~ not a. [2@1] __expect_cost__(0).")


# structured outcomes

def test_structured_outcomes():
    outcomes = program_outcomes("""
        {a; b}. c.
        __test__("model"). __expect_model__(a, c). __end_test__.
        __test__("count"). __expect_models__(3). __end_test__.
        __test__("true"). __expect_true__(a). __end_test__.
        __test__("unsat"). __expect__(unsat). __end_test__.
        __test__("answer set"). __project__(a, b). __expect_answer_set__(a, d). __end_test__.
    """)
    by_test = {outcome.test: outcome for outcome in outcomes}
    model = by_test["model"]
    assert model.kind == "__expect_model__" and model.expected == ("a", "c")
    assert model.found != model.expected and model.sample == model.found
    assert (by_test["count"].kind, by_test["count"].expected, by_test["count"].found) == \
        ("__expect_models__", ("3",), ("at least 4",))
    assert by_test["true"].expected == ("a",) and "a" not in by_test["true"].sample
    assert (by_test["unsat"].expected, by_test["unsat"].found) == (("unsat",), ("sat",))
    assert by_test["answer set"].kind == "__expect_answer_set__"
    assert by_test["answer set"].expected == ("a", "d") and by_test["answer set"].sample is not None


def test_errors_and_lint_have_a_kind():
    outcomes = program_outcomes('__test__. a. __expect_everything__. __end_test__.')
    assert [outcome.kind for outcome in outcomes] == ["malformed"]


# the enumeration cap

def test_enumeration_cap(monkeypatch):
    monkeypatch.setattr(Template, "MAX_TEST_ANSWER_SETS", 5)
    template = user_template()
    assert passes(template, "{a; b; c}. __expect_possible__(a).")
    assert passes(template, "{a; b; c}. __expect_models__(3, #sup).")
    with pytest.raises(Template.TestFailure, match="cannot be decided .*more than 5 answer sets") as failure:
        template.run_test(block("{a; b; c}. __expect_models__(8)."))
    assert failure.value.kind == "__expect_models__"
    with pytest.raises(Template.TestFailure, match="cannot be decided .*more than 5 answer sets") as failure:
        template.run_test(block("{a; b; c; d}. __expect_models__(1, 10)."))
    assert failure.value.expected == ("1..10",)
    with pytest.raises(Template.TestFailure, match="cannot be decided"):
        template.run_test(block("{a; b; c}. d. __expect_true__(d)."))


def test_the_grammar_highlights_every_expectation_and_setting():
    import json
    import re
    from pathlib import Path
    grammar = Path(__file__).parents[2] / "editors/dumbo-asp/syntaxes/dumbo-asp.tmLanguage.json"
    def patterns(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("match", "begin") and isinstance(value, str):
                    yield value
                else:
                    yield from patterns(value)
        elif isinstance(node, list):
            for value in node:
                yield from patterns(value)

    regexes = []
    for pattern in patterns(json.loads(grammar.read_text())):
        try:
            regexes.append(re.compile(pattern))
        except re.error:  # Oniguruma syntax that Python does not support
            pass
    for keyword in Template.EXPECTATIONS + Template.SETTINGS:
        assert any(regex.search(f"{keyword}(a).") for regex in regexes), keyword


# worker processes

HEAVY_GROUNDING = "n(1..2000). p(X,Y,Z) :- n(X), n(Y), n(Z), X+Y+Z = 3000."


def test_timeout_stops_grounding():
    start = time.monotonic()
    with pytest.raises(Template.TestFailure, match="stopped while grounding") as failure:
        user_template().run_test(block(HEAVY_GROUNDING + " __timeout__(1). __expect__(sat)."))
    assert failure.value.kind == "__timeout__" and failure.value.expected == ("1",)
    assert time.monotonic() - start < 15


PARALLEL = """
    {a; b}. c.
    __test__("model"). __expect_model__(a, c). __end_test__.
    __test__("count"). __expect_models__(4). __end_test__.
    __test__("unsafe"). p(X) :- not q(X). __expect__(sat). __end_test__.
    __test__("answer set"). __expect_answer_set__(a, b, c). __end_test__.
    __test__("malformed"). __expect_models__(a). __end_test__.
    __test__("grounding"). HEAVY_GROUNDING __timeout__(1). __expect__(sat). __end_test__.
""".replace("HEAVY_GROUNDING", HEAVY_GROUNDING)


def test_parallel_tests_have_the_same_outcomes():
    def summary(outcomes):
        return [(outcome.test, outcome.passed, outcome.kind, outcome.expected, outcome.found) for outcome in outcomes]

    start = time.monotonic()
    parallel = program_outcomes(PARALLEL, jobs=3)
    assert time.monotonic() - start < 20
    sequential = program_outcomes(PARALLEL.split('    __test__("grounding")')[0])  # in process, without the slow test
    assert summary(parallel)[:-1] == summary(sequential)
    assert [outcome.test for outcome in parallel] == ["model", "count", "unsafe", "answer set", "malformed",
                                                       "grounding"]
    assert [outcome.kind for outcome in parallel] == ["__expect_model__", "", "error", "", "malformed", "__timeout__"]


def test_parallel_tests_of_templates():
    outcomes = program_outcomes(DOUBLE_WITH_TESTS, jobs=2)
    assert [(outcome.test, outcome.passed) for outcome in outcomes] == \
        [("example", True), ("doubles", True), ("wrong", False)]
    assert outcomes[2].kind == "__expect_model__" and outcomes[2].expected == ("d(4)",)


DOUBLE_WITH_TESTS = """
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
    __test__("wrong").
        n(1).
        __apply_template__("@test/double", (number, n), (double, d)).
        __expect_model__(d(4)).
    __end_test__.
    double(2*X) :- number(X).
__end__.
"""


def test_cli_jobs(tmp_path, capsys):
    (tmp_path / "program.asp").write_text(DOUBLE_WITH_TESTS)
    assert main(["test", "-j", "2", str(tmp_path / "program.asp")]) == 1
    assert "2 passed, 1 failed" in capsys.readouterr().out
    assert main(["test", "-j", "0", "--timeout", "30", str(tmp_path / "program.asp")]) == 1
