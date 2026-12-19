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

__template__("@dumbo/grid moves by offsets").
    __doc__(
        "Compute the moves (`move(R1,C1,R2,C2)`) between cells of `grid/2` obtained by adding an offset `offset(DR,DC)`.",
        "Give symmetric offsets for symmetric moves, e.g. the 8 knight moves `offset((1;-1),(2;-2)). offset((2;-2),(1;-1)).`. See also `@dumbo/adjacent grid cells` and `@dumbo/king adjacent grid cells`."
    ).
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __input__("offset", 2, "(DR,DC) of the allowed moves").
    __output__("move", 4, "(R1,C1,R2,C2) if (R2,C2) = (R1+DR,C1+DC) for some offset").
    __example__("__apply_template__(\"@dumbo/grid moves by offsets\", (grid, square), (offset, knight_jump), (move, knight_move)).").
    __test__("square(1..3,1..3). knight_jump((1;-1),(2;-2)). knight_jump((2;-2),(1;-1)). :- knight_move(1,1,R,C), (R,C) != (2,3), (R,C) != (3,2).", "SAT").
    __test__("square(1..2,1..2). knight_jump(1,1).", "knight_move(1,1,2,2).").

    move(R,C,R+DR,C+DC) :- grid(R,C), offset(DR,DC), grid(R+DR,C+DC).
__end__.

__template__("@dumbo/adjacent grid cells").
    __doc__(
        "Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the grid `grid/2`.",
        "For diagonal neighbours too, see `@dumbo/king adjacent grid cells`."
    ).
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __output__("adjacent", 4, "(R1,C1,R2,C2) for orthogonally adjacent cells").
    __example__("__apply_template__(\"@dumbo/adjacent grid cells\", (grid, cell), (adjacent, next_to)).").
    __test__("cell(1,1). cell(1,2). cell(2,1).", "next_to(1,1,1,2). next_to(1,2,1,1). next_to(1,1,2,1). next_to(2,1,1,1).").

    __offset(0,1). __offset(0,-1). __offset(1,0). __offset(-1,0).
    __apply_template__("@dumbo/grid moves by offsets", (offset, __offset), (move, adjacent)).
__end__.

__template__("@dumbo/king adjacent grid cells").
    __doc__("Compute the cells touching each other orthogonally or diagonally (`adjacent(R1,C1,R2,C2)`, in both orders) in the grid `grid/2`.").
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __output__("adjacent", 4, "(R1,C1,R2,C2) for cells at king-move distance").
    __example__("__apply_template__(\"@dumbo/king adjacent grid cells\", (grid, cell), (adjacent, touching)).").
    __test__("cell(1,1). cell(2,2). cell(3,3).", "touching(1,1,2,2). touching(2,2,1,1). touching(2,2,3,3). touching(3,3,2,2).").

    __offset(DR,DC) :- DR = -1..1, DC = -1..1, (DR,DC) != (0,0).
    __apply_template__("@dumbo/grid moves by offsets", (offset, __offset), (move, adjacent)).
__end__.

__template__("@dumbo/no adjacent grid cells").
    __doc__(
        "Forbid two orthogonally adjacent cells both in `cell/2`.",
        "Typical use: Hitori (shaded cells do not touch). To forbid diagonal contact too, use `@dumbo/king adjacent grid cells`."
    ).
    __topic__("grids").
    __input__("cell", 2, "(Row,Col) of the cells").
    __example__("__apply_template__(\"@dumbo/no adjacent grid cells\", (cell, shaded)).").
    __test__("shaded(1,1). shaded(2,2).", "SAT").
    __test__("shaded(1,1). shaded(1,2).", "UNSAT").
    __test__("shaded(1,1). shaded(2,1).", "UNSAT").

    __apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, __adjacent)).
    :- __adjacent(_,_,_,_).
__end__.

