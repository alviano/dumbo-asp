from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template


def test_subsets():
    program = SymbolicProgram.parse("""
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/subsets").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "subset")) == 4


def test_supersets():
    program = SymbolicProgram.parse("""
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/supersets").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "superset")) == 4


def test_strict_subsets():
    program = SymbolicProgram.parse("""
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/strict subsets").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "subset")) == 2


def test_strict_supersets():
    program = SymbolicProgram.parse("""
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/strict supersets").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "superset")) == 2


def test_discard_duplicate_sets():
    program = SymbolicProgram.parse("""
in_set(1,s1).
in_set(2,s1).
in_set(3,s1).
in_set(1,s2).
in_set(2,s2).
in_set(3,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/discard duplicate sets").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "unique")) == 2


def test_strict_subsets_of_disjoint_sets():
    program = SymbolicProgram.parse("""
in_set(2,s4).
in_set(1,s5).
in_set(3,s5).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/strict subsets").
__apply_template__("@dumbo/strict supersets").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name in ["subset", "superset"])) == 0


def test_exactly_one_and_at_most_one_per_group_solve_4_queens():
    import clingo
    program = Template.expand_program(SymbolicProgram.parse("""
cell((R,C)) :- R = 1..4, C = 1..4.
{queen(X) : cell(X)}.
row(R) :- R = 1..4.
col(C) :- C = 1..4.
in_row((R,C),R) :- cell((R,C)).
in_col((R,C),C) :- cell((R,C)).
in_diagonal((R,C),(d,R-C)) :- cell((R,C)).
in_diagonal((R,C),(a,R+C)) :- cell((R,C)).
__apply_template__("@dumbo/exactly one per group", (group, row), (in_group, in_row), (selected, queen)).
__apply_template__("@dumbo/exactly one per group", (group, col), (in_group, in_col), (selected, queen)).
__apply_template__("@dumbo/at most one per group", (in_group, in_diagonal), (selected, queen)).
    """))
    control = clingo.Control(["--models=0", "--warn=none"])
    control.add("base", [], str(program))
    control.ground([("base", [])])
    models = []
    control.solve(on_model=lambda model: models.append(sorted(str(atom) for atom in model.symbols(atoms=True) if atom.name == "queen")))
    assert sorted(models) == [
        ["queen((1,2))", "queen((2,4))", "queen((3,1))", "queen((4,3))"],
        ["queen((1,3))", "queen((2,1))", "queen((3,4))", "queen((4,2))"],
    ]
