<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Sets and counting

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/subsets`](#dumbosubsets) | Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in subset relationship. |
| [`@dumbo/supersets`](#dumbosupersets) | Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in superset relationship. |
| [`@dumbo/strict subsets`](#dumbostrict-subsets) | Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict subset relationship. |
| [`@dumbo/strict supersets`](#dumbostrict-supersets) | Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict superset relationship. |
| [`@dumbo/equal sets`](#dumboequal-sets) | Add to `equals/2` the pairs of sets (encoded by `set/1` and `in_set/2`) with the same elements. |
| [`@dumbo/discard duplicate sets`](#dumbodiscard-duplicate-sets) | Add to `unique/1` one set (encoded by `set/1` and `in_set/2`) for each group of sets with the same elements, namely the one with the largest ID (according to… |
| [`@dumbo/exactly one per group`](#dumboexactly-one-per-group) | Require that every group in `group/1` contains exactly one selected element (`selected/1`), where `in_group/2` gives the elements of each group. |
| [`@dumbo/at most one per group`](#dumboat-most-one-per-group) | Require that every group (given by `in_group/2`) contains at most one selected element (`selected/1`). |
| [`@dumbo/set union`](#dumboset-union) | Compute the union (`in_union/3`) of every pair of sets encoded by `set/1` and `in_set/2`. |
| [`@dumbo/set intersection`](#dumboset-intersection) | Compute the intersection (`in_intersection/3`) of every pair of sets encoded by `set/1` and `in_set/2`. |
| [`@dumbo/set difference`](#dumboset-difference) | Compute the difference (`in_difference/3`) of every pair of sets encoded by `set/1` and `in_set/2`. |
| [`@dumbo/set cardinality`](#dumboset-cardinality) | Compute the number of elements (`cardinality/2`) of every set encoded by `set/1` and `in_set/2`; empty sets have cardinality 0. |
| [`@dumbo/disjoint sets`](#dumbodisjoint-sets) | Add to `disjoint/2` the pairs of distinct sets (encoded by `set/1` and `in_set/2`) without common elements. |
| [`@dumbo/exact cover`](#dumboexact-cover) | Require the sets in `selected/1` to form an exact cover of `element/1`: every element belongs to exactly one selected set (`in_set/2`). `selected/1` is… |
| [`@dumbo/set cover`](#dumboset-cover) | Require the sets in `selected/1` to cover `element/1`: every element belongs to at least one selected set (`in_set/2`). `selected/1` is usually guessed… |
| [`@dumbo/exactly k per group`](#dumboexactly-k-per-group) | Require that every group with a quota (`quota(Group,K)`) contains exactly K selected elements (`selected/1`), where `in_group/2` gives the elements of each… |
| [`@dumbo/at least k per group`](#dumboat-least-k-per-group) | Require that every group with a quota (`quota(Group,K)`) contains at least K selected elements (`selected/1`), where `in_group/2` gives the elements of each… |
| [`@dumbo/at most k per group`](#dumboat-most-k-per-group) | Require that every group with a quota (`quota(Group,K)`) contains at most K selected elements (`selected/1`), where `in_group/2` gives the elements of each… |
| [`@dumbo/count per group`](#dumbocount-per-group) | Count (`count/2`) the elements of each group, where `in_group/2` gives the elements of each group. |
| [`@dumbo/sum per group`](#dumbosum-per-group) | Sum (`sum/2`) the weights (`weight/2`) of the elements of each group, where `in_group/2` gives the elements of each group. |
| [`@dumbo/min and max per group`](#dumbomin-and-max-per-group) | Compute the minimum (`min/2`) and maximum (`max/2`) value (`value/2`) of the elements of each group, where `in_group/2` gives the elements of each group. |
| [`@dumbo/argmax per group`](#dumboargmax-per-group) | Add to `argmax/2` the elements with the largest value (`value/2`) in each group, where `in_group/2` gives the elements of each group. |
| [`@dumbo/capacity per group`](#dumbocapacity-per-group) | Require that the weights (`weight/2`) of the elements of each group with a capacity (`capacity(Group,C)`) sum to at most C, where `in_group/2` gives the… |
| [`@dumbo/guess subset`](#dumboguess-subset) | Guess a subset (`selected/1`) of the elements in `element/1`, optionally with at least `min_size/1` and at most `max_size/1` elements. |
| [`@dumbo/subset sum`](#dumbosubset-sum) | Guess a subset (`selected/1`) of the elements with a value (`value(Element,V)`) whose values sum to `target/1`. |
| [`@dumbo/all different per group`](#dumboall-different-per-group) | Require the elements of each group (`in_group/2`) to have pairwise different values (`assign(Element,Value)`). |
| [`@dumbo/sum per group equals target`](#dumbosum-per-group-equals-target) | Require the values (`assign(Element,Value)`) of the elements of each group with a target (`target(Group,Sum)`) to sum to Sum, where `in_group/2` gives the… |
| [`@dumbo/all equal per group`](#dumboall-equal-per-group) | Require the elements of each group (`in_group/2`) to have the same value (`assign(Element,Value)`). |
| [`@dumbo/hitting set`](#dumbohitting-set) | Require the elements in `selected/1` to hit every set of `in_set(Element,Set)`: each set has at least one selected element. `selected/1` is usually guessed… |
| [`@dumbo/set packing`](#dumboset-packing) | Require the sets in `selected/1` to be pairwise disjoint: no element (`in_set(Element,Set)`) belongs to two selected sets. `selected/1` is usually guessed… |
| [`@dumbo/guess partition`](#dumboguess-partition) | Guess a partition of the elements in `element/1` into at most `max_groups/1` groups, numbered from 1: `in_group(Element,Group)`. |

### `@dumbo/subsets`

Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in subset relationship.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` | Element belongs to Set |
| output | `subset(S,S')` | S-S' if S != S' (as IDs) and every element of S is in S'; sets with equal elements are subsets of each other |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
team(t1).
team(t2).
team(t3).
member(1,t1).
member(1,t2).
member(2,t2).
member(3,t3).
__apply_template__("@dumbo/subsets", (set, team), (in_set, member), (subset, included_in)).
__expect_model__(included_in(t1,t2)).
```

<details><summary>More cases</summary>

Subsets:

```prolog
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/subsets").
__expect_model__(subset(s1,s2), subset(s1,s3), subset(s2,s3), subset(s3,s2)).
```

Empty sets:

```prolog
set(s0).
set(s1).
set(s2).
in_set(1,s2).
__apply_template__("@dumbo/subsets").
__expect_model__(subset(s0,s1), subset(s1,s0), subset(s0,s2), subset(s1,s2)).
```

</details>

### `@dumbo/supersets`

Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in superset relationship.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` | Element belongs to Set |
| output | `superset(S,S')` | S-S' if S != S' (as IDs) and every element of S' is in S; sets with equal elements are supersets of each other |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
team(t1).
team(t2).
team(t3).
member(1,t1).
member(1,t2).
member(2,t2).
member(3,t3).
__apply_template__("@dumbo/supersets", (set, team), (in_set, member), (superset, includes)).
__expect_model__(includes(t2,t1)).
```

<details><summary>More cases</summary>

Supersets:

```prolog
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/supersets").
__expect_model__(superset(s2,s1), superset(s2,s3), superset(s3,s1), superset(s3,s2)).
```

</details>

### `@dumbo/strict subsets`

Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict subset relationship.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` | Element belongs to Set |
| output | `subset(S,S')` | S-S' if every element of S is in S', and S' has some element not in S |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
team(t1).
team(t2).
team(t3).
team(t4).
member(1,t1).
member(1,t2).
member(2,t2).
member(3,t3).
member(1,t4).
__apply_template__("@dumbo/strict subsets", (set, team), (in_set, member), (subset, strictly_included_in)).
__expect_model__(strictly_included_in(t1,t2), strictly_included_in(t4,t2)).
```

<details><summary>More cases</summary>

Strict subsets:

```prolog
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/strict subsets").
__expect_model__(subset(s1,s2), subset(s1,s3)).
```

Disjoint sets:

```prolog
in_set(2,s4).
in_set(1,s5).
in_set(3,s5).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/strict subsets").
__expect_model__.
__project__(subset).
```

</details>

### `@dumbo/strict supersets`

Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict superset relationship.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` | Element belongs to Set |
| output | `superset(S,S')` | S-S' if every element of S' is in S, and S has some element not in S' |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
team(t1).
team(t2).
team(t3).
team(t4).
member(1,t1).
member(1,t2).
member(2,t2).
member(3,t3).
member(1,t4).
__apply_template__("@dumbo/strict supersets", (set, team), (in_set, member), (superset, strictly_includes)).
__expect_model__(strictly_includes(t2,t1), strictly_includes(t2,t4)).
```

<details><summary>More cases</summary>

Strict supersets:

```prolog
in_set(1,s1).
in_set(1,s2).
in_set(2,s2).
in_set(1,s3).
in_set(2,s3).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/strict supersets").
__expect_model__(superset(s2,s1), superset(s3,s1)).
```

Disjoint sets:

```prolog
in_set(2,s4).
in_set(1,s5).
in_set(3,s5).
__apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
__apply_template__("@dumbo/strict supersets").
__expect_model__.
__project__(superset).
```

</details>

### `@dumbo/equal sets`

Add to `equals/2` the pairs of sets (encoded by `set/1` and `in_set/2`) with the same elements.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` | Element belongs to Set |
| output | `equals(S,S')` | S-S' if S < S' (as IDs) and they have the same elements |

