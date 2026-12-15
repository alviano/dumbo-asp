__template__("@dumbo/generate grid").
    __doc__("Generate `grid/2`, `row/1` and `col/1` from `rows/1` and `cols/1`.").
    __doc__("There must be exactly one instance of `rows/1` and `cols/1`.").
    __doc__("Rows and columns are 1-indexed.").
    __topic__("grids").
    __input__("rows", 1, "the number of rows").
    __input__("cols", 1, "the number of columns").
    __output__("row", 1, "1..rows").
    __output__("col", 1, "1..cols").
    __output__("grid", 2, "cells (Row,Col)").
    __example__("__apply_template__(\"@dumbo/generate grid\", (rows, height), (cols, width), (grid, cell)).").
    __test__("height(2). width(1).", "row(1). row(2). col(1). cell(1,1). cell(2,1).").

    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, rows)).
    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, cols)).

    row(1..Rows) :- rows(Rows).
    col(1..Cols) :- cols(Cols).
    grid(Row,Col) :- row(Row), col(Col).
__end__.

__template__("@dumbo/guess grid values").
    __doc__("Guess an assignment (`assign/2`) of values (`value/1`) for cells of a grid (`grid/2).").
    __topic__("grids").
    __input__("grid", 2, "cells (Row,Col)").
    __input__("value", 1, "the values").
    __output__("assign", 2, "guessed ((Row,Col),Value), exactly one value per cell").
    __example__("__apply_template__(\"@dumbo/guess grid values\", (grid, cell), (value, digit), (assign, put)).").
    __test__("cell(1,1). digit(7).", "put((1,1),7).").

    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).
    __apply_template__("@dumbo/debug expected some instances (arity 2)", (predicate, grid)).

    {assign((Row,Col),Value) : value(Value)} = 1 :- grid(Row, Col).
__end__.

__template__("@dumbo/enforce clues in assign").
    __doc__("Verify that the given clues (`clue/2`) are assigned (`assign/2`) correctly.").
    __topic__("grids").
    __input__("clue", 2, "given ((Row,Col),Value)").
    __input__("assign", 2, "assignment ((Row,Col),Value), usually guessed").
    __example__("__apply_template__(\"@dumbo/enforce clues in assign\", (clue, given), (assign, put)).").
    __test__("given((1,1),3). put((1,1),3).", "SAT").
    __test__("given((1,1),3). put((1,1),2).", "UNSAT").

    __apply_template__("@dumbo/debug expected some instances (arity 2)", (predicate, assign)).

    :- clue((Row,Col),Value), not assign((Row,Col),Value).
__end__.

__template__("@dumbo/Latin Square").
    __doc__(
        "Guess a Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.",
        "The guessed Latin Square is stored in `assign/2`."
    ).
    __topic__("Latin squares").
    __input__("size", 1, "the order N").
    __input__("value", 1, "the N values").
    __input__("clue", 2, "given ((Row,Col),Value); may be empty").
    __output__("assign", 2, "guessed ((Row,Col),Value), rows and columns 1..N").
    __example__("__apply_template__(\"@dumbo/Latin Square\", (clue, given), (assign, square)).").
    __test__("size(2). value(1..2). given((1,1),1).", "square((1,1),1). square((1,2),2). square((2,1),2). square((2,2),1).").

    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, size)).
    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).

    __apply_template__("@dumbo/generate grid", (rows, size), (cols, size), (row, __row), (col, __col), (grid, __grid)).
    __apply_template__("@dumbo/guess grid values", (grid, __grid)).
    __apply_template__("@dumbo/enforce clues in assign").
    :- assign((Row,Col),Value), assign((Row',Col),Value), Row < Row'.
    :- assign((Row,Col),Value), assign((Row,Col'),Value), Col < Col'.
__end__.

__template__("@dumbo/Sudoku").
    __doc__(
        "Guess a Sudoku solution of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.",
        "The produced solution is stored in `assign/2`."
    ).
    __topic__("Latin squares").
    __input__("size", 1, "the order N, a perfect square").
    __input__("value", 1, "the N values").
    __input__("clue", 2, "given ((Row,Col),Value); may be empty").
    __output__("assign", 2, "guessed ((Row,Col),Value), rows and columns 1..N").
    __example__("__apply_template__(\"@dumbo/Sudoku\", (clue, given), (assign, solution)).").
    __test__("size(4). value(1..4).", "SAT").
    __test__("size(4). value(1..4). given((1,1),1). given((2,2),1).", "UNSAT").

    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, size)).
    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).

    __square(X) :- X = 1..Size, size(Size), Size == X * X.
    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, __square)).

    __apply_template__("@dumbo/Latin Square").

    __block((Row', Col'), (Row, Col)) :- Row = 1..Size; Col = 1..Size; Row' = (Row-1) / S; Col' = (Col-1) / S, size(Size), __square(S).
    :- __block(Block, Cell), __block(Block, Cell'), Cell < Cell';
        assign(Cell,Value), assign(Cell',Value).
__end__.

__template__("@dumbo/Diagonal Latin Square").
    __doc__(
        "Guess a Diagonal Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.",
        "The guessed Latin Square is stored in `assign/2`.",
        "In addition to Latin Square, a Diagonal Latin Square has no repeating values also in the two diagonals."
    ).
    __topic__("Latin squares").
    __input__("size", 1, "the order N").
    __input__("value", 1, "the N values").
    __input__("clue", 2, "given ((Row,Col),Value); may be empty").
    __output__("assign", 2, "guessed ((Row,Col),Value), rows and columns 1..N").
    __example__("__apply_template__(\"@dumbo/Diagonal Latin Square\", (clue, given), (assign, square)).").
    __test__("size(4). value(1..4).", "SAT").
    __test__("size(3). value(1..3).", "UNSAT").
    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, size)).
    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).

    __apply_template__("@dumbo/Latin Square").

    % main diagonal
    :- assign((X,X),V), assign((Y,Y),V), X < Y.

    % anti-diagonal
    :- size(N), assign((X,Y),V), assign((X2,Y2),V), X + Y = N + 1, X2 + Y2 = N + 1, (X,Y) != (X2,Y2).
