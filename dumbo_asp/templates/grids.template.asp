__template__("@dumbo/generate grid").
    __doc__(
        "Generate `grid/2`, `row/1` and `col/1` from `rows/1` and `cols/1`.",
        "There must be exactly one instance of `rows/1` and `cols/1`. Rows and columns are 1-indexed."
    ).
    __topic__("grids").
    __input__(rows, 1, "the number of rows").
    __input__(cols, 1, "the number of columns").
    __output__(row, 1, "1..rows").
    __output__(col, 1, "1..cols").
    __output__(grid(Row,Col), "cells").

    __example__.
        nrows(2).
        ncols(1).
        __apply_template__("@dumbo/generate grid", (rows, nrows), (cols, ncols), (grid, cell)).
        __expect_model__(row(1), row(2), col(1), cell(1,1), cell(2,1)).
    __end_example__.

    __test__("one row").
        nrows(1).
        ncols(3).
        __apply_template__("@dumbo/generate grid", (rows, nrows), (cols, ncols), (grid, cell)).
        __expect_model__(cell(1,1), cell(1,2), cell(1,3), col(1), col(2), col(3), row(1)).
    __end_test__.

    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, rows)).
    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, cols)).

    row(1..Rows) :- rows(Rows).
    col(1..Cols) :- cols(Cols).
    grid(Row,Col) :- row(Row), col(Col).
__end__.

__template__("@dumbo/guess grid values").
    __doc__("Guess an assignment (`assign/2`) of values (`value/1`) for cells of a grid (`grid/2`).").
    __topic__("grids").
    __input__(grid(Row,Col), "cells").
    __input__(value, 1, "the values").
    __output__(assign((Row,Col),Value), "guessed values, exactly one value per cell").

    __example__.
        cell(1,1).
        digit(7).
        __apply_template__("@dumbo/guess grid values", (grid, cell), (value, digit), (assign, put)).
        __expect_model__(put((1,1),7)).
    __end_example__.

    __test__("all combinations").
        cell(1,1). cell(1,2).
        digit(1). digit(2).
        __apply_template__("@dumbo/guess grid values", (grid, cell), (value, digit), (assign, put)).
        __project__(put).
        __expect_models__(4).
        __expect_possible__(put((1,1),1), put((1,1),2), put((1,2),1), put((1,2),2)).
    __end_test__.

    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).
    __apply_template__("@dumbo/debug expected some instances (arity 2)", (predicate, grid)).

    {assign((Row,Col),Value) : value(Value)} = 1 :- grid(Row, Col).
__end__.

__template__("@dumbo/enforce clues in assign").
    __doc__("Verify that the given clues (`clue/2`) are assigned (`assign/2`) correctly.").
    __topic__("grids").
    __input__(clue((Row,Col),Value), "given values").
    __input__(assign((Row,Col),Value), "assignment, usually guessed").

    __example__.
        given((1,1),3).
        put((1,1),3).
        __apply_template__("@dumbo/enforce clues in assign", (clue, given), (assign, put)).
        __expect__(sat).
    __end_example__.

    __test__.
        given((1,1),3).
        put((1,1),2).
        __apply_template__("@dumbo/enforce clues in assign", (clue, given), (assign, put)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/debug expected some instances (arity 2)", (predicate, assign)).

    :- clue((Row,Col),Value), not assign((Row,Col),Value).
__end__.

__template__("@dumbo/Latin Square").
    __doc__(
        "Guess a Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.",
        "The guessed Latin Square is stored in `assign/2`."
    ).
    __topic__("Latin squares").
    __input__(size, 1, "the order N").
    __input__(value, 1, "the N values").
    __input__(clue((Row,Col),Value), "given values", optional).
    __output__(assign((Row,Col),Value), "guessed values, rows and columns 1..N").

    __example__.
        size(2).
        value(1..2).
        given((1,1),1).
        __apply_template__("@dumbo/Latin Square", (clue, given), (assign, square)).
        __expect_model__(square((1,1),1), square((1,2),2), square((2,1),2), square((2,2),1)).
    __end_example__.

    __test__("one missing clue").
        size(4).
        value(1..4).
        clue((1,1),1). clue((2,2),1). clue((3,3),1). clue((4,4),1).
        clue((1,2),2). clue((2,3),2). clue((3,4),2). clue((4,1),2).
        clue((1,3),3).                clue((3,1),3). clue((4,2),3).
        clue((1,4),4). clue((2,1),4). clue((3,2),4). clue((4,3),4).
        __apply_template__("@dumbo/Latin Square").
        __expect_true__(assign((2,4),3)).
    __end_test__.

    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, size)).
    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).

    __apply_template__("@dumbo/generate grid", (rows, size), (cols, size), (row, __row), (col, __col), (grid, __grid)).
    __apply_template__("@dumbo/guess grid values", (grid, __grid)).
    __apply_template__("@dumbo/enforce clues in assign").
    % one count per line and value, rather than a constraint per pair of cells
    :- __col(Col), value(Value), #count{Row : assign((Row,Col),Value)} > 1.
    :- __row(Row), value(Value), #count{Col : assign((Row,Col),Value)} > 1.
__end__.

