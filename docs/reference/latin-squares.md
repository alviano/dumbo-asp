<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Latin squares

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/Latin Square`](#dumbolatin-square) | Guess a Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`. |
| [`@dumbo/Sudoku`](#dumbosudoku) | Guess a Sudoku solution of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`. |
| [`@dumbo/Diagonal Latin Square`](#dumbodiagonal-latin-square) | Guess a Diagonal Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`. |
| [`@dumbo/Graeco-Latin squares`](#dumbograeco-latin-squares) | Guess two Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`. |
| [`@dumbo/Diagonal Graeco-Latin squares`](#dumbodiagonal-graeco-latin-squares) | Guess two Diagonal Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`. |

### `@dumbo/Latin Square`

Guess a Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`. The guessed Latin Square is stored in `assign/2`.

| | predicate | |
|---|---|---|
| input | `size/1` | the order N |
| input | `value/1` | the N values |
| input (optional) | `clue((Row,Col),Value)` | given values |
| output | `assign((Row,Col),Value)` | guessed values, rows and columns 1..N |

Size: about 2000 elements; beyond that, solving is what takes too long.

```prolog
size(2).
value(1..2).
given((1,1),1).
__apply_template__("@dumbo/Latin Square", (clue, given), (assign, square)).
__expect_model__(square((1,1),1), square((1,2),2), square((2,1),2), square((2,2),1)).
```

<details><summary>More cases</summary>

One missing clue:

```prolog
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
clue((3,1),3).
clue((4,2),3).
clue((1,4),4).
clue((2,1),4).
clue((3,2),4).
clue((4,3),4).
__apply_template__("@dumbo/Latin Square").
__expect_true__(assign((2,4),3)).
```

</details>

### `@dumbo/Sudoku`

Guess a Sudoku solution of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`. The produced solution is stored in `assign/2`.

| | predicate | |
|---|---|---|
| input | `size/1` | the order N, a perfect square |
| input | `value/1` | the N values |
| input (optional) | `clue((Row,Col),Value)` | given values |
| output | `assign((Row,Col),Value)` | guessed values, rows and columns 1..N |

Size: about 1000 elements; beyond that, solving is what takes too long.

```prolog
size(4).
value(1..4).
__apply_template__("@dumbo/Sudoku", (clue, given), (assign, solution)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
size(4).
value(1..4).
given((1,1),1).
given((2,2),1).
__apply_template__("@dumbo/Sudoku", (clue, given), (assign, solution)).
__expect__(unsat).
```

A puzzle:

```prolog
size(9).
value(1..9).
clue((1,1),5).
clue((1,2),3).
clue((1,5),7).
clue((2,1),6).
clue((2,4),1).
clue((2,5),9).
clue((2,6),5).
clue((3,2),9).
clue((3,3),8).
clue((3,8),6).
clue((4,1),8).
clue((4,5),6).
clue((4,9),3).
clue((5,1),4).
clue((5,4),8).
clue((5,6),3).
clue((5,9),1).
clue((6,1),7).
clue((6,5),2).
clue((6,9),6).
clue((7,2),6).
clue((7,7),2).
clue((7,8),8).
clue((8,4),4).
clue((8,5),1).
clue((8,6),9).
clue((8,9),5).
clue((9,5),8).
clue((9,8),7).
clue((9,9),9).
__apply_template__("@dumbo/Sudoku").
__expect_models__(1).
__expect_true__(assign((1,3),4)).
```

</details>

### `@dumbo/Diagonal Latin Square`

Guess a Diagonal Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`. The guessed Latin Square is stored in `assign/2`. In addition to Latin Square, a Diagonal Latin Square has no repeating values also in the two diagonals.

| | predicate | |
|---|---|---|
| input | `size/1` | the order N |
| input | `value/1` | the N values |
| input (optional) | `clue((Row,Col),Value)` | given values |
| output | `assign((Row,Col),Value)` | guessed values, rows and columns 1..N |

Size: about 2000 elements; beyond that, solving is what takes too long.

```prolog
size(4).
value(1..4).
__apply_template__("@dumbo/Diagonal Latin Square", (clue, given), (assign, square)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
size(3).
value(1..3).
__apply_template__("@dumbo/Diagonal Latin Square", (clue, given), (assign, square)).
__expect__(unsat).
```

</details>

### `@dumbo/Graeco-Latin squares`

Guess two Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`. The guessed Latin Squares are stored in `assign/2` and `assign'/2`, and when superimposed the ordered paired entries in the positions are all distinct.

| | predicate | |
|---|---|---|
| input | `size/1` | the order N |
| input | `value/1` | the N values of the first square |
| input | `value'/1` | the N values of the second square |
| input (optional) | `clue((Row,Col),Value)` | given values of the first square |
| input (optional) | `clue'((Row,Col),Value)` | given values of the second square |
| output | `assign((Row,Col),Value)` | first square |
| output | `assign'((Row,Col),Value)` | second square, orthogonal to the first |

Size: about 50 elements; beyond that, solving is what takes too long.

```prolog
size(3).
value(1..3).
symbol(a;b;c).
__apply_template__("@dumbo/Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
size(2).
value(1..2).
symbol(a;b).
__apply_template__("@dumbo/Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
__expect__(unsat).
```

</details>

### `@dumbo/Diagonal Graeco-Latin squares`

Guess two Diagonal Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`. The guessed Latin Squares are stored in `assign/2` and `assign'/2`, and when superimposed the ordered paired entries in the positions are all distinct.

| | predicate | |
|---|---|---|
| input | `size/1` | the order N |
| input | `value/1` | the N values of the first square |
| input | `value'/1` | the N values of the second square |
| input (optional) | `clue((Row,Col),Value)` | given values of the first square |
| input (optional) | `clue'((Row,Col),Value)` | given values of the second square |
| output | `assign((Row,Col),Value)` | first diagonal square |
| output | `assign'((Row,Col),Value)` | second diagonal square, orthogonal to the first |

Size: about 50 elements; beyond that, solving is what takes too long.

```prolog
size(4).
value(1..4).
symbol(a;b;c;d).
__apply_template__("@dumbo/Diagonal Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
size(3).
value(1..3).
symbol(a;b;c).
__apply_template__("@dumbo/Diagonal Graeco-Latin squares", (value', symbol), (assign, first), (assign', second)).
__expect__(unsat).
```

</details>
