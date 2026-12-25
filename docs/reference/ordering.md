<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Ordering

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/successor in natural order`](#dumbosuccessor-in-natural-order) | Compute the successor relation (`next/2`) of the elements in `element/1` according to natural order, together with `first/1` and `last/1`. |
| [`@dumbo/rank in natural order`](#dumborank-in-natural-order) | Compute the position (`rank/2`, from 1) of each element in `element/1` according to natural order. |
| [`@dumbo/guess permutation`](#dumboguess-permutation) | Guess a bijection (`position/2`) between the elements in `element/1` and the positions 1..N, where N is the number of elements. |
| [`@dumbo/at most k in sliding window`](#dumboat-most-k-in-sliding-window) | Require every window of `window/1` consecutive positions of each sequence to contain at most `max_in_window/1` positions in `on(Sequence,Pos)`. |
| [`@dumbo/value changes along sequence`](#dumbovalue-changes-along-sequence) | Compute the positions where the value of a sequence differs from the previous position (`change(Sequence,Pos)`), and their number (`changes(Sequence,N)`).… |
| [`@dumbo/running total along sequence`](#dumborunning-total-along-sequence) | Compute the running total of each sequence: `total(Sequence,Stage,Sum)` is the sum of the values (`value(Sequence,Stage,V)`) at the stages up to Stage. |
| [`@dumbo/successor in natural order per group`](#dumbosuccessor-in-natural-order-per-group) | Compute, within each group, the successor relation (`next(Group,X,Y)`) of its elements (`in_group(Element,Group)`) according to natural order, together with… |
| [`@dumbo/guess increasing mapping`](#dumboguess-increasing-mapping) | Guess an order-preserving injective mapping (`map(S,T)`) of the elements of `source/1` into `target/1`: if S1 < S2 then their images satisfy T1 < T2 (natural… |
| [`@dumbo/guess permutation per group`](#dumboguess-permutation-per-group) | Guess, for each group, a bijection (`position(Element,P)`) between its elements (`in_group(Element,Group)`) and the positions 1..N, where N is the size of the… |
| [`@dumbo/precedences in positions`](#dumboprecedences-in-positions) | Require every `before(X,Y)` to put X at an earlier position than Y, given the positions `position(Element,P)`. |
| [`@dumbo/guess permutation respecting precedences`](#dumboguess-permutation-respecting-precedences) | Guess an order of the elements in `element/1` as positions 1..N (`position/2`) such that X comes before Y for every `before(X,Y)` (a linear extension)… |

### `@dumbo/successor in natural order`

Compute the successor relation (`next/2`) of the elements in `element/1` according to natural order, together with `first/1` and `last/1`. Elements can be any term; useful to iterate over non-contiguous numbers or symbols.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| output | `next(X,Y)` | if Y is the smallest element greater than X |
| output | `first/1` | the smallest element |
| output | `last/1` | the largest element |

Size: at least 4000 elements (the largest input tried).

```prolog
day(3).
day(7).
day(a).
day(1).
__apply_template__("@dumbo/successor in natural order", (element, day), (next, after), (first, monday), (last, sunday)).
__expect_model__(after(1,3), after(3,7), after(7,a), monday(1), sunday(a)).
```

<details><summary>More cases</summary>

One element:

```prolog
day(5).
__apply_template__("@dumbo/successor in natural order", (element, day), (next, after), (first, monday), (last, sunday)).
__project__(after).
__expect_model__(monday(5), sunday(5)).
```

</details>

### `@dumbo/rank in natural order`

Compute the position (`rank/2`, from 1) of each element in `element/1` according to natural order.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| output | `rank(Element,Position)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
runner(c).
runner(a).
runner(b).
__apply_template__("@dumbo/rank in natural order", (element, runner), (rank, place)).
__expect_model__(place(a,1), place(b,2), place(c,3)).
```

<details><summary>More cases</summary>

Numbers before symbols:

```prolog
runner(b).
runner(-1).
runner(10).
__apply_template__("@dumbo/rank in natural order", (element, runner), (rank, place)).
__expect_model__(place(-1,1), place(10,2), place(b,3)).
```

</details>

### `@dumbo/guess permutation`

Guess a bijection (`position/2`) between the elements in `element/1` and the positions 1..N, where N is the number of elements.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements to order |
| output | `position(Element,Position)` |  |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
task(a).
task(b).
slot(a,2).
__apply_template__("@dumbo/guess permutation", (element, task), (position, slot)).
__expect_model__(slot(a,2), slot(b,1)).
```

<details><summary>More cases</summary>

```prolog
task(a).
task(b).
slot(a,3).
__apply_template__("@dumbo/guess permutation", (element, task), (position, slot)).
__expect__(unsat).
```

</details>

### `@dumbo/at most k in sliding window`

