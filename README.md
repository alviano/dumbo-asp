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

### Metadata of a template

Every core template declares its metadata next to its definition:

```
__template__("@dumbo/transitive closure").
    __doc__("Compute the transitive closure (in `closure/2`) of the relation encoded by predicates `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Z if Z is reachable from X in one or more steps").
    __example__("__apply_template__(\"@dumbo/transitive closure\", (relation, parent), (closure, ancestor)).").
    __test__("parent(a,b). parent(b,c).", "ancestor(a,b). ancestor(b,c). ancestor(a,c).").

    closure(X,Y) :- relation(X,Y).
    closure(X,Z) :- closure(X,Y), relation(Y,Z).
__end__.
```

A test runs its input facts together with the example. The expected outcome is `SAT`, `UNSAT`, or the facts
that must be exactly the atoms of the output predicates (renamed as in the example), and of any other predicate
occurring in the expected facts, in the unique answer set (the unique optimal one, if there are weak constraints).
`template.run_tests()` runs the tests of a template, and `template.lint()` reports missing metadata and
predicates that are used but not declared (or the other way around). The same atoms can be used in your own
templates.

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
