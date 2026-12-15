from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template


def test_latin_square():
    program = SymbolicProgram.parse("""
size(4).
value(1..4).

clue((1,1),1).
clue((2,2),1).
clue((3,3),1).
clue((4,4),1).

clue((1,2),2).
clue((2,3),2).
clue((3,4),2).
clue((4,1),2).

clue((1,3),3).
%clue((2,4),3).
clue((3,1),3).
clue((4,2),3).

clue((1,4),4).
clue((2,1),4).
clue((3,2),4).
clue((4,3),4).

__apply_template__("@dumbo/Latin Square").
    """)
    program = Template.expand_program(program)
    model = [str(atom) for atom in Model.of_program(program) if str(atom).startswith('assign')]
    assert "assign((2,4),3)" in model


def test_sudoku():
    program = SymbolicProgram.parse("""
size(9).
value(1..9).

clue((1,1),5).  clue((1,2),3).                  clue((1,5),7).
clue((2,1),6).  clue((2,4),1).  clue((2,5),9).  clue((2,6),5).
clue((3,2),9).  clue((3,3),8).                  clue((3,8),6).

clue((4,1),8).  clue((4,5),6).  clue((4,9),3).
clue((5,1),4).  clue((5,4),8).  clue((5,6),3).  clue((5,9),1).
clue((6,1),7).  clue((6,5),2).  clue((6,9),6).

clue((7,2),6).                                  clue((7,7),2).  clue((7,8),8).
clue((8,4),4).  clue((8,5),1).  clue((8,6),9).  clue((8,9),5).
clue((9,5),8).                  clue((9,8),7).  clue((9,9),9).

__apply_template__("@dumbo/Sudoku").
    """)
    program = Template.expand_program(program)
    model = [str(atom) for atom in Model.of_program(program) if str(atom).startswith('assign')]
    assert "assign((1,3),4)" in model



def _models(program: str, show: str) -> list[list[str]]:
    import clingo
    control = clingo.Control(["--models=0", "--warn=none"])
    control.add("base", [], str(Template.expand_program(SymbolicProgram.parse(program))))
    control.ground([("base", [])])
    res = []
    control.solve(on_model=lambda model: res.append(sorted(str(atom) for atom in model.symbols(atoms=True) if atom.name == show)))
    return res


def test_runs_in_line_solves_nonogram():
    # X X X
    # . X .
    # X . X
    models = _models("""
clue((row,1),1,3).
clue((row,2),1,1).
clue((row,3),1,1). clue((row,3),2,1).
clue((col,1),1,1). clue((col,1),2,1).
clue((col,2),1,2).
clue((col,3),1,1). clue((col,3),2,1).

{filled(R,C)} :- R = 1..3, C = 1..3.
on((row,R),C) :- filled(R,C).
on((col,C),R) :- filled(R,C).
__apply_template__("@dumbo/runs in line").
:- clue(L,I,N), not run(L,I,_,N).
:- run(L,I,_,_), not clue(L,I,_).
    """, show="filled")
    assert models == [["filled(1,1)", "filled(1,2)", "filled(1,3)", "filled(2,2)", "filled(3,1)", "filled(3,3)"]]


def test_runs_in_line_with_gaps_and_order():
    program = Template.expand_program(SymbolicProgram.parse("""
on(l,5). on(l,1). on(l,2). on(l,9). on(l,8). on(l,7).
__apply_template__("@dumbo/runs in line").
    """))
    assert Model.of_program(program).filter(when=lambda atom: atom.predicate_name == "run") == \
           Model.of_atoms("run(l,1,1,2) run(l,2,5,1) run(l,3,7,3)".split())


def test_cells_between_prevents_crossing_islands():
    models = _models("""
island((1,1)). island((1,3)). island((1,5)).
candidate((1,1),(1,3)). candidate((1,1),(1,5)). candidate((1,3),(1,5)).
{bridge(A,B) : candidate(A,B)}.
__apply_template__("@dumbo/cells between in line", (pair, candidate), (between, crosses)).
:- bridge(A,B), crosses(A,B,X), island(X).
:- not bridge((1,1),(1,5)), #count{A,B : bridge(A,B)} != 2.
:- #count{A,B : bridge(A,B)} = 0.
    """, show="bridge")
    assert all("bridge((1,1),(1,5))" not in model for model in models)
    assert models == [["bridge((1,1),(1,3))", "bridge((1,3),(1,5))"]]


def test_transpose_grid_gives_symmetric_latin_squares():
    models = _models("""
size(3). value(1..3).
__apply_template__("@dumbo/Latin Square").
__apply_template__("@dumbo/transpose grid").
:- assign(C,V), not transposed(C,V).
    """, show="assign")
    # symmetric Latin squares of order 3: the 3! assignments of values to the first row, each fixing the square
    assert len(models) == 6


def test_connected_grid_cells_with_guess():
    models = _models("""
{shaded(R,C) : R = 1..2, C = 1..2} = 2.
__apply_template__("@dumbo/connected grid cells", (cell, shaded)).
    """, show="shaded")
    assert len(models) == 4