__template__("@dumbo/Sudoku").
    __doc__(
        "Guess a Sudoku solution of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.",
        "The produced solution is stored in `assign/2`."
    ).
    __topic__("Latin squares").
    __input__(size, 1, "the order N, a perfect square").
    __input__(value, 1, "the N values").
    __input__(clue((Row,Col),Value), "given values", optional).
    __output__(assign((Row,Col),Value), "guessed values, rows and columns 1..N").

    __example__.
        size(4).
        value(1..4).
        __apply_template__("@dumbo/Sudoku", (clue, given), (assign, solution)).
        __expect__(sat).
    __end_example__.

    __test__.
        size(4).
        value(1..4).
        given((1,1),1). given((2,2),1).
        __apply_template__("@dumbo/Sudoku", (clue, given), (assign, solution)).
        __expect__(unsat).
    __end_test__.

    __test__("a puzzle").
        size(9).
        value(1..9).
        clue((1,1),5). clue((1,2),3). clue((1,5),7).
        clue((2,1),6). clue((2,4),1). clue((2,5),9). clue((2,6),5).
        clue((3,2),9). clue((3,3),8). clue((3,8),6).
        clue((4,1),8). clue((4,5),6). clue((4,9),3).
        clue((5,1),4). clue((5,4),8). clue((5,6),3). clue((5,9),1).
        clue((6,1),7). clue((6,5),2). clue((6,9),6).
        clue((7,2),6). clue((7,7),2). clue((7,8),8).
        clue((8,4),4). clue((8,5),1). clue((8,6),9). clue((8,9),5).
        clue((9,5),8). clue((9,8),7). clue((9,9),9).
        __apply_template__("@dumbo/Sudoku").
        __expect_models__(1).
        __expect_true__(assign((1,3),4)).
    __end_test__.

    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, size)).
    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).

    __square(X) :- X = 1..Size, size(Size), Size == X * X.
    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, __square)).

    __apply_template__("@dumbo/Latin Square").

    __block((Row', Col'), (Row, Col)) :- Row = 1..Size; Col = 1..Size; Row' = (Row-1) / S; Col' = (Col-1) / S, size(Size), __square(S).
    __in_block(Block) :- __block(Block, _).
    :- __in_block(Block), value(Value), #count{Cell : __block(Block, Cell), assign(Cell,Value)} > 1.
__end__.

