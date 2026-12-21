import pytest

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

MINIMAL = "{a;b;c}. :- not a, not b. #heuristic a. [1,false] #heuristic b. [1,false] #heuristic c. [1,false]\n"


def outcomes(program: str, **kwargs):
    return [(outcome.test, outcome.kind, outcome.passed)
            for outcome in Template.test_program(SymbolicProgram.parse(program), lint=False, **kwargs)]


def test_preferred_answer_sets():
    assert outcomes(MINIMAL + """
__test__("all"). __expect_models__(6). __end_test__.
__test__("preferred"). __preferred__. __expect_models__(2). __expect_false__(c). __end_test__.
__test__("in a worker"). __preferred__. __timeout__(10). __expect_models__(2). __end_test__.
""") == [("all", "", True), ("preferred", "", True), ("in a worker", "", True)]


def test_answer_set_expectations_are_checked_on_the_preferred_answer_sets():
    # a solve assuming b and c would find {b,c}, preferred among the answer sets with b and c, but not preferred
    assert outcomes(MINIMAL + """
__test__("a"). __preferred__. __expect_answer_set__(a). __expect_answer_set__(b). __end_test__.
__test__("not b, c"). __preferred__. __expect_no_answer_set__(b, c). __end_test__.
__test__("b, c"). __preferred__. __expect_answer_set__(b, c). __end_test__.
""") == [("a", "", True), ("not b, c", "", True), ("b, c", "__expect_answer_set__", False)]


def test_atoms_not_in_heuristic_directives_are_free():
    # clingo (domRec) gives one answer set for each preferred assignment of the marked atoms: {} only
    assert outcomes("""
{a;b}. #heuristic a. [1,false]
__test__. __preferred__. __expect_models__(2). __expect_false__(a). __expect_possible__(b). __end_test__.
""") == [("#1", "", True)]
    assert outcomes("""
p(1..3). {ab(X) : p(X)}. {q}. :- not ab(1), not ab(2).
__apply_template__("@dumbo/subset-minimal (arity 1)", (predicate, ab)).
__test__. __preferred__. __project__(ab). __expect_models__(2). __expect_possible__(q). __end_test__.
""") == [("#1", "", True)]


def test_subset_maximal_with_true():
    assert outcomes("""
{a;b}. :- a, b. #heuristic a. [1,true] #heuristic b. [1,true]
__test__. __preferred__. __expect_models__(2). __expect_no_answer_set__(). __end_test__.
""") == [("#1", "", True)]


@pytest.mark.parametrize("program, error", [
    ("{a}. __test__. __preferred__. __expect__(sat). __end_test__.", "needs #heuristic"),
    ("{a}. #heuristic a. [1,false] :~ a. [1@1] __test__. __preferred__. __expect__(sat). __end_test__.", "weak constraints"),
    ("{a}. #heuristic a. [1,false] #minimize{ 1 : a }. __test__. __preferred__. __expect__(sat). __end_test__.", "weak constraints"),
    ("__theory__(dl). {a}. #heuristic a. [1,false] __test__. __preferred__. __expect__(sat). __end_test__.", "theories"),
    ("#program step(t). {a(t)}. #heuristic a(t). [1,false] __test__. __preferred__. __expect__(sat). __end_test__.", "incremental"),
    ("{a}. #heuristic a. [1,false] __test__. __preferred__(1). __expect__(sat). __end_test__.", "no arguments"),
])
def test_malformed_preferred_tests(program, error):
    failures = [outcome for outcome in Template.test_program(SymbolicProgram.parse(program), lint=False)
                if not outcome.passed]
    assert failures and failures[0].kind == "malformed" and error in failures[0].failure