Require every window of `window/1` consecutive positions of each sequence to contain at most `max_in_window/1` positions in `on(Sequence,Pos)`. Positions must be integers; `on/2` is usually guessed. Typical uses: at most 5 work days in any 7, at most 2 night shifts in any 3.

| | predicate | |
|---|---|---|
| input | `on(Sequence,Pos)` |  |
| input | `window/1` | the length of the window |
| input | `max_in_window/1` | the maximum number of on positions in a window |

Size: at least 4000 elements (the largest input tried).

```prolog
week(3).
max_days(2).
works(ann,1).
works(ann,2).
works(ann,4).
works(ann,5).
__apply_template__("@dumbo/at most k in sliding window", (on, works), (window, week), (max_in_window, max_days)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
week(3).
max_days(2).
works(ann,1).
works(ann,2).
works(ann,3).
__apply_template__("@dumbo/at most k in sliding window", (on, works), (window, week), (max_in_window, max_days)).
__expect__(unsat).
```

</details>

### `@dumbo/value changes along sequence`

Compute the positions where the value of a sequence differs from the previous position (`change(Sequence,Pos)`), and their number (`changes(Sequence,N)`). `value(Sequence,Pos,V)` gives one value per position; the previous position is the largest smaller one. Typical uses: minimize shift changes, count colour changes.

| | predicate | |
|---|---|---|
| input | `value(Sequence,Pos,Value)` |  |
| output | `change(Sequence,Pos)` | where the value changes |
| output | `changes(Sequence,Count)` | Count is the number of changes |

Size: about 200 elements; beyond that, grounding is what takes too long.

```prolog
shift(ann,1,day).
shift(ann,2,day).
shift(ann,3,night).
shift(ann,5,day).
__apply_template__("@dumbo/value changes along sequence", (value, shift), (change, switch), (changes, switches)).
__expect_model__(switch(ann,3), switch(ann,5), switches(ann,2)).
```

<details><summary>More cases</summary>

Constant sequence:

```prolog
shift(bob,1,day).
shift(bob,4,day).
__apply_template__("@dumbo/value changes along sequence", (value, shift), (change, switch), (changes, switches)).
__project__(switch).
__expect_model__(switches(bob,0)).
```

</details>

### `@dumbo/running total along sequence`

Compute the running total of each sequence: `total(Sequence,Stage,Sum)` is the sum of the values (`value(Sequence,Stage,V)`) at the stages up to Stage. There is a total at every stage of `stage/1` (0 before the first value). Grounding grows with the square of the number of stages.

| | predicate | |
|---|---|---|
| input | `stage/1` | the stages, integers in order |
| input | `value(Sequence,Stage,Value)` | integer values |
| output | `total(Sequence,Stage,Sum)` | Sum of the values at stages up to Stage |

Size: about 100 elements; beyond that, grounding is what takes too long.

```prolog
month(1..3).
rain(north,1,5).
rain(north,3,2).
rain(south,2,4).
__apply_template__("@dumbo/running total along sequence", (stage, month), (value, rain), (total, so_far)).
__project__(so_far).
__expect_model__(so_far(north,1,5), so_far(north,2,5), so_far(north,3,7), so_far(south,1,0), so_far(south,2,4), so_far(south,3,4)).
```

<details><summary>More cases</summary>

Negative values:

```prolog
p(1..2).
v(s,1,3).
v(s,2,-5).
__apply_template__("@dumbo/running total along sequence", (stage, p), (value, v)).
__project__(total).
__expect_model__(total(s,1,3), total(s,2,-2)).
```

</details>

### `@dumbo/successor in natural order per group`