__template__("@dumbo/Diagonal Latin Square").
    __doc__(
        "Guess a Diagonal Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.",
        "The guessed Latin Square is stored in `assign/2`.",
        "In addition to Latin Square, a Diagonal Latin Square has no repeating values also in the two diagonals."
    ).
    __topic__("Latin squares").
    __input__(size, 1, "the order N").
    __input__(value, 1, "the N values").
    __input__(clue((Row,Col),Value), "given values", optional).
    __output__(assign((Row,Col),Value), "guessed values, rows and columns 1..N").

    __example__.
        size(4).
        value(1..4).
        __apply_template__("@dumbo/Diagonal Latin Square", (clue, given), (assign, square)).
        __expect__(sat).
    __end_example__.

    __test__.
        size(3).
        value(1..3).
        __apply_template__("@dumbo/Diagonal Latin Square", (clue, given), (assign, square)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/debug expected exactly one instance (arity 1)", (predicate, size)).
    __apply_template__("@dumbo/debug expected some instances (arity 1)", (predicate, value)).

    __apply_template__("@dumbo/Latin Square").

    % main diagonal
    :- value(V), #count{X : assign((X,X),V)} > 1.

    % anti-diagonal
    :- size(N), value(V), #count{X : assign((X,Y),V), X + Y = N + 1} > 1.
__end__.

__template__("@dumbo/Graeco-Latin squares").
    __doc__(
        "Guess two Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`.",
        "The guessed Latin Squares are stored in `assign/2` and `assign'/2`, and when superimposed the ordered paired entries in the positions are all distinct."
    ).
    __topic__("Latin squares").
    __input__(size, 1, "the order N").
    __input__(value, 1, "the N values of the first square").
    __input__(value', 1, "the N values of the second square").
    __input__(clue((Row,Col),Value), "given values of the first square", optional).
    __input__(clue'((Row,Col),Value), "given values of the second square", optional).
    __output__(assign((Row,Col),Value), "first square").
    __output__(assign'((Row,Col),Value), "second square, orthogonal to the first").

    __example__.
        size(3).
        value(1..3).
        symbol(a;b;c).
        __apply_template__("@dumbo/Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
        __expect__(sat).
    __end_example__.

    __test__.
        size(2).
        value(1..2).
        symbol(a;b).
        __apply_template__("@dumbo/Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/Latin Square").
    __apply_template__("@dumbo/Latin Square", (value, value'), (clue, clue'), (assign, assign')).
    :- value(Value), value'(Value'), #count{C : assign(C, Value), assign'(C, Value')} > 1.
    % with as many values as the size, each pair occurs exactly once: requiring it too helps the search
    __pairs_fit :- size(N), #count{V : value(V)} = N, #count{V : value'(V)} = N.
    :- __pairs_fit, value(Value), value'(Value'), #count{C : assign(C, Value), assign'(C, Value')} = 0.
__end__.

__template__("@dumbo/Diagonal Graeco-Latin squares").
    __doc__(
        "Guess two Diagonal Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`.",
        "The guessed Latin Squares are stored in `assign/2` and `assign'/2`, and when superimposed the ordered paired entries in the positions are all distinct."
    ).
    __topic__("Latin squares").
    __input__(size, 1, "the order N").
    __input__(value, 1, "the N values of the first square").
    __input__(value', 1, "the N values of the second square").
    __input__(clue((Row,Col),Value), "given values of the first square", optional).
    __input__(clue'((Row,Col),Value), "given values of the second square", optional).
    __output__(assign((Row,Col),Value), "first diagonal square").
    __output__(assign'((Row,Col),Value), "second diagonal square, orthogonal to the first").

    __example__.
        size(4).
        value(1..4).
        symbol(a;b;c;d).
        __apply_template__("@dumbo/Diagonal Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
        __expect__(sat).
    __end_example__.

    __test__.
        size(3).
        value(1..3).
        symbol(a;b;c).
        __apply_template__("@dumbo/Diagonal Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/Diagonal Latin Square").
    __apply_template__("@dumbo/Diagonal Latin Square", (value, value'), (clue, clue'), (assign, assign')).
    :- value(Value), value'(Value'), #count{C : assign(C, Value), assign'(C, Value')} > 1.
    % with as many values as the size, each pair occurs exactly once: requiring it too helps the search
    __pairs_fit :- size(N), #count{V : value(V)} = N, #count{V : value'(V)} = N.
    :- __pairs_fit, value(Value), value'(Value'), #count{C : assign(C, Value), assign'(C, Value')} = 0.
__end__.

__template__("@dumbo/transpose grid").
    __doc__(
        "Exchange row and column: `assign((R,C),V)` gives `transposed((C,R),V)`.",
        "Cells are packed as in the other grid templates: `assign((Row,Col),Value)`. For a plain `cell(R,C)` use `@dumbo/inverse relation`."
    ).
    __topic__("grids").
    __input__(assign((Row,Col),Value)).
    __output__(transposed((Col,Row),Value)).

    __example__.
        square((1,2),5). square((3,1),4).
        __apply_template__("@dumbo/transpose grid", (assign, square), (transposed, square_t)).
        __expect_model__(square_t((2,1),5), square_t((1,3),4)).
    __end_example__.

    __test__("symmetric Latin squares").
        % the 3! assignments of values to the first row, each fixing a symmetric square
        size(3).
        value(1..3).
        __apply_template__("@dumbo/Latin Square").
        __apply_template__("@dumbo/transpose grid").
        :- assign(C,V), not transposed(C,V).
        __project__(assign).
        __expect_models__(6).
    __end_test__.

    transposed((C,R),V) :- assign((R,C),V).
__end__.

__template__("@dumbo/cells between in line").
    __doc__(
        "Compute the cells strictly between the two cells of each `pair/2` in the same row or column.",
        "Cells are packed as `(Row,Col)`; pairs not in the same row or column are ignored, and the order of the two cells of a pair does not matter.",
        "Typical use: a straight segment drawn between two cells must not pass over an occupied cell, e.g. `:- segment(A,B), between(A,B,X), occupied(X).`"
    ).
    __topic__("grids").
    __input__(pair((R1,C1),(R2,C2)), "pairs of cells").
    __output__(between(A,B,X), "for every cell X strictly between the cells A and B of a pair").

    __example__.
        segment((1,1),(1,4)). segment((3,2),(1,2)). segment((1,1),(2,2)). segment((5,5),(5,6)).
        __apply_template__("@dumbo/cells between in line", (pair, segment), (between, crosses)).
        __expect_model__(crosses((1,1),(1,4),(1,2)), crosses((1,1),(1,4),(1,3)), crosses((3,2),(1,2),(2,2))).
    __end_example__.

    __test__("passing over stations is prevented").
        station((1,1)). station((1,3)). station((1,5)).
        segment((1,1),(1,3)). segment((1,1),(1,5)). segment((1,3),(1,5)).
        {track(A,B) : segment(A,B)}.
        __apply_template__("@dumbo/cells between in line", (pair, segment), (between, crosses)).
        :- track(A,B), crosses(A,B,X), station(X).
        :- #count{A,B : track(A,B)} = 0.
        __project__(track).
        __expect_false__(track((1,1),(1,5))).
        __expect_possible__(track((1,1),(1,3)), track((1,3),(1,5))).
        __expect_models__(3).
    __end_test__.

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
        "Typical use (Nonogram): `:- hint(L,I,N), not run(L,I,_,N).` and `:- run(L,I,_,_), not hint(L,I,_).`; `on/2` can be guessed."
    ).
    __topic__("grids").
    __input__(on(Line,Pos), "position Pos of Line is filled").
    __output__(run(Line,Index,Start,Length), "for the Index-th run of Line").

    __example__.
        filled(1,1). filled(1,2). filled(1,4).
        on((row,R),C) :- filled(R,C).
        on((col,C),R) :- filled(R,C).
        __apply_template__("@dumbo/runs in line", (run, block)).
        __expect_model__(block((row,1),1,1,2), block((row,1),2,4,1), block((col,1),1,1,1), block((col,2),1,1,1),
            block((col,4),1,1,1)).
    __end_example__.

    __test__("nonogram").
        hint((row,1),1,3).
        hint((row,2),1,1).
        hint((row,3),1,1). hint((row,3),2,1).
        hint((col,1),1,1). hint((col,1),2,1).
        hint((col,2),1,2).
        hint((col,3),1,1). hint((col,3),2,1).
        {filled(R,C)} :- R = 1..3, C = 1..3.
        on((row,R),C) :- filled(R,C).
        on((col,C),R) :- filled(R,C).
        __apply_template__("@dumbo/runs in line").
        :- hint(L,I,N), not run(L,I,_,N).
        :- run(L,I,_,_), not hint(L,I,_).
        __project__(filled).
        __expect_model__(filled(1,1), filled(1,2), filled(1,3), filled(2,2), filled(3,1), filled(3,3)).
    __end_test__.

    __test__("gaps and order").
        on(l,5). on(l,1). on(l,2). on(l,9). on(l,8). on(l,7).
        __apply_template__("@dumbo/runs in line").
        __expect_model__(run(l,1,1,2), run(l,2,5,1), run(l,3,7,3)).
    __end_test__.

    __start(L,P) :- on(L,P), not on(L,P-1).
    __end(L,P) :- on(L,P), not on(L,P+1).
    run(L,I,S,E-S+1) :- __start(L,S), E = #min{E' : __end(L,E'), E' >= S}, I = #count{S' : __start(L,S'), S' <= S}.
__end__.

__template__("@dumbo/connected grid cells").
    __doc__(
        "Require the cells in `cell/2` to form one region of orthogonally adjacent cells.",
        "Cells are given as `cell(Row,Col)` and can be guessed; no cells is accepted.",
        "Typical uses: all sea of Nurikabe connected, a single region of shaded cells. For connectivity through arbitrary links see `@dumbo/connected undirected graph`."
    ).
    __topic__("grids").
    __input__(cell(Row,Col), "the cells that must form one region").

    __example__.
        sea(1,1). sea(1,2). sea(2,2).
        __apply_template__("@dumbo/connected grid cells", (cell, sea)).
        __expect__(sat).
    __end_example__.

    __test__.
        sea(1,1). sea(2,2).
        __apply_template__("@dumbo/connected grid cells", (cell, sea)).
        __expect__(unsat).
    __end_test__.

    __test__("no cells or one cell").
        {sea(1,1); sea(2,2)}.
        __apply_template__("@dumbo/connected grid cells", (cell, sea)).
        __project__(sea).
        __expect_models__(3).
        __expect_answer_set__.
    __end_test__.

    __test__("two shaded cells of a 2x2 grid").
        {shaded(R,C) : R = 1..2, C = 1..2} = 2.
        __apply_template__("@dumbo/connected grid cells", (cell, shaded)).
        __project__(shaded).
        __expect_models__(4).
    __end_test__.

    __node((R,C)) :- cell(R,C).
    __link((R,C),(R,C+1)) :- cell(R,C), cell(R,C+1).
    __link((R,C),(R+1,C)) :- cell(R,C), cell(R+1,C).
    __apply_template__("@dumbo/connected undirected graph", (node, __node), (link, __link)).
__end__.

__template__("@dumbo/grid moves by offsets").
    __doc__(
        "Compute the moves (`move(R1,C1,R2,C2)`) between cells of `grid/2` obtained by adding an offset `offset(DR,DC)`.",
        "Give symmetric offsets for symmetric moves, e.g. the 8 knight moves `offset((1;-1),(2;-2)). offset((2;-2),(1;-1)).`. See also `@dumbo/adjacent grid cells` and `@dumbo/king adjacent grid cells`."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __input__(offset(DR,DC), "the allowed moves").
    __output__(move(R1,C1,R2,C2), "if (R2,C2) = (R1+DR,C1+DC) for some offset").

    __example__.
        square(1..3,1..3).
        knight_jump((1;-1),(2;-2)). knight_jump((2;-2),(1;-1)).
        :- knight_move(1,1,R,C), (R,C) != (2,3), (R,C) != (3,2).
        __apply_template__("@dumbo/grid moves by offsets", (grid, square), (offset, knight_jump), (move, knight_move)).
        __expect__(sat).
    __end_example__.

    __test__.
        square(1..2,1..2).
        knight_jump(1,1).
        __apply_template__("@dumbo/grid moves by offsets", (grid, square), (offset, knight_jump), (move, knight_move)).
        __expect_model__(knight_move(1,1,2,2)).
    __end_test__.

    move(R,C,R+DR,C+DC) :- grid(R,C), offset(DR,DC), grid(R+DR,C+DC).
__end__.

__template__("@dumbo/adjacent grid cells").
    __doc__(
        "Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the grid `grid/2`.",
        "For diagonal neighbours too, see `@dumbo/king adjacent grid cells`."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __output__(adjacent(R1,C1,R2,C2), "for orthogonally adjacent cells").

    __example__.
        cell(1,1). cell(1,2). cell(2,1).
        __apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, next_to)).
        __expect_model__(next_to(1,1,1,2), next_to(1,2,1,1), next_to(1,1,2,1), next_to(2,1,1,1)).
    __end_example__.

    __test__("diagonal and distant cells").
        cell(1,1). cell(2,2). cell(1,3).
        __apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, next_to)).
        __project__(next_to).
        __expect_model__.
    __end_test__.

    __offset(0,1). __offset(0,-1). __offset(1,0). __offset(-1,0).
    __apply_template__("@dumbo/grid moves by offsets", (offset, __offset), (move, adjacent)).
__end__.

__template__("@dumbo/king adjacent grid cells").
    __doc__("Compute the cells touching each other orthogonally or diagonally (`adjacent(R1,C1,R2,C2)`, in both orders) in the grid `grid/2`.").
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __output__(adjacent(R1,C1,R2,C2), "for cells at king-move distance").

    __example__.
        cell(1,1). cell(2,2). cell(3,3).
        __apply_template__("@dumbo/king adjacent grid cells", (grid, cell), (adjacent, touching)).
        __expect_model__(touching(1,1,2,2), touching(2,2,1,1), touching(2,2,3,3), touching(3,3,2,2)).
    __end_example__.

    __test__("orthogonal and distant cells").
        cell(1,1). cell(1,2). cell(1,4).
        __apply_template__("@dumbo/king adjacent grid cells", (grid, cell), (adjacent, touching)).
        __expect_model__(touching(1,1,1,2), touching(1,2,1,1)).
    __end_test__.

    __offset(DR,DC) :- DR = -1..1, DC = -1..1, (DR,DC) != (0,0).
    __apply_template__("@dumbo/grid moves by offsets", (offset, __offset), (move, adjacent)).
__end__.

__template__("@dumbo/cells enclosed in grid").
    __doc__(
        "Split the open cells of the grid `grid/2` (those not in `barrier/2`) into the cells connected to the border of the grid through orthogonally adjacent open cells (`outside/2`) and the others, enclosed by barriers (`enclosed/2`).",
        "`barrier/2` comes from the input or from other rules. A border cell is a cell of `grid/2` with fewer than 4 orthogonal neighbours in it, so the grid need not be a rectangle; barriers outside the grid are ignored."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __input__(barrier(Row,Col), "the cells that block").
    __output__(outside(Row,Col), "the open cells connected to the border").
    __output__(enclosed(Row,Col), "the open cells enclosed by barriers").

    __example__.
        field(1..4,1..4).
        fence(1,2). fence(2,1). fence(2,3). fence(3,2).
        __apply_template__("@dumbo/cells enclosed in grid", (grid, field), (barrier, fence), (enclosed, pen)).
        __project__(pen).
        __expect_model__(pen(2,2)).
    __end_example__.

    __test__("a gap in the barriers").
        g(1..3,1..3). b(1,2). b(2,1). b(2,3).
        __apply_template__("@dumbo/cells enclosed in grid", (grid, g), (barrier, b)).
        __project__(enclosed).
        __expect_model__.
    __end_test__.

    __test__("every cell of a grid with no barriers is outside").
        g(1..2,1..2).
        __apply_template__("@dumbo/cells enclosed in grid", (grid, g), (barrier, b)).
        __expect_model__(g(1,1), g(1,2), g(2,1), g(2,2), outside(1,1), outside(1,2), outside(2,1), outside(2,2)).
    __end_test__.

    __apply_template__("@dumbo/adjacent grid cells", (adjacent, __adjacent)).
    __border(R,C) :- grid(R,C), #count{R',C' : __adjacent(R,C,R',C')} < 4.
    outside(R,C) :- __border(R,C), not barrier(R,C).
    outside(R',C') :- outside(R,C), __adjacent(R,C,R',C'), not barrier(R',C').
    enclosed(R,C) :- grid(R,C), not barrier(R,C), not outside(R,C).
__end__.

__template__("@dumbo/no adjacent grid cells").
    __doc__(
        "Forbid two orthogonally adjacent cells both in `cell/2`.",
        "Typical use: Hitori (shaded cells do not touch). To forbid diagonal contact too, use `@dumbo/king adjacent grid cells`."
    ).
    __topic__("grids").
    __input__(cell(Row,Col), "the cells").

    __example__.
        shaded(1,1). shaded(2,2).
        __apply_template__("@dumbo/no adjacent grid cells", (cell, shaded)).
        __expect__(sat).
    __end_example__.

    __test__.
        shaded(1,1). shaded(1,2).
        __apply_template__("@dumbo/no adjacent grid cells", (cell, shaded)).
        __expect__(unsat).
    __end_test__.

    __test__.
        shaded(1,1). shaded(2,1).
        __apply_template__("@dumbo/no adjacent grid cells", (cell, shaded)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, __adjacent)).
    :- __adjacent(_,_,_,_).
__end__.

__template__("@dumbo/no 2x2 block").
    __doc__(
        "Forbid 2x2 blocks of cells all in `cell/2`.",
        "Typical uses: Nurikabe (no 2x2 sea), Yin-Yang, Tapa."
    ).
    __topic__("grids").
    __input__(cell(Row,Col), "the cells").

    __example__.
        sea(1,1). sea(1,2). sea(2,1).
        __apply_template__("@dumbo/no 2x2 block", (cell, sea)).
        __expect__(sat).
    __end_example__.

    __test__.
        sea(1,1). sea(1,2). sea(2,1). sea(2,2).
        __apply_template__("@dumbo/no 2x2 block", (cell, sea)).
        __expect__(unsat).
    __end_test__.

    :- cell(R,C), cell(R,C+1), cell(R+1,C), cell(R+1,C+1).
__end__.

__template__("@dumbo/rectangular regions of grid cells").
    __doc__(
        "Require every region of the cells in `cell/2` (a maximal set of orthogonally adjacent cells) to be a filled rectangle.",
        "`cell/2` can be guessed. The check is local: a region is a rectangle exactly when no 2x2 window of the plane holds 3 of its cells, so it grounds a constraint per window. Apply it once for each set of cells that must form rectangles."
    ).
    __topic__("grids").
    __input__(cell(Row,Col), "the cells whose regions must be rectangles").

    __example__.
        cell(1..2,1..3).
        { tile(R,C) : cell(R,C) }.
        tile(1,1). tile(2,3).
        :- #count{R,C : tile(R,C)} != 4.
        __apply_template__("@dumbo/rectangular regions of grid cells", (cell, tile)).
        __expect__(sat).
    __end_example__.

    __test__("an L shape").
        c(1,1). c(2,1). c(2,2).
        __apply_template__("@dumbo/rectangular regions of grid cells", (cell, c)).
        __expect__(unsat).
    __end_test__.

    __test__("two rectangles touching at a corner").
        c(1,1). c(1,2). c(2,3). c(3,3).
        __apply_template__("@dumbo/rectangular regions of grid cells", (cell, c)).
        __expect__(sat).
    __end_test__.

    __test__("a ring is not a rectangle").
        c(1,1..3). c(3,1..3). c(2,1). c(2,3).
        __apply_template__("@dumbo/rectangular regions of grid cells", (cell, c)).
        __expect__(unsat).
    __end_test__.

    __d(0..1).
    __window(R-DR,C-DC) :- cell(R,C), __d(DR), __d(DC).
    :- __window(R,C), #count{DR,DC : cell(R+DR,C+DC), __d(DR), __d(DC)} = 3.
__end__.

__template__("@dumbo/neighbor count in grid").
    __doc__(
        "Count (`count/3`) for every cell of `grid/2` the cells in `on/2` among its 8 neighbours (king moves).",
        "Typical use (Minesweeper): `:- hint(R,C,N), not count(R,C,N).`."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __input__(on(Row,Col), "the cells to count").
    __output__(count(Row,Col,Count), "Count is the number of neighbours in on/2").

    __example__.
        grid(1,1). grid(1,2). grid(2,1). grid(2,2).
        mine(1,1). mine(2,2).
        __apply_template__("@dumbo/neighbor count in grid", (on, mine), (count, mines_around)).
        __expect_model__(mines_around(1,1,1), mines_around(1,2,2), mines_around(2,1,2), mines_around(2,2,1)).
    __end_example__.

    __test__("no mines").
        grid(1,1..3).
        __apply_template__("@dumbo/neighbor count in grid", (on, mine), (count, mines_around)).
        __expect_model__(mines_around(1,1,0), mines_around(1,2,0), mines_around(1,3,0)).
    __end_test__.

    __apply_template__("@dumbo/king adjacent grid cells", (adjacent, __adjacent)).
    count(R,C,N) :- grid(R,C), N = #count{R',C' : __adjacent(R,C,R',C'), on(R',C')}.
__end__.

__template__("@dumbo/line of sight in grid").
    __doc__(
        "Compute the cells visible from each cell of `grid/2` along rows and columns (`visible(R1,C1,R2,C2)`): visibility stops at the cells in `blocker/2`.",
        "Blockers see nothing and are not seen; `blocker/2` can be guessed.",
        "Typical uses: Akari (`lit(R,C) :- lamp(R',C'), visible(R',C',R,C).`), Kuromasu, Skyscrapers-like counts."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __input__(blocker(Row,Col), "the cells that block the view", optional).
    __output__(visible(R1,C1,R2,C2), "if (R2,C2) is seen from (R1,C1)").

    __example__.
        cell(1,1..4).
        rock(1,3).
        __apply_template__("@dumbo/line of sight in grid", (grid, cell), (blocker, rock), (visible, lit_by)).
        __expect_model__(lit_by(1,1,1,2), lit_by(1,2,1,1)).
    __end_example__.

    __test__("column").
        cell(1..3,1).
        rock(3,1).
        __apply_template__("@dumbo/line of sight in grid", (grid, cell), (blocker, rock), (visible, lit_by)).
        __expect_model__(lit_by(1,1,2,1), lit_by(2,1,1,1)).
    __end_test__.

    __see(R,C,DR,DC,R+DR,C+DC) :- grid(R,C), not blocker(R,C), (DR,DC) = ((0,1);(0,-1);(1,0);(-1,0)),
                                  grid(R+DR,C+DC), not blocker(R+DR,C+DC).
    __see(R,C,DR,DC,R2+DR,C2+DC) :- __see(R,C,DR,DC,R2,C2), grid(R2+DR,C2+DC), not blocker(R2+DR,C2+DC).
    visible(R,C,R2,C2) :- __see(R,C,_,_,R2,C2).
__end__.

__template__("@dumbo/regions of grid cells").
    __doc__(
        "Compute the regions (maximal sets of orthogonally adjacent cells) of the cells in `cell/2`: `region(R,C,Id)` gives the region of each cell, identified by its smallest cell `(R',C')`, and `region_size(Id,N)` its number of cells.",
        "`cell/2` can be guessed. Typical uses: Nurikabe and Fillomino (`:- hint(R,C,N), region(R,C,Id), not region_size(Id,N).`)."
    ).
    __topic__("grids").
    __input__(cell(Row,Col), "the cells").
    __input__(wanted_size(Size), "the only sizes to report in region_size/2 (default: all). With guessed cells it makes the ground program much smaller; give it only if no rule needs the other sizes, e.g. the sizes in the clues when region_size/2 is just compared with the clues", optional).
    __output__(region(Row,Col,Id), "the cell belongs to region Id, a (Row,Col) pair").
    __output__(region_size(Id,Size), "Size is the number of cells of the region").

    __example__.
        white(1,1). white(1,2). white(2,4). white(3,4).
        __apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size)).
        __expect_model__(area(1,1,(1,1)), area(1,2,(1,1)), area(2,4,(2,4)), area(3,4,(2,4)),
            area_size((1,1),2), area_size((2,4),2)).
    __end_example__.

    __test__("L-shape and a single cell").
        white(1,1). white(2,1). white(2,2). white(4,4).
        __apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size)).
        __expect_model__(area(1,1,(1,1)), area(2,1,(1,1)), area(2,2,(1,1)), area(4,4,(4,4)), area_size((1,1),3),
            area_size((4,4),1)).
    __end_test__.

    __test__("a cell that joins two searches, and a hole").
        white(1,3). white(2,1). white(2,3). white(3,1..3). white(1,5). white(2,5).
        __apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size)).
        __project__(area_size).
        __expect_model__(area_size((1,3),6), area_size((1,5),2)).
    __end_test__.

    __test__("only the wanted sizes").
        white(1,1). white(1,2). white(3,1). hint(2). hint(5).
        __apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size), (wanted_size, hint)).
        __expect_model__(hint(2), hint(5), white(1,1), white(1,2), white(3,1), area(1,1,(1,1)), area(1,2,(1,1)), area(3,1,(3,1)), area_size((1,1),2)).
    __end_test__.

    __node((R,C)) :- cell(R,C).
    __apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, __adjacent)).
    __link((R,C),(R',C')) :- __adjacent(R,C,R',C').
    % a region is found by the search from its smallest cell, which has no smaller neighbour: a search stays on the
    % cells after its start, and is beaten if it meets a smaller one
    __has_smaller(X) :- __link(X,Y), Y < X.
    __seed(X) :- __node(X), not __has_smaller(X).
    __reach(S,S) :- __seed(S).
    __reach(S,Y) :- __reach(S,X), __link(X,Y), S < Y.
    __beaten(S) :- __reach(S,X), __link(X,Y), Y < S.
    region(R,C,Id) :- __reach(Id,(R,C)), not __beaten(Id).
    region_size(Id,N) :- region(_,_,Id), not wanted_size(_), N = #count{R,C : region(R,C,Id)}.
    region_size(Id,N) :- region(_,_,Id), wanted_size(N), N = #count{R,C : region(R,C,Id)}.