__end__.

__template__("@dumbo/Graeco-Latin squares").
    __doc__(
        "Guess two Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`.",
        "The guessed Latin Squares are stored in `assign/2` and `assign'/2`, and when superimposed the ordered paired entries in the positions are all distinct."
    ).
    __topic__("Latin squares").
    __input__("size", 1, "the order N").
    __input__("value", 1, "the N values of the first square").
    __input__("value'", 1, "the N values of the second square").
    __input__("clue", 2, "given ((Row,Col),Value) of the first square; may be empty").
    __input__("clue'", 2, "given ((Row,Col),Value) of the second square; may be empty").
    __output__("assign", 2, "first square ((Row,Col),Value)").
    __output__("assign'", 2, "second square, orthogonal to the first").
    __example__("__apply_template__(\"@dumbo/Graeco-Latin squares\", (value', symbol), (assign, first), (assign', second)).").
    __test__("size(3). value(1..3). symbol(a;b;c).", "SAT").
    __test__("size(2). value(1..2). symbol(a;b).", "UNSAT").
    __apply_template__("@dumbo/Latin Square").
    __apply_template__("@dumbo/Latin Square", (value, value'), (clue, clue'), (assign, assign')).
    :- assign(C1, Value), assign'(C1, Value'), assign(C2, Value), assign'(C2, Value'), C1 < C2.
__end__.

__template__("@dumbo/Diagonal Graeco-Latin squares").
    __doc__(
        "Guess two Diagonal Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`.",
        "The guessed Latin Squares are stored in `assign/2` and `assign'/2`, and when superimposed the ordered paired entries in the positions are all distinct."
    ).
    __topic__("Latin squares").
    __input__("size", 1, "the order N").
    __input__("value", 1, "the N values of the first square").
    __input__("value'", 1, "the N values of the second square").
    __input__("clue", 2, "given ((Row,Col),Value) of the first square; may be empty").
    __input__("clue'", 2, "given ((Row,Col),Value) of the second square; may be empty").
    __output__("assign", 2, "first diagonal square ((Row,Col),Value)").
    __output__("assign'", 2, "second diagonal square, orthogonal to the first").
    __example__("__apply_template__(\"@dumbo/Diagonal Graeco-Latin squares\", (value', symbol), (assign, first), (assign', second)).").
    __test__("size(4). value(1..4). symbol(a;b;c;d).", "SAT").
    __test__("size(3). value(1..3). symbol(a;b;c).", "UNSAT").
    __apply_template__("@dumbo/Diagonal Latin Square").
    __apply_template__("@dumbo/Diagonal Latin Square", (value, value'), (clue, clue'), (assign, assign')).
    :- assign(C1, Value), assign'(C1, Value'), assign(C2, Value), assign'(C2, Value'), C1 < C2.
__end__.

