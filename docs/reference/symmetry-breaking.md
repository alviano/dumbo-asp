<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Symmetry breaking

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/value precedence`](#dumbovalue-precedence) | Break the symmetry of interchangeable values: the elements (in natural order) take values (`assign(Element,Value)`) from `value/1` so that each value other… |
| [`@dumbo/ordered interchangeable groups`](#dumboordered-interchangeable-groups) | Break the symmetry of interchangeable groups in `group/1`: non-empty groups come first, and they are sorted by their smallest element… |
| [`@dumbo/lexicographically ordered rows`](#dumbolexicographically-ordered-rows) | Break the symmetry of interchangeable rows: every row in `row/1` is lexicographically smaller than or equal to the next one (natural order of rows), comparing… |

### `@dumbo/value precedence`

Break the symmetry of interchangeable values: the elements (in natural order) take values (`assign(Element,Value)`) from `value/1` so that each value other than the smallest is used only after the previous value (in natural order) has been used by an earlier element. Each solution up to renaming of the values is kept once. Typical uses: colors in graph coloring, bins or teams with no identity. Give the elements in `element/1` (all those of `assign/2`) when there are many: grounding is then linear in elements x values instead of quadratic in the elements.

| | predicate | |
|---|---|---|
| input | `value/1` | the interchangeable values |
| input | `assign(Element,Value)` | one value per element |
| input (optional) | `element/1` | all the elements of `assign/2`: makes grounding linear in elements x values (otherwise quadratic in the elements) |

Size: at least 4000 elements (the largest input tried).

```prolog
color(r).
color(g).
painted(1,g).
painted(2,g).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
```

<details><summary>More cases</summary>

```prolog
color(r).
color(g).
painted(1,r).
painted(2,g).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
__expect__(unsat).
```

```prolog
color(r).
color(g).
painted(1,g).
painted(2,g).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
__expect__(sat).
```

```prolog
color(r).
color(g).
color(b).
painted(1,b).
painted(2,g).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
__expect__(sat).
```

```prolog
color(b).
color(g).
color(r).
painted(1,b).
painted(2,r).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
__expect__(unsat).
```

With the elements, gaps in their order:

```prolog
color(r).
color(g).
color(b).
room(2).
room(5).
room(9).
painted(2,b).
painted(5,g).
painted(9,r).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted), (element, room)).
__expect__(sat).
```

With the elements, a value used too early:

```prolog
color(r).
color(g).
color(b).
room(2).
room(5).
room(9).
painted(2,b).
painted(5,r).
painted(9,g).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted), (element, room)).
__expect__(unsat).
```

With the elements, guessed values:

```prolog
color(1..3).
room(a;b;c;d).
{painted(E,C) : color(C)} = 1 :- room(E).
__apply_template__("@dumbo/value precedence", (value, color), (assign, painted), (element, room)).
__project__(painted).
__expect_models__(14).
```

</details>

### `@dumbo/ordered interchangeable groups`

Break the symmetry of interchangeable groups in `group/1`: non-empty groups come first, and they are sorted by their smallest element (`in_group(Element,Group)`), both in natural order. Each grouping up to renumbering is kept once. Typical uses: bins in bin packing, identical machines, tables of a seating plan.

| | predicate | |
|---|---|---|
| input | `group/1` | the group numbers |
| input | `in_group(Element,Group)` |  |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
bin(1..2).
packed_in(a,1).
packed_in(b,2).
__apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
bin(1..2).
packed_in(a,2).
packed_in(b,1).
__apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
__expect__(unsat).
```

```prolog
bin(1..2).
packed_in(a,2).
__apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
__expect__(unsat).
```

Group numbers with gaps:

```prolog
bin(1;3).
packed_in(a,3).
__apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
__expect__(unsat).
```

Named groups:

```prolog
bin(x;y).
{packed_in(E,B) : bin(B)} = 1 :- E = (a;b).
__apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
__expect_models__(2).
__expect_possible__(packed_in(a,x), packed_in(b,x)).
__expect_false__(packed_in(a,y)).
```

</details>

### `@dumbo/lexicographically ordered rows`

Break the symmetry of interchangeable rows: every row in `row/1` is lexicographically smaller than or equal to the next one (natural order of rows), comparing `value(Row,Pos,V)` position by position (natural order of `position/1`). Every row must have one value per position. Typical uses: identical machines or vehicles with guessed schedules, interchangeable rows of a matrix.

| | predicate | |
|---|---|---|
| input | `row/1` | the interchangeable rows |
| input | `position/1` | the positions compared, in natural order |
| input | `value(Row,Pos,Value)` | one per row and position |

Size: at least 4000 elements (the largest input tried).

```prolog
machine(1..2).
slot(1..2).
job_at(1,1,a).
job_at(1,2,c).
job_at(2,1,a).
job_at(2,2,d).
__apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
machine(1..2).
slot(1..2).
job_at(1,1,b).
job_at(1,2,c).
job_at(2,1,a).
job_at(2,2,d).
__apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
__expect__(unsat).
```

```prolog
machine(1..2).
slot(1..2).
job_at(1,1,a).
job_at(1,2,c).
job_at(2,1,a).
job_at(2,2,c).
__apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
__expect__(sat).
```

Equal prefix, then larger:

```prolog
machine(1..2).
slot(1..2).
job_at(1,1,a).
job_at(1,2,d).
job_at(2,1,a).
job_at(2,2,c).
__apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
__expect__(unsat).
```

</details>