__template__("@dumbo/no 2x2 block").
    __doc__(
        "Forbid 2x2 blocks of cells all in `cell/2`.",
        "Typical uses: Nurikabe (no 2x2 water), Yin-Yang, Tapa."
    ).
    __topic__("grids").
    __input__("cell", 2, "(Row,Col) of the cells").
    __example__("__apply_template__(\"@dumbo/no 2x2 block\", (cell, water)).").
    __test__("water(1,1). water(1,2). water(2,1).", "SAT").
    __test__("water(1,1). water(1,2). water(2,1). water(2,2).", "UNSAT").

    :- cell(R,C), cell(R,C+1), cell(R+1,C), cell(R+1,C+1).
__end__.

__template__("@dumbo/neighbor count in grid").
    __doc__(
        "Count (`count/3`) for every cell of `grid/2` the cells in `on/2` among its 8 neighbours (king moves).",
        "Typical use (Minesweeper): `:- clue(R,C,N), not count(R,C,N).`."
    ).
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __input__("on", 2, "(Row,Col) of the cells to count").
    __output__("count", 3, "(Row,Col,Number of neighbours in on/2)").
    __example__("__apply_template__(\"@dumbo/neighbor count in grid\", (on, mine), (count, mines_around)).").
    __test__("grid(1,1). grid(1,2). grid(2,1). grid(2,2). mine(1,1). mine(2,2).",
             "mines_around(1,1,1). mines_around(1,2,2). mines_around(2,1,2). mines_around(2,2,1).").

    __apply_template__("@dumbo/king adjacent grid cells", (adjacent, __adjacent)).
    count(R,C,N) :- grid(R,C), N = #count{R',C' : __adjacent(R,C,R',C'), on(R',C')}.
__end__.

__template__("@dumbo/line of sight in grid").
    __doc__(
        "Compute the cells visible from each cell of `grid/2` along rows and columns (`visible(R1,C1,R2,C2)`): visibility stops at the cells in `blocker/2`.",
        "Blockers see nothing and are not seen; `blocker/2` can be guessed.",
        "Typical uses: Akari (`lit(R,C) :- bulb(R',C'), visible(R',C',R,C).`), Kuromasu, Skyscrapers-like counts."
    ).
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __input__("blocker", 2, "(Row,Col) of the cells that block the view").
    __output__("visible", 4, "(R1,C1,R2,C2) if (R2,C2) is seen from (R1,C1)").
    __example__("__apply_template__(\"@dumbo/line of sight in grid\", (grid, cell), (blocker, wall), (visible, lit_by)).").
    __test__("cell(1,1..4). wall(1,3).", "lit_by(1,1,1,2). lit_by(1,2,1,1).").

    __see(R,C,DR,DC,R+DR,C+DC) :- grid(R,C), not blocker(R,C), (DR,DC) = ((0,1);(0,-1);(1,0);(-1,0)),
                                  grid(R+DR,C+DC), not blocker(R+DR,C+DC).
    __see(R,C,DR,DC,R2+DR,C2+DC) :- __see(R,C,DR,DC,R2,C2), grid(R2+DR,C2+DC), not blocker(R2+DR,C2+DC).
    visible(R,C,R2,C2) :- __see(R,C,_,_,R2,C2).
__end__.

__template__("@dumbo/regions of grid cells").
    __doc__(
        "Compute the regions (maximal sets of orthogonally adjacent cells) of the cells in `cell/2`: `region(R,C,Id)` gives the region of each cell, identified by its smallest cell `(R',C')`, and `region_size(Id,N)` its number of cells.",
        "`cell/2` can be guessed. Typical uses: Nurikabe and Fillomino (`:- clue(R,C,N), region(R,C,Id), not region_size(Id,N).`)."
    ).
    __topic__("grids").
    __input__("cell", 2, "(Row,Col) of the cells").
    __output__("region", 3, "(Row,Col,Id): the cell belongs to region Id, a (Row,Col) pair").
    __output__("region_size", 2, "(Id,Number of cells of the region)").
    __example__("__apply_template__(\"@dumbo/regions of grid cells\", (cell, white), (region, island), (region_size, island_size)).").
    __test__("white(1,1). white(1,2). white(2,4). white(3,4).",
             "island(1,1,(1,1)). island(1,2,(1,1)). island(2,4,(2,4)). island(3,4,(2,4)). island_size((1,1),2). island_size((2,4),2).").

    __node((R,C)) :- cell(R,C).
    __apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, __adjacent)).
    __link((R,C),(R',C')) :- __adjacent(R,C,R',C').
    __apply_template__("@dumbo/equivalence closure", (element, __node), (relation, __link), (closure, __same)).
    region(R,C,Id) :- cell(R,C), Id = #min{X : __same((R,C),X)}.
    region_size(Id,N) :- region(_,_,Id), N = #count{R,C : region(R,C,Id)}.
