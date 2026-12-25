<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Debugging

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/fail if debug messages`](#dumbofail-if-debug-messages) | Make the program inconsistent if some `__debug__/*` atom is derived (arity 0..99). |
| [`@dumbo/debug expected exactly one instance (arity N)`](#dumbodebug-expected-exactly-one-instance-arity-n) | Derive `__debug__` atoms unless `predicate/N` has exactly one instance (N = 1..9). |
| [`@dumbo/debug expected some instances (arity N)`](#dumbodebug-expected-some-instances-arity-n) | Derive `__debug__` atoms if `predicate/N` has no instances (N = 1..9). |
| [`@dumbo/init`](#dumboinit) | Define `__debug_off__` (false unless `@dumbo/debug off` is applied), to avoid clingo warnings about it being undefined in the bodies of rules with… |
| [`@dumbo/debug off`](#dumbodebug-off) | Disable debug messages (e.g. in production): bodies of rules with atomic `__debug__/*` heads are extended with `not __debug_off__`, so that they derive… |
| [`@dumbo/debug relation is a function`](#dumbodebug-relation-is-a-function) | Derive `__debug__` atoms for every element of `domain/1` that is not mapped to exactly one value by `relation/2`. |
| [`@dumbo/debug values in domain`](#dumbodebug-values-in-domain) | Derive `__debug__` atoms for every value of `predicate/1` that is not in `domain/1`. |
| [`@dumbo/debug relation within domains`](#dumbodebug-relation-within-domains) | Derive `__debug__` atoms for every pair of `relation/2` whose first argument is not in `domain/1` or whose second argument is not in `codomain/1`. |

### `@dumbo/fail if debug messages`

Make the program inconsistent if some `__debug__/*` atom is derived (arity 0..99). Apply it during development, so that the checks of the `guaranteed` and `debug expected` templates become failures.

```prolog
__debug__("oops").
__apply_template__("@dumbo/fail if debug messages").
__expect__(unsat).
```

<details><summary>More cases</summary>

```prolog
__debug__(1,2,3,4,5,6,7).
__apply_template__("@dumbo/fail if debug messages").
__expect__(unsat).
```

```prolog
__apply_template__("@dumbo/fail if debug messages").
__expect__(sat).
```

</details>

### `@dumbo/debug expected exactly one instance (arity N)`

Derive `__debug__` atoms unless `predicate/N` has exactly one instance (N = 1..9).

One template per arity, `@dumbo/debug expected exactly one instance (arity 1)` to `@dumbo/debug expected exactly one instance (arity 9)`; shown for `@dumbo/debug expected exactly one instance (arity 2)`.

| | predicate | |
|---|---|---|
| input | `predicate/2` | the predicate to check |

```prolog
entry(1,2).
__apply_template__("@dumbo/debug expected exactly one instance (arity 2)", (predicate, entry)).
__apply_template__("@dumbo/fail if debug messages").
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
entry(1,2). entry(2,3).
__apply_template__("@dumbo/debug expected exactly one instance (arity 2)", (predicate, entry)).
__apply_template__("@dumbo/fail if debug messages").
__expect__(unsat).
```

</details>

### `@dumbo/debug expected some instances (arity N)`

Derive `__debug__` atoms if `predicate/N` has no instances (N = 1..9).

One template per arity, `@dumbo/debug expected some instances (arity 1)` to `@dumbo/debug expected some instances (arity 9)`; shown for `@dumbo/debug expected some instances (arity 2)`.

| | predicate | |
|---|---|---|
| input | `predicate/2` | the predicate to check |

```prolog
entry(1,2).
__apply_template__("@dumbo/debug expected some instances (arity 2)", (predicate, entry)).
__apply_template__("@dumbo/fail if debug messages").
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
__apply_template__("@dumbo/debug expected some instances (arity 2)", (predicate, entry)).
__apply_template__("@dumbo/fail if debug messages").
__expect__(unsat).
```

</details>

### `@dumbo/init`

Define `__debug_off__` (false unless [`@dumbo/debug off`](debugging.md#dumbodebug-off) is applied), to avoid clingo warnings about it being undefined in the bodies of rules with `__debug__/*` heads.

```prolog
__apply_template__("@dumbo/init").
__expect__(sat).
```

### `@dumbo/debug off`

Disable debug messages (e.g. in production): bodies of rules with atomic `__debug__/*` heads are extended with `not __debug_off__`, so that they derive nothing when this template is applied.

```prolog
__apply_template__("@dumbo/debug off").
```

<details><summary>More cases</summary>

```prolog
__debug__("oops").
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug off").
__expect__(sat).
```

Messages of guaranteed templates are not derived:

```prolog
foo(1).
bar(2).
__apply_template__("@dumbo/exact copy (arity 1)", (input, foo), (output, bar)).
__apply_template__("@dumbo/debug off").
__expect_false__(__debug__("@dumbo/exact copy (arity 1): unexpected ", bar(2), " without ", foo(2))).
```

</details>

### `@dumbo/debug relation is a function`

Derive `__debug__` atoms for every element of `domain/1` that is not mapped to exactly one value by `relation/2`.

| | predicate | |
|---|---|---|
| input | `domain/1` | the domain |
| input | `relation(Element,Value)` |  |

```prolog
__apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
```

<details><summary>More cases</summary>

```prolog
person(a).
born_in(a,rome).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
__expect__(sat).
```

```prolog
person(a).
born_in(a,rome).
born_in(a,paris).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
__expect__(unsat).
```

```prolog
person(a).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
__expect__(unsat).
```

</details>

### `@dumbo/debug values in domain`

Derive `__debug__` atoms for every value of `predicate/1` that is not in `domain/1`. To check one argument of a larger predicate, collect it first (see [`@dumbo/collect argument I of N`](utilities.md#dumbocollect-argument-i-of-n)).

| | predicate | |
|---|---|---|
| input | `predicate/1` | the values to check |
| input | `domain/1` | the allowed values |

```prolog
__apply_template__("@dumbo/debug values in domain", (predicate, assigned_color), (domain, color)).
```

<details><summary>More cases</summary>

```prolog
color(red).
assigned_color(red).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug values in domain", (predicate, assigned_color), (domain, color)).
__expect__(sat).
```

```prolog
color(red).
assigned_color(blu).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug values in domain", (predicate, assigned_color), (domain, color)).
__expect__(unsat).
```

</details>

### `@dumbo/debug relation within domains`

Derive `__debug__` atoms for every pair of `relation/2` whose first argument is not in `domain/1` or whose second argument is not in `codomain/1`.

| | predicate | |
|---|---|---|
| input | `relation(X,Y)` | the relation to check |
| input | `domain/1` | allowed first arguments |
| input | `codomain/1` | allowed second arguments |

```prolog
__apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
```

<details><summary>More cases</summary>

```prolog
person(a).
person(b).
parent(a,b).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
__expect__(sat).
```

```prolog
person(a).
person(b).
parent(a,c).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
__expect__(unsat).
```

```prolog
person(a).
person(b).
parent(c,a).
__apply_template__("@dumbo/fail if debug messages").
__apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
__expect__(unsat).
```

</details>
