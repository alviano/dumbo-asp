<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Closures

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/key on first argument (arity N)`](#dumbokey-on-first-argument-arity-n) | Require the first argument of `predicate/N` to be a key (N = 2..9): no two instances share it, as in a database primary key. |
| [`@dumbo/reflexive closure`](#dumboreflexive-closure) | Compute the reflexive closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`. |
| [`@dumbo/symmetric closure`](#dumbosymmetric-closure) | Compute the symmetric closure (in `closure/2`) of the relation encoded by predicate `relation/2`. |
| [`@dumbo/transitive closure`](#dumbotransitive-closure) | Compute the transitive closure (in `closure/2`) of the relation encoded by predicate `relation/2`. |
| [`@dumbo/antisymmetric part`](#dumboantisymmetric-part) | Remove X-Y if Y-X is also in the relation encoded by predicate `relation/2` (loops X-X are kept). |
| [`@dumbo/equivalence closure`](#dumboequivalence-closure) | Compute the equivalence closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`. |
| [`@dumbo/inverse relation`](#dumboinverse-relation) | Compute the inverse relation (in `inverse/2`) of the relation encoded by predicate `relation/2`. |
| [`@dumbo/relation composition`](#dumborelation-composition) | Compute the relation composition (in `composed/2`) of the relation encoded by predicate `relation/2`. |
| [`@dumbo/relation is a function`](#dumborelation-is-a-function) | Require `relation/2` to be a total function from `domain/1`: every element of the domain is mapped to exactly one value. |
| [`@dumbo/relation is injective`](#dumborelation-is-injective) | Require `relation/2` to be injective: no two different elements are related to the same value. |
| [`@dumbo/relation is surjective`](#dumborelation-is-surjective) | Require `relation/2` to be surjective onto `codomain/1`: every element of the codomain is the value of some element. |
| [`@dumbo/relation is a partial order`](#dumborelation-is-a-partial-order) | Require `relation/2` to be a partial order on `element/1`: reflexive, antisymmetric and transitive. |
| [`@dumbo/relation is a total order`](#dumborelation-is-a-total-order) | Require `relation/2` to be a total order on `element/1`: a partial order in which every two elements are comparable. |
| [`@dumbo/transitive reduction`](#dumbotransitive-reduction) | Compute the transitive reduction (in `reduction/2`) of the acyclic relation `relation/2`: the links X-Y not implied by longer chains (the Hasse diagram of an… |
| [`@dumbo/guess total function`](#dumboguess-total-function) | Guess a total function (`function/2`) from `domain/1` to `codomain/1`: every element of the domain is mapped to exactly one value. |
| [`@dumbo/guess one-to-one assignment`](#dumboguess-one-to-one-assignment) | Guess an assignment (`assign(Left,Right)`) of every element of `left/1` to a distinct element of `right/1`, using only the pairs in `allowed/2`. |

### `@dumbo/key on first argument (arity N)`

Require the first argument of `predicate/N` to be a key (N = 2..9): no two instances share it, as in a database primary key.

One template per arity, `@dumbo/key on first argument (arity 2)` to `@dumbo/key on first argument (arity 9)`; shown for `@dumbo/key on first argument (arity 2)`.

| | predicate | |
|---|---|---|
| input | `predicate/2` | the predicate whose first argument is a key |

```prolog
employee(1,a). employee(2,a).
__apply_template__("@dumbo/key on first argument (arity 2)", (predicate, employee)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
employee(1,a). employee(1,b).
__apply_template__("@dumbo/key on first argument (arity 2)", (predicate, employee)).
__expect__(unsat).
```

```prolog
employee(1,a). employee(1,a).
__apply_template__("@dumbo/key on first argument (arity 2)", (predicate, employee)).
__expect__(sat).
```

</details>

### `@dumbo/reflexive closure`

Compute the reflexive closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| input | `relation(X,Y)` | the relation |
| output | `closure(X,Y)` | relation plus X-X for every element X |

Variant `@dumbo/reflexive closure guaranteed`: the same output, and `__debug__` atoms if the program derives the output outside the template too.

Size: at least 4000 elements (the largest input tried).

```prolog
doc(a).
doc(b).
cites(a,b).
__apply_template__("@dumbo/reflexive closure", (element, doc), (relation, cites), (closure, cites_or_self)).
__expect_model__(cites_or_self(a,a), cites_or_self(b,b), cites_or_self(a,b)).
```

<details><summary>More cases</summary>

Closure into the relation itself:

```prolog
element(a).
element(b).
link(a,b).
__apply_template__("@dumbo/reflexive closure", (relation, link), (closure, link)).
__expect_model__(element(a), element(b), link(a,b), link(a,a), link(b,b)).
```

</details>

### `@dumbo/symmetric closure`

Compute the symmetric closure (in `closure/2`) of the relation encoded by predicate `relation/2`.

| | predicate | |
|---|---|---|
| input | `relation(X,Y)` | the relation, e.g. undirected edges given in one direction |
| output | `closure(X,Y)` | relation in both directions |

Variant `@dumbo/symmetric closure guaranteed`: the same output, and `__debug__` atoms if the program derives the output outside the template too.

Size: at least 4000 elements (the largest input tried).

```prolog
friend(a,b).
__apply_template__("@dumbo/symmetric closure", (relation, friend), (closure, friends)).
__expect_model__(friends(a,b), friends(b,a)).
```

<details><summary>More cases</summary>

Loops and links in both directions:

```prolog
friend(a,a).
friend(a,b).
friend(b,a).
__apply_template__("@dumbo/symmetric closure", (relation, friend), (closure, friends)).
__expect_model__(friends(a,a), friends(a,b), friends(b,a)).
```

</details>

### `@dumbo/transitive closure`

Compute the transitive closure (in `closure/2`) of the relation encoded by predicate `relation/2`.

| | predicate | |
|---|---|---|
| input | `relation(X,Y)` | the relation |
| output | `closure(X,Z)` | X-Z if Z is reachable from X in one or more steps |

Variant `@dumbo/transitive closure guaranteed`: the same output, and `__debug__` atoms if the program derives the output outside the template too.

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
parent(a,b).
parent(b,c).
__apply_template__("@dumbo/transitive closure", (relation, parent), (closure, ancestor)).
__expect_model__(ancestor(a,b), ancestor(b,c), ancestor(a,c)).
```

<details><summary>More cases</summary>

Closure into the relation itself:

```prolog
link(a,b).
link(b,a).
__apply_template__("@dumbo/transitive closure", (relation, link), (closure, link)).
__expect_model__(link(a,b), link(b,a), link(a,a), link(b,b)).
```

</details>

### `@dumbo/antisymmetric part`

Remove X-Y if Y-X is also in the relation encoded by predicate `relation/2` (loops X-X are kept). The new relation is stored in predicate `closure/2`.

| | predicate | |
|---|---|---|
| input | `relation(X,Y)` | the relation |
| output | `closure(X,Y)` | X-Y of relation such that Y-X is not in relation (loops X-X are kept) |

Size: at least 4000 elements (the largest input tried).

```prolog
likes(a,b).
likes(b,a).
likes(a,c).
likes(c,c).
__apply_template__("@dumbo/antisymmetric part", (relation, likes), (closure, likes_one_way)).
__expect_model__(likes_one_way(a,c), likes_one_way(c,c)).
```

<details><summary>More cases</summary>

Only mutual pairs:

```prolog
likes(a,b).
likes(b,a).
__apply_template__("@dumbo/antisymmetric part", (relation, likes), (closure, likes_one_way)).
__project__(likes_one_way).
__expect_model__.
```

</details>

### `@dumbo/equivalence closure`

Compute the equivalence closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| input | `relation(X,Y)` | the relation |
| output | `closure(X,Y)` | smallest equivalence relation containing relation |

Variant `@dumbo/equivalence closure guaranteed`: the same output, and `__debug__` atoms if the program derives the output outside the template too.

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
item(a).
item(b).
item(c).
same(a,b).
__apply_template__("@dumbo/equivalence closure", (element, item), (relation, same), (closure, equivalent)).
__expect_model__(equivalent(a,a), equivalent(b,b), equivalent(c,c), equivalent(a,b), equivalent(b,a)).
```

<details><summary>More cases</summary>

Transitivity through the inverse:

```prolog
item(a).
item(b).
item(c).
item(d).
same(a,b).
same(c,b).
__apply_template__("@dumbo/equivalence closure", (element, item), (relation, same), (closure, equivalent)).
__expect_model__(equivalent(a,a), equivalent(a,b), equivalent(a,c), equivalent(b,a), equivalent(b,b),
            equivalent(b,c), equivalent(c,a), equivalent(c,b), equivalent(c,c), equivalent(d,d)).
```

</details>

### `@dumbo/inverse relation`

Compute the inverse relation (in `inverse/2`) of the relation encoded by predicate `relation/2`.

| | predicate | |
|---|---|---|
| input | `relation(X,Y)` | the relation |
| output | `inverse(Y,X)` | Y-X for every X-Y in relation (also: transpose of cell(R,C)) |

Variant `@dumbo/inverse relation guaranteed`: the same output, and `__debug__` atoms if the program derives the output outside the template too.

Size: at least 4000 elements (the largest input tried).

```prolog
parent(a,b).
__apply_template__("@dumbo/inverse relation", (relation, parent), (inverse, child)).
__expect_model__(child(b,a)).
```

<details><summary>More cases</summary>

Loops and several links:

```prolog
parent(a,a).
parent(a,b).
parent(a,c).
__apply_template__("@dumbo/inverse relation", (relation, parent), (inverse, child)).
__expect_model__(child(a,a), child(b,a), child(c,a)).
```

</details>

### `@dumbo/relation composition`

Compute the relation composition (in `composed/2`) of the relation encoded by predicate `relation/2`.

| | predicate | |
|---|---|---|
| input | `relation(X,Y)` | the relation |
| output | `composed(X,Z)` | X-Z if X-Y and Y-Z are in relation (two steps) |

Variant `@dumbo/relation composition guaranteed`: the same output, and `__debug__` atoms if the program derives the output outside the template too.

Size: at least 4000 elements (the largest input tried).

```prolog
parent(a,b).
parent(b,c).
__apply_template__("@dumbo/relation composition", (relation, parent), (composed, grandparent)).
__expect_model__(grandparent(a,c)).
```

<details><summary>More cases</summary>

Cycle:

```prolog
parent(a,b).
parent(b,a).
__apply_template__("@dumbo/relation composition", (relation, parent), (composed, grandparent)).
__expect_model__(grandparent(a,a), grandparent(b,b)).
```

</details>

### `@dumbo/relation is a function`

Require `relation/2` to be a total function from `domain/1`: every element of the domain is mapped to exactly one value.

| | predicate | |
|---|---|---|
| input | `domain/1` | the domain |
| input | `relation(Element,Value)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
person(a).
person(b).
born_in(a,rome).
born_in(b,rome).
__apply_template__("@dumbo/relation is a function", (domain, person), (relation, born_in)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
person(a).
person(b).
born_in(a,rome).
__apply_template__("@dumbo/relation is a function", (domain, person), (relation, born_in)).
__expect__(unsat).
```

```prolog
person(a).
born_in(a,rome).
born_in(a,paris).
__apply_template__("@dumbo/relation is a function", (domain, person), (relation, born_in)).
__expect__(unsat).
```

</details>

### `@dumbo/relation is injective`

Require `relation/2` to be injective: no two different elements are related to the same value.

| | predicate | |
|---|---|---|
| input | `relation(Element,Value)` |  |

Size: about 200 elements; beyond that, solving is what takes too long.

```prolog
assigned_desk(ann,1).
assigned_desk(bob,2).
__apply_template__("@dumbo/relation is injective", (relation, assigned_desk)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
assigned_desk(ann,1).
assigned_desk(bob,1).
__apply_template__("@dumbo/relation is injective", (relation, assigned_desk)).
__expect__(unsat).
```

</details>

### `@dumbo/relation is surjective`

Require `relation/2` to be surjective onto `codomain/1`: every element of the codomain is the value of some element.

| | predicate | |
|---|---|---|
| input | `relation(Element,Value)` |  |
| input | `codomain/1` | the values that must be covered |

Size: at least 4000 elements (the largest input tried).

```prolog
shift(day).
shift(night).
assigned_shift(ann,day).
assigned_shift(bob,night).
__apply_template__("@dumbo/relation is surjective", (relation, assigned_shift), (codomain, shift)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
shift(day).
shift(night).
assigned_shift(ann,day).
assigned_shift(bob,day).
__apply_template__("@dumbo/relation is surjective", (relation, assigned_shift), (codomain, shift)).
__expect__(unsat).
```

</details>

### `@dumbo/relation is a partial order`

Require `relation/2` to be a partial order on `element/1`: reflexive, antisymmetric and transitive. For a strict order, check the reflexive closure.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| input | `relation(X,Y)` | the relation |

Size: about 400 elements; beyond that, grounding is what takes too long.

```prolog
task(a).
task(b).
task(c).
not_after(a,a).
not_after(b,b).
not_after(c,c).
not_after(a,b).
not_after(a,c).
__apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
task(a).
task(b).
not_after(a,a).
not_after(b,b).
not_after(a,b).
not_after(b,a).
__apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
__expect__(unsat).
```

```prolog
task(a).
task(b).
task(c).
not_after(a,a).
not_after(b,b).
not_after(c,c).
not_after(a,b).
not_after(b,c).
__apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
__expect__(unsat).
```

```prolog
task(a).
task(b).
not_after(a,a).
not_after(a,b).
__apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
__expect__(unsat).
```

</details>

### `@dumbo/relation is a total order`

Require `relation/2` to be a total order on `element/1`: a partial order in which every two elements are comparable. For a strict order, check the reflexive closure.

| | predicate | |
|---|---|---|
| input | `element/1` | the elements |
| input | `relation(X,Y)` | the relation |

Size: about 400 elements; beyond that, grounding is what takes too long.

```prolog
runner(a).
runner(b).
not_behind(a,a).
not_behind(b,b).
not_behind(a,b).
__apply_template__("@dumbo/relation is a total order", (element, runner), (relation, not_behind)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
runner(a).
runner(b).
not_behind(a,a).
not_behind(b,b).
__apply_template__("@dumbo/relation is a total order", (element, runner), (relation, not_behind)).
__expect__(unsat).
```

</details>

### `@dumbo/transitive reduction`

Compute the transitive reduction (in `reduction/2`) of the acyclic relation `relation/2`: the links X-Y not implied by longer chains (the Hasse diagram of an order). Self-loops are dropped; the result is not meaningful for relations with cycles.

| | predicate | |
|---|---|---|
| input | `relation(X,Y)` | the relation, without cycles (self-loops are allowed) |
| output | `reduction(X,Y)` | links of relation/2 not implied by transitivity |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
precedes(a,b).
precedes(b,c).
precedes(a,c).
precedes(a,a).
__apply_template__("@dumbo/transitive reduction", (relation, precedes), (reduction, immediately_precedes)).
__expect_model__(immediately_precedes(a,b), immediately_precedes(b,c)).
```

<details><summary>More cases</summary>

Diamond:

```prolog
precedes(a,b).
precedes(a,c).
precedes(b,d).
precedes(c,d).
precedes(a,d).
__apply_template__("@dumbo/transitive reduction", (relation, precedes), (reduction, immediately_precedes)).
__expect_model__(immediately_precedes(a,b), immediately_precedes(a,c), immediately_precedes(b,d),
            immediately_precedes(c,d)).
```

</details>

### `@dumbo/guess total function`

Guess a total function (`function/2`) from `domain/1` to `codomain/1`: every element of the domain is mapped to exactly one value. See [`@dumbo/relation is injective`](closures.md#dumborelation-is-injective) and [`@dumbo/relation is surjective`](closures.md#dumborelation-is-surjective) to restrict it further.

| | predicate | |
|---|---|---|
| input | `domain/1` | the domain |
| input | `codomain/1` | the possible values |
| output | `function(Element,Value)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
exam(math).
room(r1).
room(r2).
held_in(math,r2).
__apply_template__("@dumbo/guess total function", (domain, exam), (codomain, room), (function, held_in)).
__expect_model__(held_in(math,r2)).
```

<details><summary>More cases</summary>

```prolog
exam(math).
exam(art).
room(r1).
__apply_template__("@dumbo/guess total function", (domain, exam), (codomain, room), (function, held_in)).
__expect_model__(held_in(math,r1), held_in(art,r1)).
```

</details>

### `@dumbo/guess one-to-one assignment`

Guess an assignment (`assign(Left,Right)`) of every element of `left/1` to a distinct element of `right/1`, using only the pairs in `allowed/2`. Every left element gets exactly one right element and every right element is used at most once; if the two sets have the same size, the assignment is a bijection. Typical uses: workers to jobs, students to projects, stable-marriage style problems.

| | predicate | |
|---|---|---|
| input | `left/1` | the elements to assign |
| input | `right/1` | the elements to assign to |
| input | `allowed(Left,Right)` | pairs that can be assigned |
| output | `assign(Left,Right)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
worker(ann).
worker(bob).
job(j1).
job(j2).
can_do(ann,j1).
can_do(bob,j1).
can_do(bob,j2).
__apply_template__("@dumbo/guess one-to-one assignment", (left, worker), (right, job), (allowed, can_do), (assign, does)).
__expect_model__(does(ann,j1), does(bob,j2)).
```

<details><summary>More cases</summary>

```prolog
worker(ann).
worker(bob).
job(j1).
can_do(ann,j1).
can_do(bob,j1).
__apply_template__("@dumbo/guess one-to-one assignment", (left, worker), (right, job), (allowed, can_do), (assign, does)).
__expect__(unsat).
```

</details>
