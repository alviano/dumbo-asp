<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Grids

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/generate grid`](#dumbogenerate-grid) | Generate `grid/2`, `row/1` and `col/1` from `rows/1` and `cols/1`. |
| [`@dumbo/guess grid values`](#dumboguess-grid-values) | Guess an assignment (`assign/2`) of values (`value/1`) for cells of a grid (`grid/2`). |
| [`@dumbo/enforce clues in assign`](#dumboenforce-clues-in-assign) | Verify that the given clues (`clue/2`) are assigned (`assign/2`) correctly. |
| [`@dumbo/transpose grid`](#dumbotranspose-grid) | Exchange row and column: `assign((R,C),V)` gives `transposed((C,R),V)`. |
| [`@dumbo/cells between in line`](#dumbocells-between-in-line) | Compute the cells strictly between the two cells of each `pair/2` in the same row or column. |
| [`@dumbo/runs in line`](#dumboruns-in-line) | Compute the runs (maximal blocks of consecutive positions) of `on(Line,Pos)` as `run(Line,Index,Start,Length)`. |
| [`@dumbo/connected grid cells`](#dumboconnected-grid-cells) | Require the cells in `cell/2` to form one region of orthogonally adjacent cells. |
| [`@dumbo/grid moves by offsets`](#dumbogrid-moves-by-offsets) | Compute the moves (`move(R1,C1,R2,C2)`) between cells of `grid/2` obtained by adding an offset `offset(DR,DC)`. |
| [`@dumbo/adjacent grid cells`](#dumboadjacent-grid-cells) | Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the grid `grid/2`. |
| [`@dumbo/king adjacent grid cells`](#dumboking-adjacent-grid-cells) | Compute the cells touching each other orthogonally or diagonally (`adjacent(R1,C1,R2,C2)`, in both orders) in the grid `grid/2`. |
| [`@dumbo/cells enclosed in grid`](#dumbocells-enclosed-in-grid) | Split the open cells of the grid `grid/2` (those not in `barrier/2`) into the cells connected to the border of the grid through orthogonally adjacent open… |
| [`@dumbo/no adjacent grid cells`](#dumbono-adjacent-grid-cells) | Forbid two orthogonally adjacent cells both in `cell/2`. |
| [`@dumbo/no 2x2 block`](#dumbono-2x2-block) | Forbid 2x2 blocks of cells all in `cell/2`. |
| [`@dumbo/rectangular regions of grid cells`](#dumborectangular-regions-of-grid-cells) | Require every region of the cells in `cell/2` (a maximal set of orthogonally adjacent cells) to be a filled rectangle. `cell/2` can be guessed. |
| [`@dumbo/neighbor count in grid`](#dumboneighbor-count-in-grid) | Count (`count/3`) for every cell of `grid/2` the cells in `on/2` among its 8 neighbours (king moves). |
| [`@dumbo/line of sight in grid`](#dumboline-of-sight-in-grid) | Compute the cells visible from each cell of `grid/2` along rows and columns (`visible(R1,C1,R2,C2)`): visibility stops at the cells in `blocker/2`. |
| [`@dumbo/regions of grid cells`](#dumboregions-of-grid-cells) | Compute the regions (maximal sets of orthogonally adjacent cells) of the cells in `cell/2`: `region(R,C,Id)` gives the region of each cell, identified by its… |
| [`@dumbo/lines of grid`](#dumbolines-of-grid) | Compute the rows and columns of the grid `grid/2` as lines: `line(Line,Pos,Row,Col)` with `Line = (row,Row)` and `Pos = Col`, or `Line = (col,Col)` and `Pos =… |
| [`@dumbo/single loop in grid`](#dumbosingle-loop-in-grid) | Guess a single closed loop through orthogonally adjacent cells of `cell/2`: `loop(R1,C1,R2,C2)` with (R1,C1) < (R2,C2) for each step, and `on_loop/2` for the… |
| [`@dumbo/visible count along line`](#dumbovisible-count-along-line) | Count (`visible_count(Line,N)`) the positions of each line seen from its start: a position with `value(Line,Pos,V)` is seen if all earlier positions have… |
| [`@dumbo/polyomino placement`](#dumbopolyomino-placement) | Place every shape on the grid `grid/2`, each exactly once and without overlaps: `shape(Shape,DR,DC)` gives the cells of a shape as offsets, and the shape can… |
| [`@dumbo/toroidal adjacent grid cells`](#dumbotoroidal-adjacent-grid-cells) | Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the rectangular grid `grid/2` seen as a torus: the last row is adjacent… |
| [`@dumbo/sliding moves in grid`](#dumbosliding-moves-in-grid) | Compute where a piece sliding from each free cell of `grid/2` in each of the 4 directions stops: `slide(R1,C1,DR,DC,R2,C2)`, with (DR,DC) one of (0,1)… |

### `@dumbo/generate grid`

Generate `grid/2`, `row/1` and `col/1` from `rows/1` and `cols/1`. There must be exactly one instance of `rows/1` and `cols/1`. Rows and columns are 1-indexed.

| | predicate | |
|---|---|---|
| input | `rows/1` | the number of rows |
| input | `cols/1` | the number of columns |
| output | `row/1` | 1..rows |
| output | `col/1` | 1..cols |
| output | `grid(Row,Col)` | cells |

Size: at least 4000 cells (the largest input tried).

```prolog
nrows(2).
ncols(1).
__apply_template__("@dumbo/generate grid", (rows, nrows), (cols, ncols), (grid, cell)).
__expect_model__(row(1), row(2), col(1), cell(1,1), cell(2,1)).
```

<details><summary>More cases</summary>

One row:

```prolog
nrows(1).
ncols(3).
__apply_template__("@dumbo/generate grid", (rows, nrows), (cols, ncols), (grid, cell)).
__expect_model__(cell(1,1), cell(1,2), cell(1,3), col(1), col(2), col(3), row(1)).
```

</details>

### `@dumbo/guess grid values`

Guess an assignment (`assign/2`) of values (`value/1`) for cells of a grid (`grid/2`).

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | cells |
| input | `value/1` | the values |
| output | `assign((Row,Col),Value)` | guessed values, exactly one value per cell |

Size: at least 4000 cells (the largest input tried).

```prolog
cell(1,1).
digit(7).
__apply_template__("@dumbo/guess grid values", (grid, cell), (value, digit), (assign, put)).
__expect_model__(put((1,1),7)).
```

<details><summary>More cases</summary>

All combinations:

```prolog
cell(1,1).
cell(1,2).
digit(1).
digit(2).
__apply_template__("@dumbo/guess grid values", (grid, cell), (value, digit), (assign, put)).
__project__(put).
__expect_models__(4).
__expect_possible__(put((1,1),1), put((1,1),2), put((1,2),1), put((1,2),2)).
```

</details>

### `@dumbo/enforce clues in assign`

Verify that the given clues (`clue/2`) are assigned (`assign/2`) correctly.

| | predicate | |
|---|---|---|
| input | `clue((Row,Col),Value)` | given values |
| input | `assign((Row,Col),Value)` | assignment, usually guessed |

Size: at least 4000 cells (the largest input tried).

```prolog
given((1,1),3).
put((1,1),3).
__apply_template__("@dumbo/enforce clues in assign", (clue, given), (assign, put)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
given((1,1),3).
put((1,1),2).
__apply_template__("@dumbo/enforce clues in assign", (clue, given), (assign, put)).
__expect__(unsat).
```

</details>

### `@dumbo/transpose grid`

Exchange row and column: `assign((R,C),V)` gives `transposed((C,R),V)`. Cells are packed as in the other grid templates: `assign((Row,Col),Value)`. For a plain `cell(R,C)` use [`@dumbo/inverse relation`](closures.md#dumboinverse-relation).

| | predicate | |
|---|---|---|
| input | `assign((Row,Col),Value)` |  |
| output | `transposed((Col,Row),Value)` |  |

Size: at least 4000 cells (the largest input tried).

```prolog
square((1,2),5).
square((3,1),4).
__apply_template__("@dumbo/transpose grid", (assign, square), (transposed, square_t)).
__expect_model__(square_t((2,1),5), square_t((1,3),4)).
```

<details><summary>More cases</summary>

Symmetric Latin squares:

```prolog
size(3).
value(1..3).
__apply_template__("@dumbo/Latin Square").
__apply_template__("@dumbo/transpose grid").
:- assign(C,V), not transposed(C,V).
__project__(assign).
__expect_models__(6).
```

</details>

### `@dumbo/cells between in line`

Compute the cells strictly between the two cells of each `pair/2` in the same row or column. Cells are packed as `(Row,Col)`; pairs not in the same row or column are ignored, and the order of the two cells of a pair does not matter. Typical use: a straight segment drawn between two cells must not pass over an occupied cell, e.g. `:- segment(A,B), between(A,B,X), occupied(X).`

| | predicate | |
|---|---|---|
| input | `pair((R1,C1),(R2,C2))` | pairs of cells |
| output | `between(A,B,X)` | for every cell X strictly between the cells A and B of a pair |

Size: at least 4000 cells (the largest input tried).

```prolog
segment((1,1),(1,4)).
segment((3,2),(1,2)).
segment((1,1),(2,2)).
segment((5,5),(5,6)).
__apply_template__("@dumbo/cells between in line", (pair, segment), (between, crosses)).
__expect_model__(crosses((1,1),(1,4),(1,2)), crosses((1,1),(1,4),(1,3)), crosses((3,2),(1,2),(2,2))).
```

<details><summary>More cases</summary>

Passing over stations is prevented:

```prolog
station((1,1)).
station((1,3)).
station((1,5)).
segment((1,1),(1,3)).
segment((1,1),(1,5)).
segment((1,3),(1,5)).
{track(A,B) : segment(A,B)}.
__apply_template__("@dumbo/cells between in line", (pair, segment), (between, crosses)).
:- track(A,B), crosses(A,B,X), station(X).
:- #count{A,B : track(A,B)} = 0.
__project__(track).
__expect_false__(track((1,1),(1,5))).
__expect_possible__(track((1,1),(1,3)), track((1,3),(1,5))).
__expect_models__(3).
```

</details>

### `@dumbo/runs in line`

Compute the runs (maximal blocks of consecutive positions) of `on(Line,Pos)` as `run(Line,Index,Start,Length)`. Index counts the runs of a line from 1, in increasing order of Start. Positions must be integers; lines can be any term, e.g. `on((row,R),C) :- filled(R,C).` and `on((col,C),R) :- filled(R,C).` for both directions of a grid. Typical use (Nonogram): `:- hint(L,I,N), not run(L,I,_,N).` and `:- run(L,I,_,_), not hint(L,I,_).`; `on/2` can be guessed.

| | predicate | |
|---|---|---|
| input | `on(Line,Pos)` | position Pos of Line is filled |
| output | `run(Line,Index,Start,Length)` | for the Index-th run of Line |

Size: about 2000 cells; beyond that, grounding is what takes too long.

```prolog
filled(1,1).
filled(1,2).
filled(1,4).
on((row,R),C) :- filled(R,C).
on((col,C),R) :- filled(R,C).
__apply_template__("@dumbo/runs in line", (run, block)).
__expect_model__(block((row,1),1,1,2), block((row,1),2,4,1), block((col,1),1,1,1), block((col,2),1,1,1),
            block((col,4),1,1,1)).
```

<details><summary>More cases</summary>

Nonogram:

```prolog
hint((row,1),1,3).
hint((row,2),1,1).
hint((row,3),1,1).
hint((row,3),2,1).
hint((col,1),1,1).
hint((col,1),2,1).
hint((col,2),1,2).
hint((col,3),1,1).
hint((col,3),2,1).
{filled(R,C)} :- R = 1..3, C = 1..3.
on((row,R),C) :- filled(R,C).
on((col,C),R) :- filled(R,C).
__apply_template__("@dumbo/runs in line").
:- hint(L,I,N), not run(L,I,_,N).
:- run(L,I,_,_), not hint(L,I,_).
__project__(filled).
__expect_model__(filled(1,1), filled(1,2), filled(1,3), filled(2,2), filled(3,1), filled(3,3)).
```

Gaps and order:

```prolog
on(l,5).
on(l,1).
on(l,2).
on(l,9).
on(l,8).
on(l,7).
__apply_template__("@dumbo/runs in line").
__expect_model__(run(l,1,1,2), run(l,2,5,1), run(l,3,7,3)).
```

</details>

### `@dumbo/connected grid cells`

Require the cells in `cell/2` to form one region of orthogonally adjacent cells. Cells are given as `cell(Row,Col)` and can be guessed; no cells is accepted. Typical uses: all sea of Nurikabe connected, a single region of shaded cells. For connectivity through arbitrary links see [`@dumbo/connected undirected graph`](graphs.md#dumboconnected-undirected-graph).

| | predicate | |
|---|---|---|
| input | `cell(Row,Col)` | the cells that must form one region |

Size: about 2000 cells; beyond that, grounding is what takes too long.

```prolog
sea(1,1).
sea(1,2).
sea(2,2).
__apply_template__("@dumbo/connected grid cells", (cell, sea)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
sea(1,1).
sea(2,2).
__apply_template__("@dumbo/connected grid cells", (cell, sea)).
__expect__(unsat).
```

No cells or one cell:

```prolog
{sea(1,1); sea(2,2)}.
__apply_template__("@dumbo/connected grid cells", (cell, sea)).
__project__(sea).
__expect_models__(3).
__expect_answer_set__.
```

Two shaded cells of a 2x2 grid:

```prolog
{shaded(R,C) : R = 1..2, C = 1..2} = 2.
__apply_template__("@dumbo/connected grid cells", (cell, shaded)).
__project__(shaded).
__expect_models__(4).
```

</details>

### `@dumbo/grid moves by offsets`

Compute the moves (`move(R1,C1,R2,C2)`) between cells of `grid/2` obtained by adding an offset `offset(DR,DC)`. Give symmetric offsets for symmetric moves, e.g. the 8 knight moves `offset((1;-1),(2;-2)). offset((2;-2),(1;-1)).`. See also [`@dumbo/adjacent grid cells`](grids.md#dumboadjacent-grid-cells) and [`@dumbo/king adjacent grid cells`](grids.md#dumboking-adjacent-grid-cells).

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| input | `offset(DR,DC)` | the allowed moves |
| output | `move(R1,C1,R2,C2)` | if (R2,C2) = (R1+DR,C1+DC) for some offset |

Size: at least 4000 cells (the largest input tried).

```prolog
square(1..3,1..3).
knight_jump((1;-1),(2;-2)).
knight_jump((2;-2),(1;-1)).
:- knight_move(1,1,R,C), (R,C) != (2,3), (R,C) != (3,2).
__apply_template__("@dumbo/grid moves by offsets", (grid, square), (offset, knight_jump), (move, knight_move)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
square(1..2,1..2).
knight_jump(1,1).
__apply_template__("@dumbo/grid moves by offsets", (grid, square), (offset, knight_jump), (move, knight_move)).
__expect_model__(knight_move(1,1,2,2)).
```

</details>

### `@dumbo/adjacent grid cells`

Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the grid `grid/2`. For diagonal neighbours too, see [`@dumbo/king adjacent grid cells`](grids.md#dumboking-adjacent-grid-cells).

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| output | `adjacent(R1,C1,R2,C2)` | for orthogonally adjacent cells |

Size: at least 4000 cells (the largest input tried).

```prolog
cell(1,1).
cell(1,2).
cell(2,1).
__apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, next_to)).
__expect_model__(next_to(1,1,1,2), next_to(1,2,1,1), next_to(1,1,2,1), next_to(2,1,1,1)).
```

<details><summary>More cases</summary>

Diagonal and distant cells:

```prolog
cell(1,1).
cell(2,2).
cell(1,3).
__apply_template__("@dumbo/adjacent grid cells", (grid, cell), (adjacent, next_to)).
__project__(next_to).
__expect_model__.
```

</details>

### `@dumbo/king adjacent grid cells`

Compute the cells touching each other orthogonally or diagonally (`adjacent(R1,C1,R2,C2)`, in both orders) in the grid `grid/2`.

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| output | `adjacent(R1,C1,R2,C2)` | for cells at king-move distance |

Size: about 2000 cells; beyond that, grounding is what takes too long.

```prolog
cell(1,1).
cell(2,2).
cell(3,3).
__apply_template__("@dumbo/king adjacent grid cells", (grid, cell), (adjacent, touching)).
__expect_model__(touching(1,1,2,2), touching(2,2,1,1), touching(2,2,3,3), touching(3,3,2,2)).
```

<details><summary>More cases</summary>

Orthogonal and distant cells:

```prolog
cell(1,1).
cell(1,2).
cell(1,4).
__apply_template__("@dumbo/king adjacent grid cells", (grid, cell), (adjacent, touching)).
__expect_model__(touching(1,1,1,2), touching(1,2,1,1)).
```

</details>

### `@dumbo/cells enclosed in grid`

Split the open cells of the grid `grid/2` (those not in `barrier/2`) into the cells connected to the border of the grid through orthogonally adjacent open cells (`outside/2`) and the others, enclosed by barriers (`enclosed/2`). `barrier/2` comes from the input or from other rules. A border cell is a cell of `grid/2` with fewer than 4 orthogonal neighbours in it, so the grid need not be a rectangle; barriers outside the grid are ignored.

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| input | `barrier(Row,Col)` | the cells that block |
| output | `outside(Row,Col)` | the open cells connected to the border |
| output | `enclosed(Row,Col)` | the open cells enclosed by barriers |

Size: at least 4000 cells (the largest input tried).

```prolog
field(1..4,1..4).
fence(1,2).
fence(2,1).
fence(2,3).
fence(3,2).
__apply_template__("@dumbo/cells enclosed in grid", (grid, field), (barrier, fence), (enclosed, pen)).
__project__(pen).
__expect_model__(pen(2,2)).
```

<details><summary>More cases</summary>

A gap in the barriers:

```prolog
g(1..3,1..3).
b(1,2).
b(2,1).
b(2,3).
__apply_template__("@dumbo/cells enclosed in grid", (grid, g), (barrier, b)).
__project__(enclosed).
__expect_model__.
```

Every cell of a grid with no barriers is outside:

```prolog
g(1..2,1..2).
__apply_template__("@dumbo/cells enclosed in grid", (grid, g), (barrier, b)).
__expect_model__(g(1,1), g(1,2), g(2,1), g(2,2), outside(1,1), outside(1,2), outside(2,1), outside(2,2)).
```

</details>

### `@dumbo/no adjacent grid cells`

Forbid two orthogonally adjacent cells both in `cell/2`. Typical use: Hitori (shaded cells do not touch). To forbid diagonal contact too, use [`@dumbo/king adjacent grid cells`](grids.md#dumboking-adjacent-grid-cells).

| | predicate | |
|---|---|---|
| input | `cell(Row,Col)` | the cells |

Size: at least 4000 cells (the largest input tried).

```prolog
shaded(1,1).
shaded(2,2).
__apply_template__("@dumbo/no adjacent grid cells", (cell, shaded)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
shaded(1,1).
shaded(1,2).
__apply_template__("@dumbo/no adjacent grid cells", (cell, shaded)).
__expect__(unsat).
```

```prolog
shaded(1,1).
shaded(2,1).
__apply_template__("@dumbo/no adjacent grid cells", (cell, shaded)).
__expect__(unsat).
```

</details>

### `@dumbo/no 2x2 block`

Forbid 2x2 blocks of cells all in `cell/2`. Typical uses: Nurikabe (no 2x2 sea), Yin-Yang, Tapa.

| | predicate | |
|---|---|---|
| input | `cell(Row,Col)` | the cells |

Size: at least 4000 cells (the largest input tried).

```prolog
sea(1,1).
sea(1,2).
sea(2,1).
__apply_template__("@dumbo/no 2x2 block", (cell, sea)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
sea(1,1).
sea(1,2).
sea(2,1).
sea(2,2).
__apply_template__("@dumbo/no 2x2 block", (cell, sea)).
__expect__(unsat).
```

</details>

### `@dumbo/rectangular regions of grid cells`

Require every region of the cells in `cell/2` (a maximal set of orthogonally adjacent cells) to be a filled rectangle. `cell/2` can be guessed. The check is local: a region is a rectangle exactly when no 2x2 window of the plane holds 3 of its cells, so it grounds a constraint per window. Apply it once for each set of cells that must form rectangles.

| | predicate | |
|---|---|---|
| input | `cell(Row,Col)` | the cells whose regions must be rectangles |

Size: at least 4000 cells (the largest input tried).

```prolog
cell(1..2,1..3).
{ tile(R,C) : cell(R,C) }.
tile(1,1).
tile(2,3).
:- #count{R,C : tile(R,C)} != 4.
__apply_template__("@dumbo/rectangular regions of grid cells", (cell, tile)).
__expect__(sat).
```

<details><summary>More cases</summary>

An L shape:

```prolog
c(1,1).
c(2,1).
c(2,2).
__apply_template__("@dumbo/rectangular regions of grid cells", (cell, c)).
__expect__(unsat).
```

Two rectangles touching at a corner:

```prolog
c(1,1).
c(1,2).
c(2,3).
c(3,3).
__apply_template__("@dumbo/rectangular regions of grid cells", (cell, c)).
__expect__(sat).
```

A ring is not a rectangle:

```prolog
c(1,1..3).
c(3,1..3).
c(2,1).
c(2,3).
__apply_template__("@dumbo/rectangular regions of grid cells", (cell, c)).
__expect__(unsat).
```

</details>

### `@dumbo/neighbor count in grid`

Count (`count/3`) for every cell of `grid/2` the cells in `on/2` among its 8 neighbours (king moves). Typical use (Minesweeper): `:- hint(R,C,N), not count(R,C,N).`.

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| input | `on(Row,Col)` | the cells to count |
| output | `count(Row,Col,Count)` | Count is the number of neighbours in on/2 |

Size: at least 4000 cells (the largest input tried).

```prolog
grid(1,1).
grid(1,2).
grid(2,1).
grid(2,2).
mine(1,1).
mine(2,2).
__apply_template__("@dumbo/neighbor count in grid", (on, mine), (count, mines_around)).
__expect_model__(mines_around(1,1,1), mines_around(1,2,2), mines_around(2,1,2), mines_around(2,2,1)).
```

<details><summary>More cases</summary>

No mines:

```prolog
grid(1,1..3).
__apply_template__("@dumbo/neighbor count in grid", (on, mine), (count, mines_around)).
__expect_model__(mines_around(1,1,0), mines_around(1,2,0), mines_around(1,3,0)).
```

</details>

### `@dumbo/line of sight in grid`

Compute the cells visible from each cell of `grid/2` along rows and columns (`visible(R1,C1,R2,C2)`): visibility stops at the cells in `blocker/2`. Blockers see nothing and are not seen; `blocker/2` can be guessed. Typical uses: Akari (`lit(R,C) :- lamp(R',C'), visible(R',C',R,C).`), Kuromasu, Skyscrapers-like counts.

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| input (optional) | `blocker(Row,Col)` | the cells that block the view |
| output | `visible(R1,C1,R2,C2)` | if (R2,C2) is seen from (R1,C1) |

Size: about 2000 cells; beyond that, solving is what takes too long.

```prolog
cell(1,1..4).
rock(1,3).
__apply_template__("@dumbo/line of sight in grid", (grid, cell), (blocker, rock), (visible, lit_by)).
__expect_model__(lit_by(1,1,1,2), lit_by(1,2,1,1)).
```

<details><summary>More cases</summary>

Column:

```prolog
cell(1..3,1).
rock(3,1).
__apply_template__("@dumbo/line of sight in grid", (grid, cell), (blocker, rock), (visible, lit_by)).
__expect_model__(lit_by(1,1,2,1), lit_by(2,1,1,1)).
```

</details>

### `@dumbo/regions of grid cells`

Compute the regions (maximal sets of orthogonally adjacent cells) of the cells in `cell/2`: `region(R,C,Id)` gives the region of each cell, identified by its smallest cell `(R',C')`, and `region_size(Id,N)` its number of cells. `cell/2` can be guessed. Typical uses: Nurikabe and Fillomino (`:- hint(R,C,N), region(R,C,Id), not region_size(Id,N).`).

| | predicate | |
|---|---|---|
| input | `cell(Row,Col)` | the cells |
| input (optional) | `wanted_size(Size)` | the only sizes to report in region_size/2 (default: all). With guessed cells it makes the ground program much smaller; give it only if no rule needs the other sizes, e.g. the sizes in the clues when region_size/2 is just compared with the clues |
| output | `region(Row,Col,Id)` | the cell belongs to region Id, a (Row,Col) pair |
| output | `region_size(Id,Size)` | Size is the number of cells of the region |

Size: about 400 cells; beyond that, grounding is what takes too long.

Too slow? If only some sizes matter, give them in the optional input `wanted_size/1`.

```prolog
white(1,1).
white(1,2).
white(2,4).
white(3,4).
__apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size)).
__expect_model__(area(1,1,(1,1)), area(1,2,(1,1)), area(2,4,(2,4)), area(3,4,(2,4)),
            area_size((1,1),2), area_size((2,4),2)).
```

<details><summary>More cases</summary>

L-shape and a single cell:

```prolog
white(1,1).
white(2,1).
white(2,2).
white(4,4).
__apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size)).
__expect_model__(area(1,1,(1,1)), area(2,1,(1,1)), area(2,2,(1,1)), area(4,4,(4,4)), area_size((1,1),3),
            area_size((4,4),1)).
```

A cell that joins two searches, and a hole:

```prolog
white(1,3).
white(2,1).
white(2,3).
white(3,1..3).
white(1,5).
white(2,5).
__apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size)).
__project__(area_size).
__expect_model__(area_size((1,3),6), area_size((1,5),2)).
```

Only the wanted sizes:

```prolog
white(1,1).
white(1,2).
white(3,1).
hint(2).
hint(5).
__apply_template__("@dumbo/regions of grid cells", (cell, white), (region, area), (region_size, area_size), (wanted_size, hint)).
__expect_model__(hint(2), hint(5), white(1,1), white(1,2), white(3,1), area(1,1,(1,1)), area(1,2,(1,1)), area(3,1,(3,1)), area_size((1,1),2)).
```

</details>

### `@dumbo/lines of grid`

Compute the rows and columns of the grid `grid/2` as lines: `line(Line,Pos,Row,Col)` with `Line = (row,Row)` and `Pos = Col`, or `Line = (col,Col)` and `Pos = Row`. Handy to treat rows and columns uniformly, e.g. `on(L,P) :- line(L,P,R,C), filled(R,C).` before [`@dumbo/runs in line`](grids.md#dumboruns-in-line).

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| output | `line(Line,Pos,Row,Col)` |  |

Size: at least 4000 cells (the largest input tried).

```prolog
cell(1,1).
cell(1,2).
__apply_template__("@dumbo/lines of grid", (grid, cell), (line, in_line)).
__expect_model__(in_line((row,1),1,1,1), in_line((row,1),2,1,2), in_line((col,1),1,1,1),
            in_line((col,2),1,1,2)).
```

<details><summary>More cases</summary>

One column:

```prolog
cell(1,1).
cell(2,1).
__apply_template__("@dumbo/lines of grid", (grid, cell), (line, in_line)).
__expect_model__(in_line((col,1),1,1,1), in_line((col,1),2,2,1), in_line((row,1),1,1,1), in_line((row,2),1,2,1)).
```

</details>

### `@dumbo/single loop in grid`

Guess a single closed loop through orthogonally adjacent cells of `cell/2`: `loop(R1,C1,R2,C2)` with (R1,C1) < (R2,C2) for each step, and `on_loop/2` for the visited cells. Each visited cell has exactly two loop neighbours and the loop is connected. Cells can be the centres of a grid (Masyu) or its dots (Slitherlink: then the loop runs along the edges of the grid).

| | predicate | |
|---|---|---|
| input | `cell(Row,Col)` | the cells the loop can visit |
| output | `loop(R1,C1,R2,C2)` | for each step of the loop |
| output | `on_loop(Row,Col)` | the visited cells |

Size: about 2000 cells; beyond that, grounding is what takes too long.

```prolog
dot(1..2,1..2).
__apply_template__("@dumbo/single loop in grid", (cell, dot), (loop, edge), (on_loop, visited)).
__expect_model__(edge(1,1,1,2), edge(1,1,2,1), edge(1,2,2,2), edge(2,1,2,2), visited(1,1), visited(1,2),
            visited(2,1), visited(2,2)).
```

<details><summary>More cases</summary>

```prolog
dot(1..2,1..2).
dot(1,4).
dot(2,4).
dot(1,5).
dot(2,5).
:- not visited(1,1).
:- not visited(1,4).
__apply_template__("@dumbo/single loop in grid", (cell, dot), (loop, edge), (on_loop, visited)).
__expect__(unsat).
```

```prolog
dot(1..2,1..3).
:- visited(1,1).
__apply_template__("@dumbo/single loop in grid", (cell, dot), (loop, edge), (on_loop, visited)).
__expect_model__(edge(1,2,1,3), edge(1,2,2,2), edge(1,3,2,3), edge(2,2,2,3), visited(1,2), visited(1,3),
            visited(2,2), visited(2,3)).
```

</details>

### `@dumbo/visible count along line`

Count (`visible_count(Line,N)`) the positions of each line seen from its start: a position with `value(Line,Pos,V)` is seen if all earlier positions have lower values. Positions are compared in natural order; for the view from the other end, give the line again with reversed positions (e.g. `Pos = Size+1-Col`). Typical use: Skyscrapers clues (V is the height of a building).

| | predicate | |
|---|---|---|
| input | `value(Line,Pos,Value)` |  |
| output | `visible_count(Line,Count)` | Count is the number of visible positions |

Size: about 400 cells; beyond that, grounding is what takes too long.

```prolog
building((row,1),1,2).
building((row,1),2,1).
building((row,1),3,3).
building((row,1),4,3).
__apply_template__("@dumbo/visible count along line", (value, building), (visible_count, seen)).
__expect_model__(seen((row,1),2)).
```

<details><summary>More cases</summary>

Increasing values, and one position:

```prolog
building(l,1,1).
building(l,2,2).
building(l,3,3).
building(m,1,5).
__apply_template__("@dumbo/visible count along line", (value, building), (visible_count, seen)).
__expect_model__(seen(l,3), seen(m,1)).
```

</details>

### `@dumbo/polyomino placement`

Place every shape on the grid `grid/2`, each exactly once and without overlaps: `shape(Shape,DR,DC)` gives the cells of a shape as offsets, and the shape can be rotated (and reflected, if `with_reflections/0` is true). `place(Shape,Orientation,Row,Col)` gives the guessed placement: Orientation 0..3 are the rotations by 90 degrees, 4..7 the rotations of the mirrored shape, and (Row,Col) is where the smallest cell (by row, then column) of the oriented shape goes; `covered(Row,Col,Shape)` gives the covered cells. Orientations that give the same cells are tried once. Typical uses: pentomino and tetromino tiling puzzles. To tile the grid, add `:- grid(R,C), not covered(R,C,_).`; for several copies of a shape, give each copy its own Shape id.

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| input | `shape(Shape,DR,DC)` | for each cell of a shape |
| input (optional) | `with_reflections/0` | allow mirrored shapes |
| output | `place(Shape,Orientation,Row,Col)` |  |
| output | `covered(Row,Col,Shape)` |  |

Size: at least 4000 cells (the largest input tried).

```prolog
board(1..2,1..3).
piece(sq,0,0).
piece(sq,0,1).
piece(sq,1,0).
piece(sq,1,1).
piece(i,0,0).
piece(i,1,0).
:- board(R,C), not on(R,C,_).
:- on(1,1,sq).
__apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
__expect_model__(put(i,2,1,1), put(sq,3,1,2), on(1,1,i), on(2,1,i), on(1,2,sq), on(1,3,sq), on(2,2,sq),
            on(2,3,sq)).
```

<details><summary>More cases</summary>

```prolog
board(1..2,1..2).
piece(i,0,0).
piece(i,0,1).
piece(i,0,2).
__apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
__expect__(unsat).
```

```prolog
board(1,1..3).
piece(i,0,0).
piece(i,1,0).
piece(i,2,0).
__apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
__expect_model__(put(i,3,1,1), on(1,1,i), on(1,2,i), on(1,3,i)).
```

Reflections:

```prolog
board(1..2,1..3).
piece(s,0,1).
piece(s,0,2).
piece(s,1,0).
piece(s,1,1).
with_reflections.
__apply_template__("@dumbo/polyomino placement", (grid, board), (shape, piece), (place, put), (covered, on)).
__project__(on).
__expect_models__(2).
__expect_possible__(on(1,1,s), on(1,3,s)).
```

</details>

### `@dumbo/toroidal adjacent grid cells`

Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the rectangular grid `grid/2` seen as a torus: the last row is adjacent to the first, and the last column to the first. Rows and columns can be any integers; wrapping uses the smallest and largest ones.

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of a rectangular grid |
| output | `adjacent(R1,C1,R2,C2)` | for adjacent cells, with wrap-around |

Size: at least 4000 cells (the largest input tried).

```prolog
cell(1,1..3).
__apply_template__("@dumbo/toroidal adjacent grid cells", (grid, cell), (adjacent, next_to)).
__expect_model__(next_to(1,1,1,2), next_to(1,2,1,1), next_to(1,2,1,3), next_to(1,3,1,2), next_to(1,3,1,1),
            next_to(1,1,1,3)).
```

<details><summary>More cases</summary>

2x2 grid:

```prolog
cell(1..2,1..2).
__apply_template__("@dumbo/toroidal adjacent grid cells", (grid, cell), (adjacent, next_to)).
__expect_model__(next_to(1,1,1,2), next_to(1,1,2,1), next_to(1,2,1,1), next_to(1,2,2,2), next_to(2,1,1,1),
            next_to(2,1,2,2), next_to(2,2,1,2), next_to(2,2,2,1)).
```

</details>

### `@dumbo/sliding moves in grid`

Compute where a piece sliding from each free cell of `grid/2` in each of the 4 directions stops: `slide(R1,C1,DR,DC,R2,C2)`, with (DR,DC) one of (0,1), (0,-1), (1,0), (-1,0), and (R2,C2) the last cell before a cell of `blocker/2` or the border. No atom is reported if the piece cannot move in that direction; `blocker/2` can be guessed. Typical uses: ice-sliding puzzles and the barriers of Ricochet Robots; blockers that change over time (e.g. other robots) are not handled by a single application.

| | predicate | |
|---|---|---|
| input | `grid(Row,Col)` | the cells of the grid |
| input (optional) | `blocker(Row,Col)` | the cells that stop a slide |
| output | `slide(R1,C1,DR,DC,R2,C2)` |  |

Size: at least 4000 cells (the largest input tried).

```prolog
cell(1,1..4).
rock(1,4).
__apply_template__("@dumbo/sliding moves in grid", (grid, cell), (blocker, rock), (slide, slides_to)).
__expect_model__(slides_to(1,1,0,1,1,3), slides_to(1,2,0,1,1,3), slides_to(1,2,0,-1,1,1),
            slides_to(1,3,0,-1,1,1)).
```

<details><summary>More cases</summary>

Column:

```prolog
cell(1..3,1).
rock(1,1).
__apply_template__("@dumbo/sliding moves in grid", (grid, cell), (blocker, rock), (slide, slides_to)).
__expect_model__(slides_to(2,1,1,0,3,1), slides_to(3,1,-1,0,2,1)).
```

</details>