__template__("@dumbo/transpose grid").
    __doc__(
        "Exchange row and column: `assign((R,C),V)` gives `transposed((C,R),V)`.",
        "Cells are packed as in the other grid templates: `assign((Row,Col),Value)`. For a plain `cell(R,C)` use `@dumbo/inverse relation`."
    ).
    __topic__("grids").
    __input__("assign", 2, "((Row,Col),Value)").
    __output__("transposed", 2, "((Col,Row),Value)").
    __example__("__apply_template__(\"@dumbo/transpose grid\", (assign, square), (transposed, square_t)).").
    __test__("square((1,2),5). square((3,1),4).", "square_t((2,1),5). square_t((1,3),4).").

    transposed((C,R),V) :- assign((R,C),V).
__end__.

__template__("@dumbo/cells between in line").
    __doc__(
        "Compute the cells strictly between the two cells of each `pair/2` in the same row or column.",
        "Cells are packed as `(Row,Col)`; pairs not in the same row or column are ignored, and the order of the two cells of a pair does not matter.",
        "Typical use: Hashi bridges must not cross islands or other bridges, e.g. `:- bridge(A,B), between(A,B,X), island(X).`"
    ).
    __topic__("grids").
    __input__("pair", 2, "pairs of cells ((R1,C1),(R2,C2))").
    __output__("between", 3, "(A,B,X) for every cell X strictly between the cells A and B of a pair").
    __example__("__apply_template__(\"@dumbo/cells between in line\", (pair, candidate), (between, crosses)).").
    __test__("candidate((1,1),(1,4)). candidate((3,2),(1,2)). candidate((1,1),(2,2)). candidate((5,5),(5,6)).",
             "crosses((1,1),(1,4),(1,2)). crosses((1,1),(1,4),(1,3)). crosses((3,2),(1,2),(2,2)).").

    between((R,C1),(R,C2),(R,C)) :- pair((R,C1),(R,C2)), C = C1+1..C2-1.
    between((R,C1),(R,C2),(R,C)) :- pair((R,C1),(R,C2)), C = C2+1..C1-1.
    between((R1,C),(R2,C),(R,C)) :- pair((R1,C),(R2,C)), R = R1+1..R2-1.
    between((R1,C),(R2,C),(R,C)) :- pair((R1,C),(R2,C)), R = R2+1..R1-1.
__end__.

__template__("@dumbo/runs in line").
    __doc__(
        "Compute the runs (maximal blocks of consecutive positions) of `on(Line,Pos)` as `run(Line,Index,Start,Length)`.",
        "Index counts the runs of a line from 1, in increasing order of Start.",
        "Positions must be integers; lines can be any term, e.g. `on((row,R),C) :- filled(R,C).` and `on((col,C),R) :- filled(R,C).` for both directions of a grid.",
        "Typical use (Nonogram): `:- clue(L,I,N), not run(L,I,_,N).` and `:- run(L,I,_,_), not clue(L,I,_).`; `on/2` can be guessed."
    ).
    __topic__("grids").
    __input__("on", 2, "(Line,Pos): position Pos of Line is filled").
    __output__("run", 4, "(Line,Index,Start,Length) for the Index-th run of Line").
    __example__(
        "on((row,R),C) :- filled(R,C).",
        "on((col,C),R) :- filled(R,C).",
        "__apply_template__(\"@dumbo/runs in line\", (run, block))."
    ).
    __test__("filled(1,1). filled(1,2). filled(1,4).",
             "block((row,1),1,1,2). block((row,1),2,4,1). block((col,1),1,1,1). block((col,2),1,1,1). block((col,4),1,1,1).").

    __start(L,P) :- on(L,P), not on(L,P-1).
    __end(L,P) :- on(L,P), not on(L,P+1).
    run(L,I,S,E-S+1) :- __start(L,S), E = #min{E' : __end(L,E'), E' >= S}, I = #count{S' : __start(L,S'), S' <= S}.
__end__.

__template__("@dumbo/connected grid cells").
    __doc__(
        "Require the cells in `cell/2` to form one region of orthogonally adjacent cells.",
        "Cells are given as `cell(Row,Col)` and can be guessed; no cells is accepted.",
        "Typical uses: all water of Nurikabe connected, a single region of shaded cells. For connectivity through bridges or other links see `@dumbo/connected undirected graph`."
    ).
    __topic__("grids").
    __input__("cell", 2, "(Row,Col) of the cells that must form one region").
    __example__("__apply_template__(\"@dumbo/connected grid cells\", (cell, water)).").
    __test__("water(1,1). water(1,2). water(2,2).", "SAT").
    __test__("water(1,1). water(2,2).", "UNSAT").

    __node((R,C)) :- cell(R,C).
    __link((R,C),(R,C+1)) :- cell(R,C), cell(R,C+1).
    __link((R,C),(R+1,C)) :- cell(R,C), cell(R+1,C).
    __apply_template__("@dumbo/connected undirected graph", (node, __node), (link, __link)).
__end__.
