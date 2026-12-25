<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Utilities

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/exact copy (arity N)`](#dumboexact-copy-arity-n) | Copy `input/N` into `output/N` (N = 0..9); `__debug__` atoms are derived if `output/N` is also derived outside the template. |
| [`@dumbo/collect arguments (arity N)`](#dumbocollect-arguments-arity-n) | Collect in `output/1` every argument of every `input/N` atom (N = 1..9), for example the nodes of the edges in `link/2`. |
| [`@dumbo/collect argument I of N`](#dumbocollect-argument-i-of-n) | Collect in `output/1` the I-th argument of every `input/N` atom (1 <= I <= N <= 9), for example the sources of the edges in `link/2`. |
| [`@dumbo/cartesian product`](#dumbocartesian-product) | Compute the cartesian product (`product/2`) of the elements in `left/1` and `right/1`. |
| [`@dumbo/range from bound`](#dumborange-from-bound) | Compute the integers from 1 to N (`value/1`) for every N in `bound/1`, e.g. the values of a grid from its size. |
| [`@dumbo/default value`](#dumbodefault-value) | Copy `input/1` into `output/1`, or use the values in `default/1` if `input/1` is empty. |
| [`@dumbo/order-encoded integer guess`](#dumboorder-encoded-integer-guess) | Guess an integer `value(X,V)` in Min..Max for every variable with `range(X,Min,Max)` (none if Min > Max), using the order encoding: `geq(X,V)` holds iff the… |

### `@dumbo/exact copy (arity N)`

Copy `input/N` into `output/N` (N = 0..9); `__debug__` atoms are derived if `output/N` is also derived outside the template.

One template per arity, `@dumbo/exact copy (arity 0)` to `@dumbo/exact copy (arity 9)`; shown for `@dumbo/exact copy (arity 2)`.

| | predicate | |
|---|---|---|
| input | `input/2` | the atoms to copy |
| output | `output/2` | the copy |

```prolog
edge(1,2).
__apply_template__("@dumbo/exact copy (arity 2)", (input, edge), (output, link)).
__expect_model__(link(1,2)).
```

<details><summary>More cases</summary>

```prolog
link(2,3).
__apply_template__("@dumbo/exact copy (arity 2)", (input, edge), (output, link)).
__expect_model__(link(2,3), __debug__("@dumbo/exact copy (arity 2): unexpected ", link(2,3), " without ", edge(2,3))).
```

</details>

### `@dumbo/collect arguments (arity N)`

Collect in `output/1` every argument of every `input/N` atom (N = 1..9), for example the nodes of the edges in `link/2`.

One template per arity, `@dumbo/collect arguments (arity 1)` to `@dumbo/collect arguments (arity 9)`; shown for `@dumbo/collect arguments (arity 2)`.

| | predicate | |
|---|---|---|
| input | `input/2` | the atoms whose arguments are collected |
| output | `output/1` | the collected arguments |

```prolog
link(1,2).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__expect_model__(node(1), node(2)).
```

<details><summary>More cases</summary>

```prolog
link(1,2). link(2,3).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__expect_model__(node(1), node(2), node(3)).
```

</details>

### `@dumbo/collect argument I of N`

Collect in `output/1` the I-th argument of every `input/N` atom (1 <= I <= N <= 9), for example the sources of the edges in `link/2`.

One template per arity, `@dumbo/collect argument 1 of 1` to `@dumbo/collect argument 9 of 9`; shown for `@dumbo/collect argument 1 of 2`.

| | predicate | |
|---|---|---|
| input | `input/2` | the atoms whose argument is collected |
| output | `output/1` | the collected arguments |

```prolog
link(1,2).
__apply_template__("@dumbo/collect argument 1 of 2", (input, link), (output, source)).
__expect_model__(source(1)).
```

<details><summary>More cases</summary>

```prolog
link(1,2). link(2,3).
__apply_template__("@dumbo/collect argument 1 of 2", (input, link), (output, source)).
__expect_model__(source(1), source(2)).
```

</details>

### `@dumbo/cartesian product`

Compute the cartesian product (`product/2`) of the elements in `left/1` and `right/1`.

| | predicate | |
|---|---|---|
| input | `left/1` | the first components |
| input | `right/1` | the second components |
| output | `product(Left,Right)` | for every pair |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
nurse(ann).
nurse(bob).
day(mon).
__apply_template__("@dumbo/cartesian product", (left, nurse), (right, day), (product, slot)).
__expect_model__(slot(ann,mon), slot(bob,mon)).
```

