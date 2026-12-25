<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Logic and constraints

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/satisfy clauses`](#dumbosatisfy-clauses) | Guess a truth assignment (`true/1`) satisfying the clauses given by their literals: `positive(Clause,Var)` and `negative(Clause,Var)`. |
| [`@dumbo/qualitative constraint network`](#dumboqualitative-constraint-network) | Guess one base relation (`label(X,Y,R)`) for every ordered pair of distinct entities in `entity/1` so that every triple is consistent with the composition… |
| [`@dumbo/csp variable domain`](#dumbocsp-variable-domain) | Constraint programming (clingcon): the integer variables in `domain(Variable,Min,Max)` take a value between Min and Max (both included). |
| [`@dumbo/csp all different`](#dumbocsp-all-different) | Constraint programming (clingcon): the integer variables of each group (`in_group(Variable,Group)`) take pairwise different values. |
| [`@dumbo/csp linear inequalities`](#dumbocsp-linear-inequalities) | Constraint programming (clingcon): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on integer variables. |
| [`@dumbo/lpx linear inequalities`](#dumbolpx-linear-inequalities) | Linear programming (clingo-lpx): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on rational variables. |

### `@dumbo/satisfy clauses`

Guess a truth assignment (`true/1`) satisfying the clauses given by their literals: `positive(Clause,Var)` and `negative(Clause,Var)`. A clause with `weight(Clause,W)` is soft: violating it costs W at priority `level/1` (default 0), as in weighted MaxSAT. Variables are the ones occurring in some clause.

| | predicate | |
|---|---|---|
| input | `positive(Clause,Var)` | Var occurs positively in Clause |
| input | `negative(Clause,Var)` | Var occurs negatively in Clause |
| input (optional) | `weight(Clause,W)` | for soft clauses |
| input (optional) | `level/1` | priority of the cost (default 0) |
| output | `true/1` | the variables assigned true |

Suggested options of clingo: `--opt-strategy=usc,oll,stratify`.

Size: at least 4000 elements (the largest input tried).

```prolog
pos(c1,x).
pos(c2,y).
neg(c1,y).
neg(c3,x).
weight(c3,1).
__apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
```

<details><summary>More cases</summary>

```prolog
pos(c1,x).
pos(c2,y).
neg(c1,y).
neg(c3,x).
__apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
__expect__(unsat).
```

```prolog
pos(c1,x).
pos(c2,y).
neg(c1,y).
neg(c3,x).
weight(c3,1).
__apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
__expect_model__(holds(x), holds(y)).
```

```prolog
pos(c1,x).
neg(c2,x).
weight(c1,3).
weight(c2,1).
__apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
__expect_model__(holds(x)).
```

</details>

### `@dumbo/qualitative constraint network`

Guess one base relation (`label(X,Y,R)`) for every ordered pair of distinct entities in `entity/1` so that every triple is consistent with the composition table: `composition(R1,R2,R3)` lists the relations R3 possible between X and Z when X R1 Y and Y R2 Z. Relations are the ones in `base/1`, with converses in `converse/2`; the table must respect converses, as in relation algebras, because each triple is checked once (X < Y < Z). A pair with `allowed(X,Y,R)` atoms can only take those relations (in either direction). Typical uses: Allen's interval algebra, RCC8, point algebra (qualitative temporal and spatial reasoning).

| | predicate | |
|---|---|---|
| input | `entity/1` | the entities |
| input | `base/1` | the base relations |
| input | `converse(R,Converse)` |  |
| input | `composition(R1,R2,R3)` | R3 is possible for the composition of R1 and R2 |
| input (optional) | `allowed(X,Y,R)` | the relations allowed between X and Y |
| output | `label(X,Y,R)` | for every ordered pair of distinct entities |

Size: about 100 elements; beyond that, grounding is what takes too long.

```prolog
point(a;b;c).
rel(lt;eq;gt).
conv(lt,gt).
conv(gt,lt).
conv(eq,eq).
comp(lt,lt,lt).
comp(lt,eq,lt).
comp(lt,gt,(lt;eq;gt)).
comp(eq,R,R) :- rel(R).
comp(gt,gt,gt).
comp(gt,eq,gt).
comp(gt,lt,(lt;eq;gt)).
may_be(a,b,lt).
may_be(b,c,lt).
may_be(c,a,(gt;eq)).
__apply_template__("@dumbo/qualitative constraint network", (entity, point), (base, rel), (converse, conv), (composition, comp), (allowed, may_be), (label, is)).
```

<details><summary>More cases</summary>

```prolog
point(a;b;c).
rel(lt;eq;gt).
conv(lt,gt).
conv(gt,lt).
conv(eq,eq).
comp(lt,lt,lt).
comp(lt,eq,lt).
comp(lt,gt,(lt;eq;gt)).
comp(eq,R,R) :- rel(R).
comp(gt,gt,gt).
comp(gt,eq,gt).
comp(gt,lt,(lt;eq;gt)).
may_be(a,b,lt).
may_be(b,c,lt).
may_be(c,a,lt).
__apply_template__("@dumbo/qualitative constraint network", (entity, point), (base, rel), (converse, conv), (composition, comp), (allowed, may_be), (label, is)).
__expect__(unsat).
```

```prolog
point(a;b;c).
rel(lt;eq;gt).
conv(lt,gt).
conv(gt,lt).
conv(eq,eq).
comp(lt,lt,lt).
comp(lt,eq,lt).
comp(lt,gt,(lt;eq;gt)).
comp(eq,R,R) :- rel(R).
comp(gt,gt,gt).
comp(gt,eq,gt).
comp(gt,lt,(lt;eq;gt)).
may_be(a,b,lt).
may_be(b,c,lt).
may_be(c,a,(gt;eq)).
__apply_template__("@dumbo/qualitative constraint network", (entity, point), (base, rel), (converse, conv), (composition, comp), (allowed, may_be), (label, is)).
__expect_model__(is(a,b,lt), is(b,c,lt), is(a,c,lt), is(b,a,gt), is(c,b,gt), is(c,a,gt)).
```

</details>

### `@dumbo/csp variable domain`

Constraint programming (clingcon): the integer variables in `domain(Variable,Min,Max)` take a value between Min and Max (both included). Variables are terms given by the facts; their values are `__value__(Variable,Value)` in tests, and every assignment is a different answer set. An empty domain (Min > Max) has no value.

| | predicate | |
|---|---|---|
| input | `domain(Variable,Min,Max)` |  |

Needs the theory `clingcon`.

```prolog
range(x,1,3).
__apply_template__("@dumbo/csp variable domain", (domain, range)).
__project__(__value__).
__expect_models__(3).
__expect_possible__(__value__(x,1), __value__(x,3)).
```

<details><summary>More cases</summary>

An empty domain:

```prolog
range(x,3,1).
__apply_template__("@dumbo/csp variable domain", (domain, range)).
__expect__(unsat).
```

</details>

### `@dumbo/csp all different`

Constraint programming (clingcon): the integer variables of each group (`in_group(Variable,Group)`) take pairwise different values. Typical uses: with [`@dumbo/csp variable domain`](logic-and-constraints.md#dumbocsp-variable-domain), permutations and puzzles without grounding the values.

| | predicate | |
|---|---|---|
| input | `in_group(Variable,Group)` |  |

Needs the theory `clingcon`.

```prolog
range(x,1,2).
range(y,1,2).
row(x,r).
row(y,r).
__apply_template__("@dumbo/csp variable domain", (domain, range)).
__apply_template__("@dumbo/csp all different", (in_group, row)).
__project__(__value__).
__expect_models__(2).
__expect_answer_set__(__value__(x,1), __value__(y,2)).
```

<details><summary>More cases</summary>

More variables than values:

```prolog
range(x,1,2).
range(y,1,2).
range(z,1,2).
row(x,r).
row(y,r).
row(z,r).
__apply_template__("@dumbo/csp variable domain", (domain, range)).
__apply_template__("@dumbo/csp all different", (in_group, row)).
__expect__(unsat).
```

</details>

### `@dumbo/csp linear inequalities`

Constraint programming (clingcon): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on integer variables. A lower bound is an upper bound with negated coefficients. Typical uses: with [`@dumbo/csp variable domain`](logic-and-constraints.md#dumbocsp-variable-domain), capacities and spending limits.

| | predicate | |
|---|---|---|
| input | `coefficient(Constraint,Variable,Coefficient)` | integers |
| input | `bound(Constraint,Bound)` | an integer |

Needs the theory `clingcon`.

```prolog
range(x,0,3).
range(y,0,3).
coef(c,x,2).
coef(c,y,3).
cap(c,6).
__apply_template__("@dumbo/csp variable domain", (domain, range)).
__apply_template__("@dumbo/csp linear inequalities", (coefficient, coef), (bound, cap)).
__project__(__value__).
__expect_models__(7).
__expect_no_answer_set__(__value__(x,2), __value__(y,1)).
```

<details><summary>More cases</summary>

A lower bound:

```prolog
range(x,0,3).
coef(c,x,-1).
cap(c,-3).
__apply_template__("@dumbo/csp variable domain", (domain, range)).
__apply_template__("@dumbo/csp linear inequalities", (coefficient, coef), (bound, cap)).
__expect_value__(x, 3).
```

</details>

### `@dumbo/lpx linear inequalities`

Linear programming (clingo-lpx): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on rational variables. The values are `__value__(Variable,Value)` in tests: integers as numbers, other rationals as strings (as "1/3"); clingo-lpx gives one solution per answer set. A lower bound is an upper bound with negated coefficients.

| | predicate | |
|---|---|---|
| input | `coefficient(Constraint,Variable,Coefficient)` | integers |
| input | `bound(Constraint,Bound)` | an integer |

Needs the theory `lpx`.

```prolog
coef(c,x,3).
cap(c,1).
coef(d,x,-3).
cap(d,-1).
__apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
__expect_value__(x, "1/3").
```

<details><summary>More cases</summary>

Infeasible:

```prolog
coef(c,x,1).
cap(c,0).
coef(d,x,-1).
cap(d,-1).
__apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
__expect__(unsat).
```

</details>