__end__.

__template__("@dumbo/lines of grid").
    __doc__(
        "Compute the rows and columns of the grid `grid/2` as lines: `line(Line,Pos,Row,Col)` with `Line = (row,Row)` and `Pos = Col`, or `Line = (col,Col)` and `Pos = Row`.",
        "Handy to treat rows and columns uniformly, e.g. `on(L,P) :- line(L,P,R,C), filled(R,C).` before `@dumbo/runs in line`."
    ).
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __output__("line", 4, "(Line,Pos,Row,Col)").
    __example__("__apply_template__(\"@dumbo/lines of grid\", (grid, cell), (line, in_line)).").
    __test__("cell(1,1). cell(1,2).", "in_line((row,1),1,1,1). in_line((row,1),2,1,2). in_line((col,1),1,1,1). in_line((col,2),1,1,2).").

    line((row,R),C,R,C) :- grid(R,C).
    line((col,C),R,R,C) :- grid(R,C).
__end__.

__template__("@dumbo/single loop in grid").
    __doc__(
        "Guess a single closed loop through orthogonally adjacent cells of `cell/2`: `loop(R1,C1,R2,C2)` with (R1,C1) < (R2,C2) for each step, and `on_loop/2` for the visited cells.",
        "Each visited cell has exactly two loop neighbours and the loop is connected. Cells can be the centres of a grid (Masyu) or its dots (Slitherlink: then the loop runs along the edges of the grid)."
    ).
    __topic__("grids").
    __input__("cell", 2, "(Row,Col) of the cells the loop can visit").
    __output__("loop", 4, "(R1,C1,R2,C2) for each step of the loop").
    __output__("on_loop", 2, "(Row,Col) of the visited cells").
    __example__("__apply_template__(\"@dumbo/single loop in grid\", (cell, dot), (loop, edge), (on_loop, visited)).").
    __test__("dot(1..2,1..2).", "edge(1,1,1,2). edge(1,1,2,1). edge(1,2,2,2). edge(2,1,2,2). visited(1..2,1..2).").
    __test__("dot(1..2,1..2). dot(1,4). dot(2,4). dot(1,5). dot(2,5). :- not visited(1,1). :- not visited(1,4).", "UNSAT").
    __test__("dot(1..2,1..3). :- visited(1,1).", "edge(1,2,1,3). edge(1,2,2,2). edge(1,3,2,3). edge(2,2,2,3). visited(1..2,2..3).").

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
        "Count (`visible_count(Line,N)`) the positions of each line seen from its start: a position with `height(Line,Pos,H)` is seen if all earlier positions are lower.",
        "Positions are compared in natural order; for the view from the other end, give the line again with reversed positions (e.g. `Pos = Size+1-Col`).",
        "Typical use: Skyscrapers clues."
    ).
    __topic__("grids").
    __input__("height", 3, "(Line,Pos,Height)").
    __output__("visible_count", 2, "(Line,Number of visible positions)").
    __example__("__apply_template__(\"@dumbo/visible count along line\", (height, building), (visible_count, seen)).").
    __test__("building((row,1),1,2). building((row,1),2,1). building((row,1),3,3). building((row,1),4,3).", "seen((row,1),2).").

    __line(L) :- height(L,_,_).
    __hidden(L,P) :- height(L,P,H), height(L,P',H'), P' < P, H' >= H.
    visible_count(L,N) :- __line(L), N = #count{P : height(L,P,_), not __hidden(L,P)}.