<details><summary>More cases</summary>

Empty right side:

```prolog
nurse(ann).
nurse(bob).
__apply_template__("@dumbo/cartesian product", (left, nurse), (right, day), (product, slot)).
__project__(slot).
__expect_model__.
```

</details>

### `@dumbo/range from bound`

Compute the integers from 1 to N (`value/1`) for every N in `bound/1`, e.g. the values of a grid from its size.

| | predicate | |
|---|---|---|
| input | `bound/1` | the upper bound(s) |
| output | `value/1` | the integers 1..N |

Size: at least 4000 elements (the largest input tried).

```prolog
size(3).
__apply_template__("@dumbo/range from bound", (bound, size), (value, digit)).
__expect_model__(digit(1), digit(2), digit(3)).
```

<details><summary>More cases</summary>

Several bounds, and 0:

```prolog
size(0).
size(2).
__apply_template__("@dumbo/range from bound", (bound, size), (value, digit)).
__expect_model__(digit(1), digit(2)).
```

</details>

### `@dumbo/default value`

Copy `input/1` into `output/1`, or use the values in `default/1` if `input/1` is empty. Handy for optional parameters of templates, e.g. a priority level that defaults to 0.

| | predicate | |
|---|---|---|
| input (optional) | `input/1` | given values |
| input | `default/1` | the values to use if `input/1` is empty |
| output | `output/1` | `input/1` if not empty, `default/1` otherwise |

Size: at least 4000 elements (the largest input tried).

```prolog
standard_size(9).
__apply_template__("@dumbo/default value", (input, given_size), (default, standard_size), (output, size)).
__expect_model__(size(9)).
```

<details><summary>More cases</summary>

```prolog
standard_size(9).
given_size(4).
__apply_template__("@dumbo/default value", (input, given_size), (default, standard_size), (output, size)).
__expect_model__(size(4)).
```

</details>

### `@dumbo/order-encoded integer guess`

Guess an integer `value(X,V)` in Min..Max for every variable with `range(X,Min,Max)` (none if Min > Max), using the order encoding: `geq(X,V)` holds iff the value of X is at least V. Comparisons become single atoms (`geq(X,V)`, `not geq(X,V+1)`), which usually grounds and propagates better than comparing values: e.g. `:- geq(X,5), not geq(Y,3).`. Typical uses: start times, positions in an order, unit numbers.

| | predicate | |
|---|---|---|
| input | `range(Variable,Min,Max)` |  |
| output | `geq(Variable,V)` | if the value of Variable is at least V, for V in Min..Max |
| output | `value(Variable,Value)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
start_range(a,1,3).
:- starts_from(a,3).
:- not starts_from(a,2).
__apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
__expect_model__(start(a,2), starts_from(a,1), starts_from(a,2)).
```

<details><summary>More cases</summary>

```prolog
start_range(a,1,3).
:- not start(a,3).
__apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
__expect_model__(start(a,3), starts_from(a,1), starts_from(a,2), starts_from(a,3)).
```

```prolog
start_range(a,4,4).
__apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
__expect_model__(start(a,4), starts_from(a,4)).
```

Empty range:

```prolog
start_range(a,3,1).
__apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
__project__(start, starts_from).
__expect_model__.
```

</details>
