import re
import shutil
import subprocess
from pathlib import Path

import pytest

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

COUNTER = """
#program base.
at(0,0).
#program step(t).
{move(t)}.
at(X+1,t) :- at(X,t-1), move(t).
at(X,t) :- at(X,t-1), not move(t).
#program check(t).
#external query(t).
:- query(t), not at(3,t).
"""


def outcomes(program: str):
    return [(outcome.test, outcome.kind, outcome.passed) for outcome in
            Template.test_program(SymbolicProgram.parse(program), lint=False)]


def failure(program: str) -> str:
    return next(outcome.failure for outcome in Template.test_program(SymbolicProgram.parse(program), lint=False)
                if not outcome.passed)


def test_expectations_are_checked_at_the_first_horizon_with_an_answer_set():
    assert outcomes(COUNTER + """
__test__("horizon").
    __project__(at).
    __expect_horizon__(3).
    __expect_models__(1).
    __expect_true__(at(3,3)).
__end_test__.
__test__("query is not part of the models").
    __expect_model__(at(0,0), at(1,1), at(2,2), at(3,3), move(1), move(2), move(3)).
    __expect_answer_set__(at(0,0), at(1,1), at(2,2), at(3,3), move(1), move(2), move(3)).
__end_test__.
""") == [("horizon", "", True), ("query is not part of the models", "", True)]


def test_wrong_horizon():
    assert "expected horizon 2, found 3" in failure(COUNTER + """
__test__. __expect_horizon__(2). __end_test__.
""")


def test_unsat_up_to_max_steps():
    assert outcomes(COUNTER + """
__test__("too few steps"). __max_steps__(2). __expect__(unsat). __end_test__.
__test__("too few steps for sat"). __max_steps__(2). __expect__(sat). __end_test__.
""") == [("too few steps", "", True), ("too few steps for sat", "__expect__", False)]
    assert "__expect_horizon__(3) is beyond __max_steps__ (2)" in failure(COUNTER + """
__test__. __max_steps__(2). __expect_horizon__(3). __end_test__.
""")
    assert "expected SAT, found UNSAT up to horizon 2" in failure(COUNTER + """
__test__. __max_steps__(2). __expect_true__(at(3,3)). __end_test__.
""")


def test_rules_of_a_test_are_in_the_base_part():
    assert outcomes(COUNTER + """
__test__("a start closer to 3").
    at(1,0).
    __expect_horizon__(2).
__end_test__.
""") == [("a start closer to 3", "", True)]


def test_default_max_steps(monkeypatch):
    monkeypatch.setattr(Template, "MAX_TEST_STEPS", 2)
    assert outcomes(COUNTER + """
__test__. __expect__(unsat). __end_test__.
""") == [("#1", "", True)]


@pytest.mark.parametrize("test, error", [
    ("__max_steps__(3). __expect__(sat).", "__max_steps__ is for incremental programs"),
    ("__expect_horizon__(0).", "__expect_horizon__ is for incremental programs"),
])
def test_incremental_settings_need_an_incremental_program(test, error):
    message = failure(f"a.\n__test__. {test} __end_test__.")
    assert error in message


@pytest.mark.parametrize("test, error", [
    ("__max_steps__(-1). __expect__(sat).", "__max_steps__ expects one non-negative integer"),
    ("__max_steps__(1). __max_steps__(2). __expect__(sat).", "__max_steps__ expects to be given once"),
    ("__expect_horizon__(a).", "__expect_horizon__ expects one non-negative integer"),
])
def test_malformed_incremental_settings(test, error):
    assert error in failure(COUNTER + f"__test__. {test} __end_test__.")


def test_incremental_test_with_a_timeout_runs_in_a_worker():
    assert outcomes(COUNTER + """
__test__. __timeout__(30). __expect_horizon__(3). __end_test__.
""") == [("#1", "", True)]


def test_template_parts_are_restored_after_the_application():
    program = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/parts").
    first(1).
    #program step(t).
    second(t).
__end__.
__template__("@test/outer").
    outer(1).
    __apply_template__("@test/parts").
    outer(2).
__end__.
in_base.
__apply_template__("@test/outer").
still_in_base.
#program check(t).
__apply_template__("@test/outer").
in_check(t).
    """))
    assert [str(rule) for rule in program] == [
        "in_base.", "outer(1).", "first(1).", "#program step(t).", "second(t).", "#program base.", "outer(2).",
        "still_in_base.",
        "#program check(t).", "outer(1).", "first(1).", "#program step(t).", "second(t).", "#program check(t).",
        "outer(2).", "in_check(t).",
    ]


def test_a_template_without_parts_stays_in_the_part_where_it_is_applied():
    program = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/plain").
    plain(t).
__end__.
#program step(t).
__apply_template__("@test/plain").
    """))
    assert [str(rule) for rule in program] == ["#program step(t).", "plain(t)."]


def test_shortest_plan_with_clingo_incmode(tmp_path):
    clingo = shutil.which("clingo")
    if clingo is None:
        pytest.skip("no clingo executable")
    program = Template.expand_program(SymbolicProgram.parse("""
action(a). action(b). action(c).
precondition(b,p). precondition(c,q).
adds(a,p). adds(b,q). adds(c,r).
goal(r).
__apply_template__("@dumbo/incremental STRIPS planning").
#show occurs/2.
    """))
    (tmp_path / "plan.lp").write_text(str(program))
    result = subprocess.run([clingo, str(tmp_path / "plan.lp"), "-"], input="#include <incmode>.",
                            capture_output=True, text=True)
    assert "occurs(a,1) occurs(b,2) occurs(c,3)" in result.stdout


def test_readme_incremental_example():
    readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()
    match = re.search(r"guess\. For example:\n\n```\n(.*?)```", readme, re.DOTALL)
    assert match
    assert outcomes(match.group(1)) == [("a plan of two steps", "", True)]


def test_input_files_with_parts_are_incremental(tmp_path):
    (tmp_path / "inc.lp").write_text("#program step(t). a(t).\n"
                                     "#program check(t). #external query(t). :- query(t), not a(2).\n")
    assert [(outcome.passed, outcome.failure) for outcome in Template.test_program(SymbolicProgram.parse(
        '__test__. __input_file__("inc.lp"). __expect_horizon__(2). __expect_true__(a(1)). __end_test__.'),
        base_path=tmp_path)] == [(True, "")]


def test_query_must_be_an_external():
    assert "not declared by #external query(t)" in failure("""
#program check(t). :- query(t), t < 2.
__test__. __expect_horizon__(2). __end_test__.
""")


def test_query_cannot_be_renamed():
    with pytest.raises(ValueError, match="cannot be renamed"):
        Template.expand_program(SymbolicProgram.parse(
            '#program check(t). __apply_template__("@dumbo/incremental goal", (query, q)).'))


def test_instantiate_puts_rules_outside_parts_in_base():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("inner"). #program step(t). i(t). __end__.
__template__("outer"). o0. __apply_template__("inner"). o1. __end__.
"""), return_templates=True)
    program = str(templates["outer"].instantiate())
    assert "__application_part__" not in program
    assert "__application_part__" not in str(
        Template.core_template("@dumbo/incremental STRIPS state transition").instantiate())
    import clingo  # noqa: PLC0415
    control = clingo.Control()
    control.add("base", [], program)
    control.ground([("base", []), ("step", [clingo.Number(1)])])
    with control.solve(yield_=True) as handle:
        assert sorted(str(atom) for atom in next(iter(handle)).symbols(atoms=True)) == ["i(1)", "o0", "o1"]