__end__.

__template__("@dumbo/lines of grid").
    __doc__(
        "Compute the rows and columns of the grid `grid/2` as lines: `line(Line,Pos,Row,Col)` with `Line = (row,Row)` and `Pos = Col`, or `Line = (col,Col)` and `Pos = Row`.",
        "Handy to treat rows and columns uniformly, e.g. `on(L,P) :- line(L,P,R,C), filled(R,C).` before `@dumbo/runs in line`."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __output__(line(Line,Pos,Row,Col)).

    __example__.
        cell(1,1). cell(1,2).
        __apply_template__("@dumbo/lines of grid", (grid, cell), (line, in_line)).
        __expect_model__(in_line((row,1),1,1,1), in_line((row,1),2,1,2), in_line((col,1),1,1,1),
            in_line((col,2),1,1,2)).
    __end_example__.

    __test__("one column").
        cell(1,1). cell(2,1).
        __apply_template__("@dumbo/lines of grid", (grid, cell), (line, in_line)).
        __expect_model__(in_line((col,1),1,1,1), in_line((col,1),2,2,1), in_line((row,1),1,1,1), in_line((row,2),1,2,1)).
    __end_test__.

    line((row,R),C,R,C) :- grid(R,C).
    line((col,C),R,R,C) :- grid(R,C).
__end__.

__template__("@dumbo/single loop in grid").
    __doc__(
        "Guess a single closed loop through orthogonally adjacent cells of `cell/2`: `loop(R1,C1,R2,C2)` with (R1,C1) < (R2,C2) for each step, and `on_loop/2` for the visited cells.",
        "Each visited cell has exactly two loop neighbours and the loop is connected. Cells can be the centres of a grid (Masyu) or its dots (Slitherlink: then the loop runs along the edges of the grid)."
    ).
    __topic__("grids").
    __input__(cell(Row,Col), "the cells the loop can visit").
    __output__(loop(R1,C1,R2,C2), "for each step of the loop").
    __output__(on_loop(Row,Col), "the visited cells").

    __example__.
        dot(1..2,1..2).
        __apply_template__("@dumbo/single loop in grid", (cell, dot), (loop, edge), (on_loop, visited)).
        __expect_model__(edge(1,1,1,2), edge(1,1,2,1), edge(1,2,2,2), edge(2,1,2,2), visited(1,1), visited(1,2),
            visited(2,1), visited(2,2)).
    __end_example__.

    __test__.
        dot(1..2,1..2). dot(1,4). dot(2,4). dot(1,5). dot(2,5).
        :- not visited(1,1).
        :- not visited(1,4).
        __apply_template__("@dumbo/single loop in grid", (cell, dot), (loop, edge), (on_loop, visited)).
        __expect__(unsat).
    __end_test__.

    __test__.
        dot(1..2,1..3).
        :- visited(1,1).
        __apply_template__("@dumbo/single loop in grid", (cell, dot), (loop, edge), (on_loop, visited)).
        __expect_model__(edge(1,2,1,3), edge(1,2,2,2), edge(1,3,2,3), edge(2,2,2,3), visited(1,2), visited(1,3),
            visited(2,2), visited(2,3)).
    __end_test__.

    __apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, __adjacent)).
    __adj((R,C),(R',C')) :- __adjacent(R,C,R',C'), (R,C) < (R',C').
    {__step(X,Y) : __adj(X,Y)}.
    loop(R1,C1,R2,C2) :- __step((R1,C1),(R2,C2)).
    __node(X) :- __step(X,_).
    __node(Y) :- __step(_,Y).
    on_loop(R,C) :- __node((R,C)).
    :- __node(X), #count{Y : __step(X,Y); Y : __step(Y,X)} != 2.
    :- not __node(_).
    __apply_template__("@dumbo/connected undirected graph", (node, __node), (link, __step)).
