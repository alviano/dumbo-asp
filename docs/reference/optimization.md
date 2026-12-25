<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Optimization

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/subset-minimal (arity N)`](#dumbosubset-minimal-arity-n) | Prefer the answer sets whose `predicate/N` atoms are subset-minimal (N = 0..9), with `#heuristic`: in tests with `__preferred__` (or clingo --heuristic=Domain… |
| [`@dumbo/minimize selected`](#dumbominimize-selected) | Minimize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` costs W, any other costs 1. |
| [`@dumbo/maximize selected`](#dumbomaximize-selected) | Maximize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` is worth W, any other is worth 1. |
| [`@dumbo/minimize the maximum`](#dumbominimize-the-maximum) | Minimize the largest value in `value(Element,V)`, reported in `maximum/1`: e.g. the makespan of a schedule (the latest end time) or the bottleneck load. |
| [`@dumbo/minimum spanning tree`](#dumbominimum-spanning-tree) | Guess a spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight. |
| [`@dumbo/computed minimum spanning tree`](#dumbocomputed-minimum-spanning-tree) | Compute one spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight: no guess and no optimization, so it is… |
| [`@dumbo/soft exactly k per group`](#dumbosoft-exactly-k-per-group) | Prefer every group with a quota (`quota(Group,K)`) to contain exactly K selected elements (`selected/1`): each unit of difference costs 1, where `in_group/2`… |
| [`@dumbo/minimize chosen option cost`](#dumbominimize-chosen-option-cost) | Choose exactly one option (`chosen(Group,Option)`) for every group with options (`option(Group,Option,Cost)`), minimizing the sum of the costs of the chosen… |
| [`@dumbo/knapsack`](#dumboknapsack) | Select items (`selected/1`) among those with a `weight(Item,W)`, so that their total weight is at most `capacity/1` and their total `value(Item,V)` is maximal. |
| [`@dumbo/bin packing`](#dumbobin-packing) | Assign every item with a `size(Item,S)` to one of the bins in `bin/1` (`packed(Item,Bin)`), so that the sizes in each bin sum to at most `capacity/1`, using… |
| [`@dumbo/traveling salesperson`](#dumbotraveling-salesperson) | Guess a Hamiltonian cycle (`cycle/2`) of minimal total cost in the directed graph given by `node/1` and `link(From,To,Cost)` (one integer cost per link). |
| [`@dumbo/lpx maximize`](#dumbolpx-maximize) | Linear programming (clingo-lpx): maximize the sum of K*V over `objective(Variable,K)`, on rational variables. |

### `@dumbo/subset-minimal (arity N)`

Prefer the answer sets whose `predicate/N` atoms are subset-minimal (N = 0..9), with `#heuristic`: in tests with `__preferred__` (or clingo --heuristic=Domain --enum-mode=domRec), as for minimal diagnoses or repairs.

One template per arity, `@dumbo/subset-minimal (arity 0)` to `@dumbo/subset-minimal (arity 9)`; shown for `@dumbo/subset-minimal (arity 2)`.

| | predicate | |
|---|---|---|
| input | `predicate/2` | the predicate whose atoms are minimized |

```prolog
{ab(1,2); ab(2,3)}.
:- not ab(1,2), not ab(2,3).
__apply_template__("@dumbo/subset-minimal (arity 2)", (predicate, ab)).
__preferred__.
__expect_models__(2).
__expect_no_answer_set__(ab(1,2), ab(2,3)).
```

<details><summary>More cases</summary>

```prolog
{ab(1,2); ab(2,3)}.
__apply_template__("@dumbo/subset-minimal (arity 2)", (predicate, ab)).
__preferred__.
__expect_model__().
```

```prolog
{ab(1,2); ab(2,3)}.
__apply_template__("@dumbo/subset-minimal (arity 2)", (predicate, ab)).
__expect_models__(4).
```

</details>

### `@dumbo/minimize selected`

Minimize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` costs W, any other costs 1. The cost is paid at priority `level/1` (default 0): use different levels to rank objectives.

| | predicate | |
|---|---|---|
| input | `selected/1` | the selected elements, usually guessed |
| input (optional) | `weight(Element,Weight)` | elements without weight cost 1 |
| input (optional) | `level/1` | priority of the cost (default 0) |

Size: about 50 elements; beyond that, solving is what takes too long.

```prolog
{hire(a); hire(b)} >= 1.
opening_cost(a,5).
opening_cost(b,3).
__apply_template__("@dumbo/minimize selected", (selected, hire), (weight, opening_cost)).
__expect_model__(hire(b)).
```

<details><summary>More cases</summary>

```prolog
{hire(a); hire(b); hire(c)} >= 2.
opening_cost(a,5).
__apply_template__("@dumbo/minimize selected", (selected, hire), (weight, opening_cost)).
__expect_model__(hire(b), hire(c)).
```

Levels rank objectives:

```prolog
{hire(a); hire(b)} = 1.
opening_cost(a,1).
opening_cost(b,5).
risk(a,9).
risk(b,1).
high(1).
__apply_template__("@dumbo/minimize selected", (selected, hire), (weight, opening_cost)).
__apply_template__("@dumbo/minimize selected", (selected, hire), (weight, risk), (level, high)).
__expect_model__(hire(b)).
__expect_cost__(1, 5).
```

</details>

### `@dumbo/maximize selected`

Maximize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` is worth W, any other is worth 1. The objective has priority `level/1` (default 0): use different levels to rank objectives.

| | predicate | |
|---|---|---|
| input | `selected/1` | the selected elements, usually guessed |
| input (optional) | `weight(Element,Weight)` | elements without weight are worth 1 |
| input (optional) | `level/1` | priority of the objective (default 0) |

Size: about 50 elements; beyond that, solving is what takes too long.

```prolog
{invited(a); invited(b)} <= 1.
friendship(a,2).
friendship(b,7).
__apply_template__("@dumbo/maximize selected", (selected, invited), (weight, friendship)).
__expect_model__(invited(b)).
```

<details><summary>More cases</summary>

Default weight 1:

```prolog
{invited(a); invited(b); invited(c)} <= 2.
friendship(a,3).
__apply_template__("@dumbo/maximize selected", (selected, invited), (weight, friendship)).
__project__(invited).
__expect_models__(2).
__expect_true__(invited(a)).
__expect_cost__(-4).
```

</details>

### `@dumbo/minimize the maximum`

Minimize the largest value in `value(Element,V)`, reported in `maximum/1`: e.g. the makespan of a schedule (the latest end time) or the bottleneck load. The cost is paid at priority `level/1` (default 0). Values must be integers.

| | predicate | |
|---|---|---|
| input | `value(Element,Value)` | usually depending on a guess |
| input (optional) | `level/1` | priority of the cost (default 0) |
| output | `maximum/1` | the largest value |

Size: at least 4000 elements (the largest input tried).

```prolog
{end_time(a,3); end_time(a,5)} = 1.
{end_time(b,4); end_time(b,6)} = 1.
__apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
__expect_model__(makespan(4)).
```

<details><summary>More cases</summary>

A fixed value:

```prolog
{end_time(a,1); end_time(a,7)} = 1.
end_time(b,3).
__apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
__expect_model__(makespan(3)).
__expect_cost__(3).
```

No value:

```prolog
__apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
__expect_model__.
__expect_cost__(0).
```

</details>

### `@dumbo/minimum spanning tree`

Guess a spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight. Links can be given in either or both directions (if both, the smaller weight is used); tree edges are reported as `tree(X,Y)` with X < Y. The cost is paid at priority `level/1` (default 0). If the graph is given and one tree is enough, [`@dumbo/computed minimum spanning tree`](optimization.md#dumbocomputed-minimum-spanning-tree) is much faster.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y,Weight)` | undirected edges |
| input (optional) | `level/1` | priority of the cost (default 0) |
| output | `tree(X,Y)` | edges X-Y (X < Y) of a minimum spanning tree |

Suggested options of clingo: `--opt-strategy=usc,oll,stratify`.

Size: about 25 elements; beyond that, solving is what takes too long.

Too slow? If any one minimum spanning tree will do, and the graph is not guessed, [`@dumbo/computed minimum spanning tree`](optimization.md#dumbocomputed-minimum-spanning-tree) takes much larger graphs.

```prolog
site(a).
site(b).
site(c).
trench(a,b,1).
trench(b,c,2).
trench(a,c,5).
__apply_template__("@dumbo/minimum spanning tree", (node, site), (link, trench), (tree, laid)).
__expect_model__(laid(a,b), laid(b,c)).
```

<details><summary>More cases</summary>

Ties and links in both directions:

```prolog
site(a).
site(b).
site(c).
trench(a,b,1).
trench(b,a,9).
trench(b,c,2).
trench(c,b,2).
trench(a,c,2).
__apply_template__("@dumbo/minimum spanning tree", (node, site), (link, trench), (tree, laid)).
__project__(laid).
__expect_models__(2).
__expect_true__(laid(a,b)).
__expect_cost__(3).
```

</details>

### `@dumbo/computed minimum spanning tree`

Compute one spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight: no guess and no optimization, so it is much faster than [`@dumbo/minimum spanning tree`](optimization.md#dumbominimum-spanning-tree) when the graph is given. Links can be given in either or both directions (if both, the smaller weight is used); tree edges are reported as `tree(X,Y)` with X < Y. Among links of the same weight, those smaller in natural order are taken first: the total weight is the minimum, but other minimum trees are not reported (use [`@dumbo/minimum spanning tree`](optimization.md#dumbominimum-spanning-tree) to have them all). There is no answer set if the graph is not connected.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y,Weight)` | undirected edges |
| output | `tree(X,Y)` | edges X-Y (X < Y) of the minimum spanning tree |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
site(a).
site(b).
site(c).
trench(a,b,1).
trench(b,c,2).
trench(a,c,5).
__apply_template__("@dumbo/computed minimum spanning tree", (node, site), (link, trench), (tree, laid)).
__expect_model__(laid(a,b), laid(b,c)).
```

<details><summary>More cases</summary>

Ties and links in both directions:

```prolog
site(a).
site(b).
site(c).
trench(a,b,1).
trench(b,a,9).
trench(b,c,2).
trench(c,b,2).
trench(a,c,2).
__apply_template__("@dumbo/computed minimum spanning tree", (node, site), (link, trench), (tree, laid)).
__project__(laid).
__expect_model__(laid(a,b), laid(a,c)).
```

A graph that is not connected:

```prolog
node(1..4).
link(1,2,1).
link(3,4,1).
__apply_template__("@dumbo/computed minimum spanning tree").
__expect__(unsat).
```

A single node, and a loop:

```prolog
node(1).
link(1,1,3).
__apply_template__("@dumbo/computed minimum spanning tree").
__project__(tree).
__expect_model__.
```

</details>

### `@dumbo/soft exactly k per group`

Prefer every group with a quota (`quota(Group,K)`) to contain exactly K selected elements (`selected/1`): each unit of difference costs 1, where `in_group/2` gives the elements of each group. The soft version of [`@dumbo/exactly k per group`](sets-and-counting.md#dumboexactly-k-per-group), for preferences such as rostering wishes. The cost is paid at priority `level/1` (default 0).

| | predicate | |
|---|---|---|
| input | `quota(Group,K)` |  |
| input | `in_group(Element,Group)` | Element belongs to Group |
| input | `selected/1` | the selected elements, usually guessed |
| input (optional) | `level/1` | priority of the cost (default 0) |

Size: at least 4000 elements (the largest input tried).

```prolog
wished_shifts(ann,2).
shift_of((ann,1..3),ann).
{assigned((ann,1..3))} >= 3.
__apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
__expect_model__(assigned((ann,1)), assigned((ann,2)), assigned((ann,3))).
```

<details><summary>More cases</summary>

```prolog
wished_shifts(ann,2).
shift_of((ann,1..3),ann).
{assigned((ann,1..3))} <= 2.
:- assigned((ann,2)).
:- assigned((ann,3)).
__apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
__expect_model__(assigned((ann,1))).
```

Quotas met when possible:

```prolog
wished_shifts(ann,2).
wished_shifts(bob,0).
shift_of((ann,1..3),ann).
shift_of((bob,1..2),bob).
{assigned((ann,1..3)); assigned((bob,1..2))}.
__apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
__expect_models__(3).
__expect_false__(assigned((bob,1)), assigned((bob,2))).
__expect_cost__(0).
```

</details>

### `@dumbo/minimize chosen option cost`

Choose exactly one option (`chosen(Group,Option)`) for every group with options (`option(Group,Option,Cost)`), minimizing the sum of the costs of the chosen options. Costs are paid incrementally along the sorted costs of each group (the smallest cost, plus one difference per more expensive cost reached), which usually helps the solver more than one weight per option. The cost is paid at priority `level/1` (default 0). Typical uses: choosing parent sets or configurations with scores, as in structure learning.

| | predicate | |
|---|---|---|
| input | `option(Group,Option,Cost)` | integer costs |
| input (optional) | `level/1` | priority of the cost (default 0) |
| output | `chosen(Group,Option)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
plan_for(a,p1,5).
plan_for(a,p2,3).
plan_for(a,p3,9).
plan_for(b,q1,2).
__apply_template__("@dumbo/minimize chosen option cost", (option, plan_for), (chosen, adopted)).
__expect_model__(adopted(a,p2), adopted(b,q1)).
```

<details><summary>More cases</summary>

```prolog
plan_for(a,p1,5).
plan_for(a,p2,3).
plan_for(a,p3,9).
plan_for(b,q1,4).
plan_for(b,q2,1).
:- adopted(a,p2).
__apply_template__("@dumbo/minimize chosen option cost", (option, plan_for), (chosen, adopted)).
__expect_model__(adopted(a,p1), adopted(b,q2)).
```

Negative costs and ties:

```prolog
plan_for(a,p1,-2).
plan_for(a,p2,-2).
plan_for(a,p3,4).
plan_for(b,q1,-5).
plan_for(b,q2,3).
:- adopted(b,q1).
__apply_template__("@dumbo/minimize chosen option cost", (option, plan_for), (chosen, adopted)).
__expect_models__(2).
__expect_true__(adopted(b,q2)).
__expect_false__(adopted(a,p3)).
__expect_cost__(1).
```

</details>

### `@dumbo/knapsack`

Select items (`selected/1`) among those with a `weight(Item,W)`, so that their total weight is at most `capacity/1` and their total `value(Item,V)` is maximal. Every item needs a value; weights and values are integers. The objective has priority `level/1` (default 0).

| | predicate | |
|---|---|---|
| input | `weight(Item,Weight)` |  |
| input | `value(Item,Value)` |  |
| input | `capacity/1` | the largest total weight |
| input (optional) | `level/1` | priority of the objective (default 0) |
| output | `selected/1` | the selected items |

Suggested options of clingo: `--configuration=crafty`, `--opt-strategy=bb`.

Size: about 25 elements; beyond that, solving is what takes too long.

```prolog
kg(tent,5).
kg(stove,3).
kg(camera,2).
worth(tent,10).
worth(stove,6).
worth(camera,5).
max_kg(7).
__apply_template__("@dumbo/knapsack", (weight, kg), (value, worth), (capacity, max_kg), (selected, packed)).
__expect_model__(packed(tent), packed(camera)).
```

<details><summary>More cases</summary>

Ties:

```prolog
weight(a,4).
weight(b,4).
weight(c,4).
value(a,1).
value(b,1).
value(c,1).
capacity(8).
__apply_template__("@dumbo/knapsack").
__expect_models__(3).
__expect_cost__(-2).
```

Nothing fits:

```prolog
weight(a,4).
value(a,9).
capacity(3).
__apply_template__("@dumbo/knapsack").
__project__(selected).
__expect_model__.
```

</details>

### `@dumbo/bin packing`

Assign every item with a `size(Item,S)` to one of the bins in `bin/1` (`packed(Item,Bin)`), so that the sizes in each bin sum to at most `capacity/1`, using as few bins (`used/1`) as possible. Bins are numbered by integers and interchangeable: used bins come first, sorted by their smallest item (see [`@dumbo/ordered interchangeable groups`](symmetry-breaking.md#dumboordered-interchangeable-groups)). The cost has priority `level/1` (default 0).

| | predicate | |
|---|---|---|
| input | `size(Item,Size)` | integer sizes |
| input | `bin/1` | the bins, numbered by integers |
| input | `capacity/1` | the capacity of every bin |
| input (optional) | `level/1` | priority of the cost (default 0) |
| output | `packed(Item,Bin)` |  |
| output | `used/1` | the bins with some item |

Suggested options of clingo: `--opt-strategy=bb`.

Size: about 10 elements; beyond that, solving is what takes too long.

```prolog
file(photos,4).
file(music,4).
file(notes,2).
disk(1..3).
disk_size(6).
__apply_template__("@dumbo/bin packing", (size, file), (bin, disk), (capacity, disk_size), (packed, stored), (used, needed)).
__project__(needed).
__expect_model__(needed(1), needed(2)).
```

<details><summary>More cases</summary>

Symmetries are broken:

```prolog
size(a,4).
size(b,4).
size(c,2).
bin(1..3).
capacity(6).
__apply_template__("@dumbo/bin packing").
__expect_models__(2).
__expect_true__(packed(a,1), packed(b,2)).
__expect_cost__(2).
```

An item too large:

```prolog
size(a,7).
bin(1..2).
capacity(6).
__apply_template__("@dumbo/bin packing").
__expect__(unsat).
```

</details>

### `@dumbo/traveling salesperson`

Guess a Hamiltonian cycle (`cycle/2`) of minimal total cost in the directed graph given by `node/1` and `link(From,To,Cost)` (one integer cost per link). For undirected graphs, give links in both directions. The cost has priority `level/1` (default 0). See [`@dumbo/hamiltonian cycle`](graphs.md#dumbohamiltonian-cycle).

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To,Cost)` |  |
| input (optional) | `level/1` | priority of the cost (default 0) |
| output | `cycle(From,To)` | the edges of the tour |

Suggested options of clingo: `--opt-strategy=usc,oll,stratify`.

Size: about 50 elements; beyond that, solving is what takes too long.

```prolog
city(rome).
city(milan).
city(naples).
flight(rome,milan,6).
flight(milan,naples,8).
flight(naples,rome,2).
flight(milan,rome,6).
flight(naples,milan,9).
flight(rome,naples,3).
__apply_template__("@dumbo/traveling salesperson", (node, city), (link, flight), (cycle, tour)).
__expect_model__(tour(rome,milan), tour(milan,naples), tour(naples,rome)).
__expect_cost__(16).
```

<details><summary>More cases</summary>

No tour:

```prolog
node(1..3).
link(1,2,1).
link(2,1,1).
link(2,3,1).
__apply_template__("@dumbo/traveling salesperson").
__expect__(unsat).
```

</details>

### `@dumbo/lpx maximize`

Linear programming (clingo-lpx): maximize the sum of K*V over `objective(Variable,K)`, on rational variables. The objective is optimized by clingo-lpx, not by weak constraints: tests see the optimal values, and no cost. Typical uses: with [`@dumbo/lpx linear inequalities`](logic-and-constraints.md#dumbolpx-linear-inequalities).

| | predicate | |
|---|---|---|
| input | `objective(Variable,Coefficient)` | an integer |

Needs the theory `lpx`.

```prolog
coef(c,x,1).
coef(c,y,1).
cap(c,4).
coef(d,x,1).
cap(d,1).
coef(e,x,-1).
cap(e,0).
coef(f,y,-1).
cap(f,0).
gain(x,1).
gain(y,2).
__apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
__apply_template__("@dumbo/lpx maximize", (objective, gain)).
__expect_value__(x, 0).
__expect_value__(y, 4).
```

<details><summary>More cases</summary>

Unbounded variables, a bounded objective:

```prolog
coef(c,x,1).
coef(c,y,1).
cap(c,2).
gain(x,1).
gain(y,1).
__apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
__apply_template__("@dumbo/lpx maximize", (objective, gain)).
__expect__(sat).
```

</details>