Compute, within each group, the successor relation (`next(Group,X,Y)`) of its elements (`in_group(Element,Group)`) according to natural order, together with `first(Group,X)` and `last(Group,X)`. See [`@dumbo/successor in natural order`](ordering.md#dumbosuccessor-in-natural-order) for a single set of elements.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| output | `next(Group,X,Y)` | if Y is the smallest element of Group greater than X |
| output | `first(Group,Element)` | the smallest element |
| output | `last(Group,Element)` | the largest element |

Size: at least 4000 elements (the largest input tried).

```prolog
scheduled_on(9,mon).
scheduled_on(14,mon).
scheduled_on(10,tue).
__apply_template__("@dumbo/successor in natural order per group", (in_group, scheduled_on), (next, then), (first, starts), (last, ends)).
__expect_model__(then(mon,9,14), starts(mon,9), ends(mon,14), starts(tue,10), ends(tue,10)).
```

<details><summary>More cases</summary>

Numbers and symbols:

```prolog
scheduled_on(b,g).
scheduled_on(1,g).
scheduled_on(a,g).
__apply_template__("@dumbo/successor in natural order per group", (in_group, scheduled_on), (next, then), (first, starts), (last, ends)).
__expect_model__(ends(g,b), starts(g,1), then(g,1,a), then(g,a,b)).
```

</details>

### `@dumbo/guess increasing mapping`

Guess an order-preserving injective mapping (`map(S,T)`) of the elements of `source/1` into `target/1`: if S1 < S2 then their images satisfy T1 < T2 (natural order). In other words, choose a subsequence of the targets of the same length as the sources. Typical uses: permutation pattern matching, sequence alignment.

| | predicate | |
|---|---|---|
| input | `source/1` | the elements to map |
| input | `target/1` | the possible images |
| output | `map(Source,Target)` |  |

Size: about 400 elements; beyond that, grounding is what takes too long.

```prolog
pattern_pos(1..2).
text_pos(1..2).
__apply_template__("@dumbo/guess increasing mapping", (source, pattern_pos), (target, text_pos), (map, matched_at)).
__expect_model__(matched_at(1,1), matched_at(2,2)).
```

<details><summary>More cases</summary>

```prolog
pattern_pos(1..3).
text_pos(1..2).
__apply_template__("@dumbo/guess increasing mapping", (source, pattern_pos), (target, text_pos), (map, matched_at)).
__expect__(unsat).
```

No targets:

```prolog
pattern_pos(1).
__apply_template__("@dumbo/guess increasing mapping", (source, pattern_pos), (target, text_pos), (map, matched_at)).
__expect__(unsat).
```

</details>

### `@dumbo/guess permutation per group`

Guess, for each group, a bijection (`position(Element,P)`) between its elements (`in_group(Element,Group)`) and the positions 1..N, where N is the size of the group. Every element must belong to a single group: an element in two groups makes the program unsatisfiable. Typical uses: orders of nodes within layers, of jobs on each machine. See [`@dumbo/guess permutation`](ordering.md#dumboguess-permutation) for a single set.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` |  |
| output | `position(Element,Position)` | Position within the group of Element |

Size: at least 4000 elements (the largest input tried).

```prolog
in_layer(a,1).
in_layer(b,1).
in_layer(c,2).
slot(a,2).
__apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
__expect_model__(slot(a,2), slot(b,1), slot(c,1)).
```

<details><summary>More cases</summary>

```prolog
in_layer(a,1).
in_layer(b,1).
:- slot(a,P), slot(b,P).
__apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
__expect__(sat).
```

```prolog
in_layer(a,1).
in_layer(b,1).
:- not slot(a,1).
:- not slot(b,1).
__apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
__expect__(unsat).
```

An element in two groups:

```prolog
in_layer(a,1).
in_layer(b,1).
in_layer(a,2).
__apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
__expect__(unsat).
```

</details>

### `@dumbo/precedences in positions`

Require every `before(X,Y)` to put X at an earlier position than Y, given the positions `position(Element,P)`. Typical uses: an order with precedences, with `position/2` guessed by [`@dumbo/guess permutation`](ordering.md#dumboguess-permutation). See [`@dumbo/task precedences`](scheduling.md#dumbotask-precedences) for start times and durations.

| | predicate | |
|---|---|---|
| input | `before(X,Y)` | X comes before Y |
| input | `position(Element,Position)` |  |

Size: about 100 elements; beyond that, solving is what takes too long.

```prolog
first(a,b).
at(a,1).
at(b,2).
__apply_template__("@dumbo/precedences in positions", (before, first), (position, at)).
__expect__(sat).
```

<details><summary>More cases</summary>

The order is the wrong way:

```prolog
first(b,a).
at(a,1).
at(b,2).
__apply_template__("@dumbo/precedences in positions", (before, first), (position, at)).
__expect__(unsat).
```

</details>

### `@dumbo/guess permutation respecting precedences`

Guess an order of the elements in `element/1` as positions 1..N (`position/2`) such that X comes before Y for every `before(X,Y)` (a linear extension); unsatisfiable when the precedences form a cycle. Typical uses: sequencing jobs with precedences, topological orders.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements to order |
| input | `before(X,Y)` | X comes before Y |
| output | `position(Element,Position)` |  |

Size: about 50 elements; beyond that, solving is what takes too long.

```prolog
job(a).
job(b).
job(c).
needs(a,b).
__apply_template__("@dumbo/guess permutation respecting precedences", (element, job), (before, needs), (position, slot)).
__project__(slot).
__expect_models__(3).
__expect_answer_set__(slot(a,1), slot(b,2), slot(c,3)).
__expect_answer_set__(slot(a,1), slot(c,2), slot(b,3)).
__expect_answer_set__(slot(c,1), slot(a,2), slot(b,3)).
```

<details><summary>More cases</summary>

A cycle of precedences:

```prolog
job(a).
job(b).
needs(a,b).
needs(b,a).
__apply_template__("@dumbo/guess permutation respecting precedences", (element, job), (before, needs), (position, slot)).
__expect__(unsat).
```

</details>
