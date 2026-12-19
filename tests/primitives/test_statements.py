import clingo
import pytest

from dumbo_asp.primitives.atoms import SymbolicAtom
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.rules import SymbolicRule

PROGRAM = """
#const n = 3.
item(1..n).
p(a;b).
-q(1).
{ pick(X) : item(X) } :- not none.
x(1) | x(2).
none :- #count{ X : pick(X) } = 0, item(_).
:- pick(X), pick(Y), X < Y, Y - X < 2.
total(S) :- S = #sum{ X : pick(X) }.
:~ pick(X). [X@2,X]
:~ pick(X), X > 1. [1@1]
#minimize{ 1,X : pick(X); 2,X : item(X), not pick(X) }.
#maximize{ X@0 : pick(X) }.
#heuristic pick(X) : item(X). [X, level]
#external ext(X) : item(X).
#defined undefined/1.
#project pick/1.
#show pick/1.
#show total : total(_).
#program extra(k).
extra(k).
"""


def answer_sets(program: str) -> list:
    control = clingo.Control(["--models=0", "--opt-mode=optN", "--warn=none"])
    control.add("base", [], program)
    control.ground([("base", [])])
    res = []
    control.solve(on_model=lambda model: res.append((tuple(sorted(str(s) for s in model.symbols(shown=True))),
                                                      tuple(model.cost))) if model.optimality_proven else None)
    return sorted(res)


def test_parse_accepts_every_statement():
    program = SymbolicProgram.parse(PROGRAM)
    types = [rule.ast_type.name for rule in program]
    for ast_type in ["Rule", "Minimize", "Definition", "Heuristic", "External", "Defined", "ProjectSignature",
                     "ShowSignature", "ShowTerm", "Program"]:
        assert ast_type in types
    assert types.count("Minimize") == 5  # 2 weak constraints, 2 #minimize elements, 1 #maximize element


def test_parsed_program_round_trips():
    program = SymbolicProgram.parse(PROGRAM)
    assert str(program) == PROGRAM
    rebuilt = SymbolicProgram.of(program)
    reparsed = SymbolicProgram.parse(str(rebuilt))
    assert [str(rule) for rule in SymbolicProgram.of(reparsed)] == [str(rule) for rule in rebuilt]
    assert answer_sets(str(rebuilt)) == answer_sets(PROGRAM)


def test_statement_kinds():
    assert SymbolicRule.parse("a :- b.").is_normal_rule
    assert SymbolicRule.parse(":- b.").is_constraint
    assert not SymbolicRule.parse("p(a;b).").is_normal_rule
    assert not SymbolicRule.parse("-q(1).").is_normal_rule
    assert SymbolicRule.parse("{a}.").is_choice_rule
    weak = SymbolicRule.parse(":~ a(X). [1@1,X]")
    assert weak.is_weak_constraint and not weak.is_rule and not weak.is_normal_rule and not weak.is_fact
    show = SymbolicRule.parse("#show a/1.")
    assert not show.is_rule and not show.is_choice_rule and not show.is_constraint
    with pytest.raises(ValueError):
        _ = weak.head_atom
    with pytest.raises(ValueError):
        SymbolicRule.parse("#minimize{ 1 : a; 2 : b }.")


def test_predicates_of_statements():
    def predicates(string):
        return sorted(f"{predicate.name}/{predicate.arity}" for predicate in SymbolicRule.parse(string).predicates)

    assert predicates("p(a;b).") == ["p/1"]
    assert predicates("-q(1) :- r.") == ["q/1", "r/0"]
    assert predicates(":~ a(X), not b(X). [1@1,X,f(X)]") == ["a/1", "b/1"]
    assert predicates("d :- X = f(1), #count{ g(Y) : c(Y) } > 0, q(f(1)).") == ["c/1", "d/0", "q/1"]
    assert predicates("{ c(X) : a(X) } = 1 :- b.") == ["a/1", "b/0", "c/1"]
    assert predicates("#show a/1.") == ["a/1"]
    assert predicates("#show f(X) : a(X).") == ["a/1"]
    assert predicates("#project a/2.") == ["a/2"]
    assert predicates("#defined a/0.") == ["a/0"]
    assert predicates("#heuristic a(X) : b(X). [1, level]") == ["a/1", "b/1"]
    assert predicates("#external e(X) : a(X).") == ["a/1", "e/1"]


def test_predicate_renaming_in_statements():
    def renamed(string):
        return str(SymbolicRule.parse(string).apply_predicate_renaming(a=Predicate.parse("z")))

    assert renamed(":~ a(X), b. [1@1,X]") == ":~ z(X); b. [1@1,X]"
    assert renamed("#show a/1.") == "#show z/1."
    assert renamed("#project a/1.") == "#project z/1."
    assert renamed("#defined a/1.") == "#defined z/1."
    assert renamed("#heuristic a(X) : b. [1, level]") == "#heuristic z(X) : b. [1@0,level]"
    assert renamed("#show t(X) : a(X).") == "#show t(X) : z(X)."


def test_with_statements_extend_weak_constraints():
    program = SymbolicProgram.parse("""
__with__(item(X)).
    :~ pick(X). [1@1,X]
__end_with__.
    """).process_with_statements()
    assert [str(rule) for rule in program if not rule.disabled] == [":~ pick(X); item(X). [1@1,X]"]


def test_with_extended_body_of_weak_constraint():
    rule = SymbolicRule.parse(":~ a(X). [1@1,X]").with_extended_body(SymbolicAtom.parse("b(X)"))
    assert str(rule) == ":~ a(X); b(X). [1@1,X]"