__end__.

__template__("@dumbo/polyomino placement").
    __doc__(
        "Place every shape on the grid `grid/2`, each exactly once and without overlaps: `shape(Shape,DR,DC)` gives the cells of a shape as offsets, and the shape can be rotated (and reflected, if `with_reflections/0` is true).",
        "`place(Shape,Orientation,Row,Col)` gives the guessed placement and `covered(Row,Col,Shape)` the covered cells. Rotations that give the same cells are tried once.",
        "Typical uses: pentomino and tetromino tiling puzzles. To tile the grid, add `:- grid(R,C), not covered(R,C,_).`; for several copies of a shape, give each copy its own Shape id."
    ).
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __input__("shape", 3, "(Shape,DR,DC) for each cell of a shape").
    __input__("with_reflections", 0, "optional: allow mirrored shapes").
    __output__("place", 4, "(Shape,Orientation,Row,Col)").
    __output__("covered", 3, "(Row,Col,Shape)").
    __example__("__apply_template__(\"@dumbo/polyomino placement\", (grid, board), (shape, piece), (place, put), (covered, on)).").
    __test__("board(1..2,1..3). piece(sq,0,0). piece(sq,0,1). piece(sq,1,0). piece(sq,1,1). piece(i,0,0). piece(i,1,0). :- board(R,C), not on(R,C,_). :- on(1,1,sq).",
             "put(i,2,1,1). put(sq,3,1,2). on(1,1,i). on(2,1,i). on(1,2,sq). on(1,3,sq). on(2,2,sq). on(2,3,sq).").
    __test__("board(1..2,1..2). piece(i,0,0). piece(i,0,1). piece(i,0,2).", "UNSAT").
    __test__("board(1,1..3). piece(i,0,0). piece(i,1,0). piece(i,2,0).", "put(i,3,1,1). on(1,1,i). on(1,2,i). on(1,3,i).").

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
    __input__("grid", 2, "(Row,Col) of the cells of a rectangular grid").
    __output__("adjacent", 4, "(R1,C1,R2,C2) for adjacent cells, with wrap-around").
    __example__("__apply_template__(\"@dumbo/toroidal adjacent grid cells\", (grid, cell), (adjacent, next_to)).").
    __test__("cell(1,1..3).",
             "next_to(1,1,1,2). next_to(1,2,1,1). next_to(1,2,1,3). next_to(1,3,1,2). next_to(1,3,1,1). next_to(1,1,1,3).").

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
        "No atom is reported if the piece cannot move in that direction; `blocker/2` can be guessed. Typical uses: ice-sliding puzzles and walls of Ricochet Robots; blockers that change over time (e.g. other robots) are not handled by a single application."
    ).
    __topic__("grids").
    __input__("grid", 2, "(Row,Col) of the cells of the grid").
    __input__("blocker", 2, "(Row,Col) of the cells that stop a slide").
    __output__("slide", 6, "(R1,C1,DR,DC,R2,C2)").
    __example__("__apply_template__(\"@dumbo/sliding moves in grid\", (grid, cell), (blocker, wall), (slide, slides_to)).").
    __test__("cell(1,1..4). wall(1,4).", "slides_to(1,1,0,1,1,3). slides_to(1,2,0,1,1,3). slides_to(1,2,0,-1,1,1). slides_to(1,3,0,-1,1,1).").

    __apply_template__("@dumbo/line of sight in grid", (visible, __visible)).
    __direction(0,1). __direction(0,-1). __direction(1,0). __direction(-1,0).
    __towards(R,C,0,DC,R,C') :- __visible(R,C,R,C'), __direction(0,DC), (C'-C)*DC > 0.
    __towards(R,C,DR,0,R',C) :- __visible(R,C,R',C), __direction(DR,0), (R'-R)*DR > 0.
    slide(R,C,DR,DC,R',C') :- __towards(R,C,DR,DC,R',C'), not __towards(R,C,DR,DC,R'+DR,C'+DC).
__end__.