Size: at least 4000 elements (the largest input tried).

```prolog
team(t1).
team(t2).
team(t3).
member(1,t1).
member(1,t2).
member(2,t3).
__apply_template__("@dumbo/equal sets", (set, team), (in_set, member), (equals, same_members)).
__expect_model__(same_members(t1,t2)).
```

<details><summary>More cases</summary>

Empty sets:

```prolog
team(t1).
team(t2).
team(t3).
member(1,t3).
__apply_template__("@dumbo/equal sets", (set, team), (in_set, member), (equals, same_members)).
__expect_model__(same_members(t1,t2)).
```

</details>

### `@dumbo/discard duplicate sets`

Add to `unique/1` one set (encoded by `set/1` and `in_set/2`) for each group of sets with the same elements, namely the one with the largest ID (according to the natural order of IDs).

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` | Element belongs to Set |
| output | `unique/1` | the largest set ID of each group of sets with the same elements |

Size: at least 4000 elements (the largest input tried).

```prolog
team(t1).
team(t2).
team(t3).
member(1,t1).
member(1,t2).
member(2,t3).
__apply_template__("@dumbo/discard duplicate sets", (set, team), (in_set, member), (unique, distinct_team)).
__expect_model__(distinct_team(t2), distinct_team(t3)).
```

<details><summary>More cases</summary>

One set per content:

```prolog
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
__expect_model__(unique(s2), unique(s3)).
```

</details>

### `@dumbo/exactly one per group`

Require that every group in `group/1` contains exactly one selected element (`selected/1`), where `in_group/2` gives the elements of each group. Elements and groups can be tuples, e.g. `in_group((R,C),R)` for the cells of row R; a group without selected elements makes the program inconsistent. Typical uses: one queen per row, one value per cell, one entry per row/value of a Latin square.

| | predicate | |
|---|---|---|
| input | `group/1` | the groups |
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `selected/1` | the selected elements, usually guessed |

Size: at least 4000 elements (the largest input tried).

```prolog
row(1).
cell_in_row((1,1),1).
cell_in_row((1,2),1).
queen((1,2)).
__apply_template__("@dumbo/exactly one per group", (group, row), (in_group, cell_in_row), (selected, queen)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
row(1).
cell_in_row((1,1),1).
cell_in_row((1,2),1).
queen((1,1)).
queen((1,2)).
__apply_template__("@dumbo/exactly one per group", (group, row), (in_group, cell_in_row), (selected, queen)).
__expect__(unsat).
```

```prolog
row(1).
cell_in_row((1,1),1).
cell_in_row((1,2),1).
__apply_template__("@dumbo/exactly one per group", (group, row), (in_group, cell_in_row), (selected, queen)).
__expect__(unsat).
```

4 queens, with at most one per group:

```prolog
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
__project__(queen).
__expect_models__(2).
__expect_possible__(queen((1,2)), queen((2,4)), queen((3,1)), queen((4,3))).
__expect_possible__(queen((1,3)), queen((2,1)), queen((3,4)), queen((4,2))).
```

</details>

### `@dumbo/at most one per group`

Require that every group (given by `in_group/2`) contains at most one selected element (`selected/1`). Elements and groups can be tuples, e.g. `in_group((R,C),R-C)` for the cells of a diagonal. Typical uses: at most one queen per diagonal, no two equal values in a line.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `selected/1` | the selected elements, usually guessed |

Size: at least 4000 elements (the largest input tried).

```prolog
cell_in_diagonal((1,1),0).
cell_in_diagonal((2,2),0).
queen((1,1)).
__apply_template__("@dumbo/at most one per group", (in_group, cell_in_diagonal), (selected, queen)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
cell_in_diagonal((1,1),0).
cell_in_diagonal((2,2),0).
queen((1,1)).
queen((2,2)).
__apply_template__("@dumbo/at most one per group", (in_group, cell_in_diagonal), (selected, queen)).
__expect__(unsat).
```

</details>

### `@dumbo/set union`

Compute the union (`in_union/3`) of every pair of sets encoded by `set/1` and `in_set/2`.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` |  |
| output | `in_union(Set1,Set2,Element)` | for each element of Set1 or Set2 |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
team(t1).
team(t2).
member(a,t1).
member(b,t2).
__apply_template__("@dumbo/set union", (set, team), (in_set, member), (in_union, member_of_either)).
__expect_model__(member_of_either(t1,t1,a), member_of_either(t2,t2,b), member_of_either(t1,t2,a),
            member_of_either(t1,t2,b), member_of_either(t2,t1,a), member_of_either(t2,t1,b)).
```

<details><summary>More cases</summary>

An empty set:

```prolog
team(t1).
team(t2).
member(a,t1).
__apply_template__("@dumbo/set union", (set, team), (in_set, member), (in_union, member_of_either)).
__expect_model__(member_of_either(t1,t1,a), member_of_either(t1,t2,a), member_of_either(t2,t1,a)).
```

</details>

### `@dumbo/set intersection`

Compute the intersection (`in_intersection/3`) of every pair of sets encoded by `set/1` and `in_set/2`.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` |  |
| output | `in_intersection(Set1,Set2,Element)` | for each element of both Set1 and Set2 |

Size: at least 4000 elements (the largest input tried).

```prolog
team(t1).
team(t2).
member(a,t1).
member(b,t1).
member(b,t2).
__apply_template__("@dumbo/set intersection", (set, team), (in_set, member), (in_intersection, member_of_both)).
__expect_model__(member_of_both(t1,t1,a), member_of_both(t1,t1,b), member_of_both(t2,t2,b),
            member_of_both(t1,t2,b), member_of_both(t2,t1,b)).
```

<details><summary>More cases</summary>

Disjoint sets:

```prolog
team(t1).
team(t2).
member(a,t1).
member(b,t2).
__apply_template__("@dumbo/set intersection", (set, team), (in_set, member), (in_intersection, member_of_both)).
__expect_model__(member_of_both(t1,t1,a), member_of_both(t2,t2,b)).
```

</details>

### `@dumbo/set difference`

Compute the difference (`in_difference/3`) of every pair of sets encoded by `set/1` and `in_set/2`.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` |  |
| output | `in_difference(Set1,Set2,Element)` | for each element of Set1 not in Set2 |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
team(t1).
team(t2).
member(a,t1).
member(b,t1).
member(b,t2).
__apply_template__("@dumbo/set difference", (set, team), (in_set, member), (in_difference, only_in_first)).
__expect_model__(only_in_first(t1,t2,a)).
```

<details><summary>More cases</summary>

Equal sets and an empty set:

```prolog
team(t1).
team(t2).
team(t3).
member(a,t1).
member(a,t2).
__apply_template__("@dumbo/set difference", (set, team), (in_set, member), (in_difference, only_in_first)).
__expect_model__(only_in_first(t1,t3,a), only_in_first(t2,t3,a)).
```

</details>

### `@dumbo/set cardinality`

Compute the number of elements (`cardinality/2`) of every set encoded by `set/1` and `in_set/2`; empty sets have cardinality 0.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` |  |
| output | `cardinality(Set,Count)` | Count is the number of elements |

Size: at least 4000 elements (the largest input tried).

```prolog
team(t1).
team(t2).
member(a,t1).
member(b,t1).
__apply_template__("@dumbo/set cardinality", (set, team), (in_set, member), (cardinality, team_size)).
__expect_model__(team_size(t1,2), team_size(t2,0)).
```

<details><summary>More cases</summary>

Shared elements:

```prolog
team(t1).
team(t2).
team(t3).
member(a,t1).
member(a,t2).
__apply_template__("@dumbo/set cardinality", (set, team), (in_set, member), (cardinality, team_size)).
__expect_model__(team_size(t1,1), team_size(t2,1), team_size(t3,0)).
```

</details>

### `@dumbo/disjoint sets`

Add to `disjoint/2` the pairs of distinct sets (encoded by `set/1` and `in_set/2`) without common elements. To require pairwise disjoint sets: `:- set(S1), set(S2), S1 < S2, not disjoint(S1,S2).`.

| | predicate | |
|---|---|---|
| input | `set/1` | the set IDs |
| input | `in_set(Element,Set)` |  |
| output | `disjoint(Set1,Set2)` | in both orders, if Set1 and Set2 share no element |

Size: at least 4000 elements (the largest input tried).

```prolog
team(t1).
team(t2).
team(t3).
member(a,t1).
member(a,t2).
member(b,t3).
__apply_template__("@dumbo/disjoint sets", (set, team), (in_set, member), (disjoint, no_shared_member)).
__expect_model__(no_shared_member(t1,t3), no_shared_member(t3,t1), no_shared_member(t2,t3),
            no_shared_member(t3,t2)).
```

<details><summary>More cases</summary>

An empty set:

```prolog
team(t1).
team(t2).
team(t3).
member(a,t1).
member(a,t2).
__apply_template__("@dumbo/disjoint sets", (set, team), (in_set, member), (disjoint, no_shared_member)).
__expect_model__(no_shared_member(t1,t3), no_shared_member(t2,t3), no_shared_member(t3,t1),
            no_shared_member(t3,t2)).
```

</details>

### `@dumbo/exact cover`

Require the sets in `selected/1` to form an exact cover of `element/1`: every element belongs to exactly one selected set (`in_set/2`). `selected/1` is usually guessed, e.g. `{selected(S) : set(S)}.`.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements to cover |
| input | `in_set(Element,Set)` |  |
| input | `selected/1` | the selected sets |

Size: at least 4000 elements (the largest input tried).

```prolog
cell(1..3).
covers(1,a).
covers(2,a).
covers(2,b).
covers(3,c).
placed(a).
placed(c).
__apply_template__("@dumbo/exact cover", (element, cell), (in_set, covers), (selected, placed)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
cell(1..3).
covers(1,a).
covers(2,a).
covers(2,b).
covers(3,c).
placed(a).
placed(b).
placed(c).
__apply_template__("@dumbo/exact cover", (element, cell), (in_set, covers), (selected, placed)).
__expect__(unsat).
```

</details>

### `@dumbo/set cover`

Require the sets in `selected/1` to cover `element/1`: every element belongs to at least one selected set (`in_set/2`). `selected/1` is usually guessed, possibly with `#minimize`.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements to cover |
| input | `in_set(Element,Set)` |  |
| input | `selected/1` | the selected sets |

Size: at least 4000 elements (the largest input tried).

```prolog
skill(java).
skill(sql).
has_skill(java,ann).
has_skill(sql,bob).
hired(ann).
hired(bob).
__apply_template__("@dumbo/set cover", (element, skill), (in_set, has_skill), (selected, hired)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
skill(java).
skill(sql).
has_skill(java,ann).
has_skill(sql,bob).
hired(ann).
__apply_template__("@dumbo/set cover", (element, skill), (in_set, has_skill), (selected, hired)).
__expect__(unsat).
```

</details>

### `@dumbo/exactly k per group`

Require that every group with a quota (`quota(Group,K)`) contains exactly K selected elements (`selected/1`), where `in_group/2` gives the elements of each group. Groups without a quota are not constrained; for the same K everywhere write e.g. `quota(R,2) :- row(R).`. Typical uses: Star Battle (two stars per row, column and region), clue counts.

| | predicate | |
|---|---|---|
| input | `quota(Group,K)` |  |
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `selected/1` | the selected elements, usually guessed |

Size: at least 4000 elements (the largest input tried).

```prolog
stars(1,2).
cell_in_row((1,1..3),1).
star((1,1)).
star((1,3)).
__apply_template__("@dumbo/exactly k per group", (quota, stars), (in_group, cell_in_row), (selected, star)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
stars(1,2).
cell_in_row((1,1..3),1).
star((1,1)).
__apply_template__("@dumbo/exactly k per group", (quota, stars), (in_group, cell_in_row), (selected, star)).
__expect__(unsat).
```

</details>

### `@dumbo/at least k per group`

Require that every group with a quota (`quota(Group,K)`) contains at least K selected elements (`selected/1`), where `in_group/2` gives the elements of each group. Groups without a quota are not constrained.

| | predicate | |
|---|---|---|
| input | `quota(Group,K)` |  |
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `selected/1` | the selected elements, usually guessed |

Size: at least 4000 elements (the largest input tried).

```prolog
min_staff(day,2).
works_in(ann,day).
works_in(bob,day).
works_in(cid,day).
on_duty(ann).
on_duty(bob).
on_duty(cid).
__apply_template__("@dumbo/at least k per group", (quota, min_staff), (in_group, works_in), (selected, on_duty)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
min_staff(day,2).
works_in(ann,day).
works_in(bob,day).
on_duty(ann).
__apply_template__("@dumbo/at least k per group", (quota, min_staff), (in_group, works_in), (selected, on_duty)).
__expect__(unsat).
```

</details>

### `@dumbo/at most k per group`

Require that every group with a quota (`quota(Group,K)`) contains at most K selected elements (`selected/1`), where `in_group/2` gives the elements of each group. Groups without a quota are not constrained.

| | predicate | |
|---|---|---|
| input | `quota(Group,K)` |  |
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `selected/1` | the selected elements, usually guessed |

Size: at least 4000 elements (the largest input tried).

```prolog
seats(c1,1).
wants(ann,c1).
wants(bob,c1).
admitted(ann).
__apply_template__("@dumbo/at most k per group", (quota, seats), (in_group, wants), (selected, admitted)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
seats(c1,1).
wants(ann,c1).
wants(bob,c1).
admitted(ann).
admitted(bob).
__apply_template__("@dumbo/at most k per group", (quota, seats), (in_group, wants), (selected, admitted)).
__expect__(unsat).
```

</details>

### `@dumbo/count per group`

Count (`count/2`) the elements of each group, where `in_group/2` gives the elements of each group. Groups without elements are not reported.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| output | `count(Group,Count)` | Count is the number of elements |

Size: at least 4000 elements (the largest input tried).

```prolog
enrolled(ann,math).
enrolled(bob,math).
enrolled(ann,art).
__apply_template__("@dumbo/count per group", (in_group, enrolled), (count, class_size)).
__expect_model__(class_size(math,2), class_size(art,1)).
```

<details><summary>More cases</summary>

An element in several groups:

```prolog
enrolled(ann,math).
enrolled(ann,art).
enrolled(bob,art).
enrolled(cid,art).
__apply_template__("@dumbo/count per group", (in_group, enrolled), (count, class_size)).
__expect_model__(class_size(art,3), class_size(math,1)).
```

</details>

### `@dumbo/sum per group`

Sum (`sum/2`) the weights (`weight/2`) of the elements of each group, where `in_group/2` gives the elements of each group. Elements without a weight count 0; groups without elements are not reported.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `weight(Element,Weight)` | integer weights |
| output | `sum(Group,Sum)` | Sum of the weights of the elements |

Size: at least 4000 elements (the largest input tried).

```prolog
packed_in(a,box1).
packed_in(b,box1).
packed_in(c,box2).
kg(a,3).
kg(b,4).
kg(c,1).
__apply_template__("@dumbo/sum per group", (in_group, packed_in), (weight, kg), (sum, load)).
__expect_model__(load(box1,7), load(box2,1)).
```

<details><summary>More cases</summary>

Equal and negative weights, and no weight:

```prolog
packed_in(a,box1).
packed_in(b,box1).
packed_in(c,box2).
packed_in(d,box3).
kg(a,3).
kg(b,3).
kg(d,-2).
__apply_template__("@dumbo/sum per group", (in_group, packed_in), (weight, kg), (sum, load)).
__expect_model__(load(box1,6), load(box2,0), load(box3,-2)).
```

</details>

### `@dumbo/min and max per group`

Compute the minimum (`min/2`) and maximum (`max/2`) value (`value/2`) of the elements of each group, where `in_group/2` gives the elements of each group. Groups whose elements have no value are not reported.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `value(Element,Value)` |  |
| output | `min(Group,Value)` | the smallest value |
| output | `max(Group,Value)` | the largest value |

Size: at least 4000 elements (the largest input tried).

```prolog
in_class(ann,a).
in_class(bob,a).
in_class(cid,b).
stature(ann,160).
stature(bob,180).
stature(cid,170).
__apply_template__("@dumbo/min and max per group", (in_group, in_class), (value, stature), (min, shortest), (max, tallest)).
__expect_model__(shortest(a,160), tallest(a,180), shortest(b,170), tallest(b,170)).
```

<details><summary>More cases</summary>

One value, and no value:

```prolog
in_class(ann,a).
in_class(bob,a).
in_class(cid,b).
stature(ann,160).
__apply_template__("@dumbo/min and max per group", (in_group, in_class), (value, stature), (min, shortest), (max, tallest)).
__expect_model__(shortest(a,160), tallest(a,160)).
```

</details>

### `@dumbo/argmax per group`

Add to `argmax/2` the elements with the largest value (`value/2`) in each group, where `in_group/2` gives the elements of each group. Ties are all reported; for the smallest value, negate it, e.g. `neg(E,-V) :- cost(E,V).`.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `value(Element,Value)` |  |
| output | `argmax(Group,Element)` | for the elements with the largest value in Group |

Size: at least 4000 elements (the largest input tried).

```prolog
in_class(ann,a).
in_class(bob,a).
in_class(cid,a).
score(ann,7).
score(bob,9).
score(cid,9).
__apply_template__("@dumbo/argmax per group", (in_group, in_class), (value, score), (argmax, best)).
__expect_model__(best(a,bob), best(a,cid)).
```

<details><summary>More cases</summary>

Negative values:

```prolog
in_class(ann,a).
in_class(bob,b).
in_class(cid,b).
score(ann,-3).
score(bob,1).
score(cid,2).
__apply_template__("@dumbo/argmax per group", (in_group, in_class), (value, score), (argmax, best)).
__expect_model__(best(a,ann), best(b,cid)).
```

</details>

### `@dumbo/capacity per group`

Require that the weights (`weight/2`) of the elements of each group with a capacity (`capacity(Group,C)`) sum to at most C, where `in_group/2` gives the elements of each group. Typical uses: bin packing and knapsack, with `in_group/2` guessed.

| | predicate | |
|---|---|---|
| input | `capacity(Group,Capacity)` |  |
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `weight(Element,Weight)` | integer weights |

Size: at least 4000 elements (the largest input tried).

```prolog
max_kg(box,10).
packed_in(a,box).
packed_in(b,box).
kg(a,4).
kg(b,6).
__apply_template__("@dumbo/capacity per group", (capacity, max_kg), (in_group, packed_in), (weight, kg)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
max_kg(box,10).
packed_in(a,box).
packed_in(b,box).
kg(a,4).
kg(b,7).
__apply_template__("@dumbo/capacity per group", (capacity, max_kg), (in_group, packed_in), (weight, kg)).
__expect__(unsat).
```

</details>

### `@dumbo/guess subset`

Guess a subset (`selected/1`) of the elements in `element/1`, optionally with at least `min_size/1` and at most `max_size/1` elements.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| input (optional) | `min_size/1` | lower bound on the number of selected elements |
| input (optional) | `max_size/1` | upper bound on the number of selected elements |
| output | `selected/1` | the guessed subset |

Size: at least 4000 elements (the largest input tried).

```prolog
nominee(a).
nominee(b).
seats(1).
elected(a).
__apply_template__("@dumbo/guess subset", (element, nominee), (max_size, seats), (selected, elected)).
__expect_model__(elected(a)).
```

<details><summary>More cases</summary>

```prolog
nominee(a).
nominee(b).
seats(1).
elected(a).
elected(b).
__apply_template__("@dumbo/guess subset", (element, nominee), (max_size, seats), (selected, elected)).
__expect__(unsat).
```

Lower bound:

```prolog
nominee(a).
nominee(b).
quorum(2).
__apply_template__("@dumbo/guess subset", (element, nominee), (min_size, quorum), (selected, elected)).
__expect_model__(elected(a), elected(b)).
```

No bounds:

```prolog
nominee(a).
nominee(b).
__apply_template__("@dumbo/guess subset", (element, nominee), (selected, elected)).
__project__(elected).
__expect_models__(4).
```

</details>

### `@dumbo/subset sum`

Guess a subset (`selected/1`) of the elements with a value (`value(Element,V)`) whose values sum to `target/1`. Values must be integers.

| | predicate | |
|---|---|---|
| input | `value(Element,Value)` |  |
| input | `target/1` | the required sum |
| output | `selected/1` | the guessed subset |

Size: at least 4000 elements (the largest input tried).

```prolog
coin(c1,5).
coin(c2,2).
coin(c3,1).
price(6).
__apply_template__("@dumbo/subset sum", (value, coin), (target, price), (selected, paid)).
__expect_model__(paid(c1), paid(c3)).
```

<details><summary>More cases</summary>

```prolog
coin(c1,5).
coin(c2,2).
price(4).
__apply_template__("@dumbo/subset sum", (value, coin), (target, price), (selected, paid)).
__expect__(unsat).
```

</details>

### `@dumbo/all different per group`

Require the elements of each group (`in_group/2`) to have pairwise different values (`assign(Element,Value)`). Typical uses: Kakuro runs and KenKen cages, irregular regions of a puzzle grid. Unlike [`@dumbo/at most one per group`](sets-and-counting.md#dumboat-most-one-per-group), it compares values, not selections.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `assign(Element,Value)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
in_cage(c1,k).
in_cage(c2,k).
digit(c1,3).
digit(c2,4).
__apply_template__("@dumbo/all different per group", (in_group, in_cage), (assign, digit)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
in_cage(c1,k).
in_cage(c2,k).
digit(c1,3).
digit(c2,3).
__apply_template__("@dumbo/all different per group", (in_group, in_cage), (assign, digit)).
__expect__(unsat).
```

</details>

### `@dumbo/sum per group equals target`

Require the values (`assign(Element,Value)`) of the elements of each group with a target (`target(Group,Sum)`) to sum to Sum, where `in_group/2` gives the elements of each group. Values must be integers. Typical uses: Kakuro runs and KenKen-like sum cages (with [`@dumbo/all different per group`](sets-and-counting.md#dumboall-different-per-group)).

| | predicate | |
|---|---|---|
| input | `target(Group,Sum)` |  |
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `assign(Element,Value)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
cage_sum(k,7).
in_cage(c1,k).
in_cage(c2,k).
digit(c1,3).
digit(c2,4).
__apply_template__("@dumbo/sum per group equals target", (target, cage_sum), (in_group, in_cage), (assign, digit)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
cage_sum(k,8).
in_cage(c1,k).
in_cage(c2,k).
digit(c1,3).
digit(c2,4).
__apply_template__("@dumbo/sum per group equals target", (target, cage_sum), (in_group, in_cage), (assign, digit)).
__expect__(unsat).
```

</details>

### `@dumbo/all equal per group`

Require the elements of each group (`in_group/2`) to have the same value (`assign(Element,Value)`). Typical uses: all border elements of an area share a colour, all tasks of a batch on the same machine. See [`@dumbo/all different per group`](sets-and-counting.md#dumboall-different-per-group) for the opposite.

| | predicate | |
|---|---|---|
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `assign(Element,Value)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
in_batch(j1,b).
in_batch(j2,b).
machine(j1,m1).
machine(j2,m1).
__apply_template__("@dumbo/all equal per group", (in_group, in_batch), (assign, machine)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
in_batch(j1,b).
in_batch(j2,b).
machine(j1,m1).
machine(j2,m2).
__apply_template__("@dumbo/all equal per group", (in_group, in_batch), (assign, machine)).
__expect__(unsat).
```

</details>

### `@dumbo/hitting set`

Require the elements in `selected/1` to hit every set of `in_set(Element,Set)`: each set has at least one selected element. `selected/1` is usually guessed, possibly minimized (see [`@dumbo/minimize selected`](optimization.md#dumbominimize-selected)). It is the dual of [`@dumbo/set cover`](sets-and-counting.md#dumboset-cover). Typical uses: a minimal set of tests covering all faults, of guards watching all gates.

| | predicate | |
|---|---|---|
| input | `in_set(Element,Set)` |  |
| input | `selected/1` | the selected elements |

Size: at least 4000 elements (the largest input tried).

```prolog
watches(g1,gate_a).
watches(g1,gate_b).
watches(g2,gate_b).
watches(g2,gate_c).
watches(g3,gate_c).
{on_duty(G) : watches(G,_)}.
__apply_template__("@dumbo/hitting set", (in_set, watches), (selected, on_duty)).
__apply_template__("@dumbo/minimize selected", (selected, on_duty)).
__expect_cost__(2).
```

<details><summary>More cases</summary>

```prolog
in_set(a,s1).
in_set(b,s2).
selected(a).
__apply_template__("@dumbo/hitting set").
__expect__(unsat).
```

Every set is hit:

```prolog
in_set(a,s1).
in_set(b,s1).
in_set(b,s2).
{selected(a); selected(b)}.
__apply_template__("@dumbo/hitting set").
__expect_models__(2).
__expect_true__(selected(b)).
```

</details>

### `@dumbo/set packing`

Require the sets in `selected/1` to be pairwise disjoint: no element (`in_set(Element,Set)`) belongs to two selected sets. `selected/1` is usually guessed, possibly maximized (see [`@dumbo/maximize selected`](optimization.md#dumbomaximize-selected)). Typical uses: non-overlapping bookings, independent sets of tasks sharing resources.

| | predicate | |
|---|---|---|
| input | `in_set(Element,Set)` |  |
| input | `selected/1` | the selected sets |

Size: at least 4000 elements (the largest input tried).

```prolog
uses(projector,talk1).
uses(room1,talk1).
uses(room1,talk2).
uses(projector,talk3).
uses(room2,talk3).
{scheduled(T) : uses(_,T)}.
__apply_template__("@dumbo/set packing", (in_set, uses), (selected, scheduled)).
__apply_template__("@dumbo/maximize selected", (selected, scheduled)).
__expect_model__(scheduled(talk2), scheduled(talk3)).
```

<details><summary>More cases</summary>

```prolog
in_set(a,s1).
in_set(a,s2).
selected(s1).
selected(s2).
__apply_template__("@dumbo/set packing").
__expect__(unsat).
```

</details>

### `@dumbo/guess partition`

Guess a partition of the elements in `element/1` into at most `max_groups/1` groups, numbered from 1: `in_group(Element,Group)`. Symmetric solutions are removed: groups are numbered in order of their smallest element (in natural order), so each partition is guessed once.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| input | `max_groups/1` | the maximum number of groups |
| output | `in_group(Element,Group)` | Group in 1..max_groups |

Size: at least 4000 elements (the largest input tried).

```prolog
guest(a).
guest(b).
tables(2).
sits_at(b,1).
__apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
__expect_model__(sits_at(a,1), sits_at(b,1)).
```

<details><summary>More cases</summary>

```prolog
guest(a).
guest(b).
tables(2).
sits_at(b,2).
__apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
__expect_model__(sits_at(a,1), sits_at(b,2)).
```

```prolog
guest(a).
guest(b).
tables(2).
sits_at(a,2).
__apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
__expect__(unsat).
```

Each partition once:

```prolog
guest(a).
guest(b).
guest(c).
tables(2).
__apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
__expect_models__(4).
```

</details>