__end__.

__template__("@dumbo/visible count along line").
    __doc__(
        "Count (`visible_count(Line,N)`) the positions of each line seen from its start: a position with `value(Line,Pos,V)` is seen if all earlier positions have lower values.",
        "Positions are compared in natural order; for the view from the other end, give the line again with reversed positions (e.g. `Pos = Size+1-Col`).",
        "Typical use: Skyscrapers clues (V is the height of a building)."
    ).
    __topic__("grids").
    __input__(value(Line,Pos,Value)).
    __output__(visible_count(Line,Count), "Count is the number of visible positions").

    __example__.
        building((row,1),1,2). building((row,1),2,1). building((row,1),3,3). building((row,1),4,3).
        __apply_template__("@dumbo/visible count along line", (value, building), (visible_count, seen)).
        __expect_model__(seen((row,1),2)).
    __end_example__.

    __test__("increasing values, and one position").
        building(l,1,1). building(l,2,2). building(l,3,3). building(m,1,5).
        __apply_template__("@dumbo/visible count along line", (value, building), (visible_count, seen)).
        __expect_model__(seen(l,3), seen(m,1)).
    __end_test__.

    __line(L) :- value(L,_,_).
    __hidden(L,P) :- value(L,P,H), value(L,P',H'), P' < P, H' >= H.
    visible_count(L,N) :- __line(L), N = #count{P : value(L,P,_), not __hidden(L,P)}.
