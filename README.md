# dumbo-asp

Utilities for ASP


# Prerequisites

- Python 3.13+
- Optional: the `clingo` and `wasp` executables, for `compute_minimal_unsatisfiable_subsets`


## Install

Add to your project with
```bash
$ poetry add dumbo-asp
```

Runtime type checks of the API (with [typeguard](https://typeguard.readthedocs.io/)) are off by default, as they slow
down import and execution; set the environment variable `DUMBO_ASP_TYPECHECK=1` to turn them on (the tests do).

The expanded core templates are cached in `~/.cache/dumbo-asp` (`$XDG_CACHE_HOME`, or `%LOCALAPPDATA%` on Windows), so
only the first run after installing or upgrading pays for building them. Set `DUMBO_ASP_CACHE_DIR` to use another
folder, or `DUMBO_ASP_NO_CACHE=1` to disable the cache; `Template.core_templates_cache_file()` gives the file in use.

## Templates

A template is defined by `__template__("name"). ... __end__.` and applied by
`__apply_template__("name", (template_predicate, program_predicate), ...)`, which renames the predicates of
the template; predicates of the template starting with `__` are local to each application.
`Template.expand_program(program)` expands all applications. The core templates are named `@dumbo/...`.

### Expansion

- Programs and templates can contain any clingo 5.8 statement: weak constraints, `#minimize`/`#maximize`,
  `#show`, `#const`, `#project`, `#heuristic`, `#external`, pools, aggregates, conditional literals, ...
  Local and mapped predicates are renamed everywhere they occur as predicates.
- **Costs.** Weak constraints produced by a template application get `"__application_<id>"` at the end of their
  tuple, so that two applications (or two templates) penalizing the same tuple both pay. A template that should
  merge costs across its applications contains `__shared_costs__.`.
- **Reproducible names.** Local predicates are renamed `__x_<id>` at each application. By default the id is a
  uuid. With `Template.expand_program(program, prefix="p")` ids are `p_1`, `p_2`, ... in order of appearance, so
  the same program and prefix always expand to the same text; give different prefixes to expansions that may be
  combined. `prefix="auto"` derives the prefix from a digest of the program and of the core templates.

### Catalogue

```python
from dumbo_asp.primitives.templates import Template

print(Template.catalogue())                   # all core templates by topic, one line each
print(Template.catalogue(topic="grids"))      # one topic (see Template.TOPICS)
print(Template.search("grid connected"))      # best matches, with interface and example call (< 2000 chars)
print(Template.describe("@dumbo/runs in line"))  # full metadata: description, interface, example, tests
```

Arity variants (e.g. `@dumbo/exact copy (arity 0)` ... `(arity 9)`) are shown as one entry, and `guaranteed`
variants are mentioned in the entry of their base template. `Template.catalogue_entries()` and
`Template.search_entries()` return the same data as objects.

### Syntax highlighting

[`editors/dumbo-asp`](editors/dumbo-asp) is a TextMate grammar for ASP with the constructs of dumbo-asp (templates,
examples, tests, expectations), for VS Code, and as the bundle `editors/dumbo-asp.tmbundle` for PyCharm
(*Settings → Editor → TextMate Bundles*): see its README.

### Metadata of a template

Every core template declares its metadata next to its definition:

```
__template__("@dumbo/transitive closure").
    __doc__("Compute the transitive closure (in `closure/2`) of the relation encoded by predicates `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Z if Z is reachable from X in one or more steps").
    __example__.
        parent(a,b). parent(b,c).
        __apply_template__("@dumbo/transitive closure", (relation, parent), (closure, ancestor)).
        __expect_model__(ancestor(a,b), ancestor(b,c), ancestor(a,c)).
    __end_example__.
    __test__("closure into the relation itself").
        link(a,b). link(b,a).
        __apply_template__("@dumbo/transitive closure", (relation, link), (closure, link)).
        __expect_model__(link(a,b), link(b,a), link(a,a), link(b,b)).
    __end_test__.

    closure(X,Y) :- relation(X,Y).
    closure(X,Z) :- closure(X,Y), relation(Y,Z).
__end__.
```

The **example** `__example__. ... __end_example__.` is a concrete usage of the template: some input, the
`__apply_template__` call, and possibly the expected result. It is run as a test too: it must have an answer set,
and meet its expectations if it states some. `Template.search()` shows its `__apply_template__` lines, and
`Template.describe()` the whole example and the tests.

`template.run_tests()` runs the example and the tests of a template, and `template.lint()` reports missing
metadata or tests, malformed tests, and predicates that are used but not declared (or the other way around). The
same atoms can be used in your own templates.

#### Tests

A **test** `__test__("name"). ... __end_test__.` (the name is optional: `__test__.`) is a program of its own: it
applies the template (and any other) and states what it expects with these facts, removed before solving (atoms
are written as they are, with no quoting); the example can use them too:

| expectation                    | holds if                                                                       |
|--------------------------------|--------------------------------------------------------------------------------|
| `__expect__(sat)`              | there is some answer set                                                       |
| `__expect__(unsat)`            | there is no answer set                                                         |
| `__expect_model__(atom, ...)`  | in every answer set, the atoms of the compared predicates are exactly these     |
| `__expect_models__(n)`         | there are exactly `n` models                                                   |
| `__expect_true__(atom, ...)`   | the atoms are in every answer set                                              |
| `__expect_false__(atom, ...)`  | the atoms are in no answer set                                                 |
| `__expect_possible__(atom, ...)` | each atom is in some answer set                                              |
| `__expect_cost__(cost, ...)`   | the cost of the optimal answer sets, one integer per level (highest first)     |

`__project__(name, ...)` restricts models to the given predicates: `__expect_models__` counts different
restrictions, and `__expect_model__` compares the projected predicates plus those in its arguments (all predicates
not starting with `__` if neither names one, so `__expect_model__.` expects an empty model). Without
`__project__`, models are the answer sets without predicates starting with `__`. With weak constraints, only
optimal answer sets count, and all expectations but `unsat` and `__expect_models__(0)` also require an answer set.

### Tuple packing: graph templates on grid coordinates

Graph templates take nodes as single terms (`node/1`, `link/2`). Cells of a grid, or any other object identified by
several values, are passed as tuples: `node((R,C))` and `link((R1,C1),(R2,C2))`. Define the packed predicates
with a rule each, and map them in `__apply_template__`. For example, the islands of Hashi must be connected
by the bridges:

<!-- tuple-packing-example:begin -->
```
island(1,1,2). island(1,3,3). island(3,3,1). island(3,1,2).
bridge(1,1,1,3,1). bridge(1,1,3,1,1). bridge(1,3,3,3,1).

isl((R,C)) :- island(R,C,_).
adj((R1,C1),(R2,C2)) :- bridge(R1,C1,R2,C2,_).
__apply_template__("@dumbo/connected undirected graph", (node, isl), (link, adj)).
```
<!-- tuple-packing-example:end -->

Notes:

- `@dumbo/connected undirected graph` accepts each link in one direction only. `@dumbo/connected graph` follows
  links in their direction and checks reachability from the smallest node only; use it directly if `link/2` is
  already symmetric.
- A node trivially reaches itself: do not require it.
- The same packing works for any template: e.g. `in_group((R,C),R)` groups the cells of a row for
  `@dumbo/exactly one per group`, and `on((row,R),C)` / `on((col,C),R)` give the lines of a grid to
  `@dumbo/runs in line`.
- Outputs are packed the same way: e.g. `in_scc((R,C),ID)` from `@dumbo/strongly connected components`.
