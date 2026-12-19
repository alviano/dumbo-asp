import pytest

from dumbo_asp.primitives.atoms import GroundAtom, SymbolicAtom


@pytest.mark.parametrize("atom", [
    "foo(",
    "foo(1,)",
    "foo(_)",
    "foo(X)",
    "foo(1) bar(2)",
])
def test_invalid_ground_atom(atom):
    with pytest.raises(ValueError):
        GroundAtom.parse(atom)


@pytest.mark.parametrize("atom", [
    "foo",
    "foo(1)",
    "foo(x)",
])
def test_valid_ground_atom(atom):
    assert GroundAtom.parse(atom).predicate.name == atom.split('(')[0]


def test_ground_atom_order():
    assert GroundAtom.parse("a(1)") < GroundAtom.parse("a(2)")
    assert GroundAtom.parse("a(b)") > GroundAtom.parse("a(2)")
    assert GroundAtom.parse("a(b)") > GroundAtom.parse("a(a)")
    assert GroundAtom.parse("a(b)") > GroundAtom.parse("a(\"a\")")
    assert GroundAtom.parse("c(\"b\")") < GroundAtom.parse("c(a)")
    assert GroundAtom.parse("a(-1)") < GroundAtom.parse("a(0)")
    assert GroundAtom.parse("a(-a)") < GroundAtom.parse("a(a)")


def test_symbolic_atom_match():
    atom1 = SymbolicAtom.parse("foo(bar)")
    atom2 = SymbolicAtom.parse("foo(X)")
    assert atom1.match(atom2)


def test_symbolic_atom_match_nested():
    atom1 = SymbolicAtom.parse("foo(bar(buzz))")
    atom2 = SymbolicAtom.parse("foo(bar(X))")
    assert atom1.match(atom2)



def test_symbolic_atom_is_not_strongly_negated():
    assert SymbolicAtom.parse("p(X)").strongly_negated is False


def test_ground_atom_strongly_negated():
    assert GroundAtom.parse("-p(1)").strongly_negated
    assert not GroundAtom.parse("p(1)").strongly_negated


def test_false_atom_has_a_predicate():
    atom = SymbolicAtom.parse("#false")
    assert atom.predicate_name == "#false" and atom.predicate_arity == 0
    assert atom.match(SymbolicAtom.of_false())
    assert not atom.match(SymbolicAtom.parse("a"))


def test_strongly_negated_symbolic_atom():
    atom = SymbolicAtom.parse("-p(X,1)")
    assert str(atom) == "-p(X,1)" and atom.strongly_negated
    assert atom.predicate_name == "p" and atom.predicate_arity == 2
    assert [str(argument) for argument in atom.arguments] == ["X", "1"]
    assert atom.match(SymbolicAtom.parse("-p(Y,Z)"))
    assert not atom.match(SymbolicAtom.parse("p(Y,Z)"))
    assert not SymbolicAtom.parse("p(X)").strongly_negated


def test_symbolic_atom_of_strongly_negated_ground_atom():
    atom = SymbolicAtom.of_ground_atom(GroundAtom.parse("-q(2)"))
    assert str(atom) == "-q(2)" and atom.strongly_negated


@pytest.mark.parametrize("string", ["X = 1", "#count{X: p(X)} > 1", "not a", "#true"])
def test_symbolic_atom_rejects_non_atoms(string):
    with pytest.raises(ValueError):
        SymbolicAtom.parse(string)