__end__.

__template__("@dumbo/polyomino placement").
    __doc__(
        "Place every shape on the grid `grid/2`, each exactly once and without overlaps: `shape(Shape,DR,DC)` gives the cells of a shape as offsets, and the shape can be rotated (and reflected, if `with_reflections/0` is true).",
        "`place(Shape,Orientation,Row,Col)` gives the guessed placement: Orientation 0..3 are the rotations by 90 degrees, 4..7 the rotations of the mirrored shape, and (Row,Col) is where the smallest cell (by row, then column) of the oriented shape goes; `covered(Row,Col,Shape)` gives the covered cells. Orientations that give the same cells are tried once.",
        "Typical uses: pentomino and tetromino tiling puzzles. To tile the grid, add `:- grid(R,C), not covered(R,C,_).`; for several copies of a shape, give each copy its own Shape id."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __input__(shape(Shape,DR,DC), "for each cell of a shape").
    __input__(with_reflections, 0, "allow mirrored shapes", optional).
    __output__(place(Shape,Orientation,Row,Col)).
    __output__(covered(Row,Col,Shape)).

    __example__.
        board(1..2,1..3).
        piece(sq,0,0). piece(sq,0,1). piece(sq,1,0). piece(sq,1,1).
        piece(i,0,0). piece(i,1,0).
        :- board(R,C), not on(R,C,_).
        :- on(1,1,sq).
        __apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
        __expect_model__(put(i,2,1,1), put(sq,3,1,2), on(1,1,i), on(2,1,i), on(1,2,sq), on(1,3,sq), on(2,2,sq),
            on(2,3,sq)).
    __end_example__.

    __test__.
        board(1..2,1..2).
        piece(i,0,0). piece(i,0,1). piece(i,0,2).
        __apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
        __expect__(unsat).
    __end_test__.

    __test__.
        board(1,1..3).
        piece(i,0,0). piece(i,1,0). piece(i,2,0).
        __apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
        __expect_model__(put(i,3,1,1), on(1,1,i), on(1,2,i), on(1,3,i)).
    __end_test__.

    __test__("reflections").
        board(1..2,1..3).
        piece(s,0,1). piece(s,0,2). piece(s,1,0). piece(s,1,1).
        with_reflections.
        __apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
        __project__(on).
        __expect_models__(2).
        __expect_possible__(on(1,1,s), on(1,3,s)).
    __end_test__.

    __shape(S) :- shape(S,_,_).
    __orient(S,0,DR,DC) :- shape(S,DR,DC).
    __orient(S,O+1,DC,-DR) :- __orient(S,O,DR,DC), O < 3.
    __orient(S,O+4,DR,-DC) :- __orient(S,O,DR,DC), O < 4, with_reflections.
    __corner(S,O,MR,MC) :- __orient(S,O,_,_), (MR,MC) = #min{(DR,DC) : __orient(S,O,DR,DC)}.
    __norm(S,O,DR-MR,DC-MC) :- __orient(S,O,DR,DC), __corner(S,O,MR,MC).
    __set((S,O)) :- __norm(S,O,_,_).
    __in_set((S,DR,DC),(S,O)) :- __norm(S,O,DR,DC).
    __apply_template__("@dumbo/discard duplicate sets", (set, __set), (in_set, __in_set), (unique, __unique)).
    __fits(S,O,R,C) :- __unique((S,O)), grid(R,C), grid(R+DR,C+DC) : __norm(S,O,DR,DC).
    {place(S,O,R,C) : __fits(S,O,R,C)} = 1 :- __shape(S).
    covered(R+DR,C+DC,S) :- place(S,O,R,C), __norm(S,O,DR,DC).
    :- grid(R,C), #count{S : covered(R,C,S)} > 1.
__end__.

__template__("@dumbo/toroidal adjacent grid cells").
    __doc__(
        "Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the rectangular grid `grid/2` seen as a torus: the last row is adjacent to the first, and the last column to the first.",
        "Rows and columns can be any integers; wrapping uses the smallest and largest ones."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of a rectangular grid").
    __output__(adjacent(R1,C1,R2,C2), "for adjacent cells, with wrap-around").

    __example__.
        cell(1,1..3).
        __apply_template__("@dumbo/toroidal adjacent grid cells", (grid, cell), (adjacent, next_to)).
        __expect_model__(next_to(1,1,1,2), next_to(1,2,1,1), next_to(1,2,1,3), next_to(1,3,1,2), next_to(1,3,1,1),
            next_to(1,1,1,3)).
    __end_example__.

    __test__("2x2 grid").
        cell(1..2,1..2).
        __apply_template__("@dumbo/toroidal adjacent grid cells", (grid, cell), (adjacent, next_to)).
        __expect_model__(next_to(1,1,1,2), next_to(1,1,2,1), next_to(1,2,1,1), next_to(1,2,2,2), next_to(2,1,1,1),
            next_to(2,1,2,2), next_to(2,2,1,2), next_to(2,2,2,1)).
    __end_test__.

    __apply_template__("@dumbo/collect argument 1 of 2", (input, grid), (output, __row)).
    __apply_template__("@dumbo/collect argument 2 of 2", (input, grid), (output, __col)).
    __apply_template__("@dumbo/successor in natural order", (element, __row), (next, __next_row), (first, __first_row), (last, __last_row)).
    __apply_template__("@dumbo/successor in natural order", (element, __col), (next, __next_col), (first, __first_col), (last, __last_col)).
    __down(R,R') :- __next_row(R,R').
    __down(R,R') :- __last_row(R), __first_row(R'), R != R'.
    __right(C,C') :- __next_col(C,C').
    __right(C,C') :- __last_col(C), __first_col(C'), C != C'.
    adjacent(R,C,R',C) :- grid(R,C), __down(R,R'), grid(R',C).
    adjacent(R,C,R,C') :- grid(R,C), __right(C,C'), grid(R,C').
    adjacent(R',C',R,C) :- adjacent(R,C,R',C').
__end__.

__template__("@dumbo/sliding moves in grid").
    __doc__(
        "Compute where a piece sliding from each free cell of `grid/2` in each of the 4 directions stops: `slide(R1,C1,DR,DC,R2,C2)`, with (DR,DC) one of (0,1), (0,-1), (1,0), (-1,0), and (R2,C2) the last cell before a cell of `blocker/2` or the border.",
        "No atom is reported if the piece cannot move in that direction; `blocker/2` can be guessed. Typical uses: ice-sliding puzzles and the barriers of Ricochet Robots; blockers that change over time (e.g. other robots) are not handled by a single application."
    ).
    __topic__("grids").
    __input__(grid(Row,Col), "the cells of the grid").
    __input__(blocker(Row,Col), "the cells that stop a slide", optional).
    __output__(slide(R1,C1,DR,DC,R2,C2)).

    __example__.
        cell(1,1..4).
        rock(1,4).
        __apply_template__("@dumbo/sliding moves in grid", (grid, cell), (blocker, rock), (slide, slides_to)).
        __expect_model__(slides_to(1,1,0,1,1,3), slides_to(1,2,0,1,1,3), slides_to(1,2,0,-1,1,1),
            slides_to(1,3,0,-1,1,1)).
    __end_example__.

    __test__("column").
        cell(1..3,1).
        rock(1,1).
        __apply_template__("@dumbo/sliding moves in grid", (grid, cell), (blocker, rock), (slide, slides_to)).
        __expect_model__(slides_to(2,1,1,0,3,1), slides_to(3,1,-1,0,2,1)).
    __end_test__.

    % the end of a slide is passed back from the cell where it stops: linear in the cells (with given blockers)
    __direction(0,1). __direction(0,-1). __direction(1,0). __direction(-1,0).
    __free(R,C) :- grid(R,C), not blocker(R,C).
    __end(R,C,DR,DC,R,C) :- __free(R,C), __direction(DR,DC), not __free(R+DR,C+DC).
    __end(R-DR,C-DC,DR,DC,R',C') :- __end(R,C,DR,DC,R',C'), __free(R-DR,C-DC).
    slide(R,C,DR,DC,R',C') :- __end(R,C,DR,DC,R',C'), (R',C') != (R,C).
__end__.
