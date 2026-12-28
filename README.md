# dumbo-asp

Utilities for Answer Set Programming, built on [clingo](https://potassco.org/clingo/): symbolic programs and
models, templates of common patterns (with a searchable catalogue and tests), and queries to debug and explain
programs.


# Prerequisites

- Python 3.13+
- Optional: the `clingo` and `wasp` executables, for `compute_minimal_unsatisfiable_subsets` (the `clingo` Python
  package does not provide the executable: on Debian and Ubuntu it is in the `gringo` package; wasp is built from
  [its sources](https://github.com/alviano/wasp))


## Install

Add to your project with
```bash
$ poetry add dumbo-asp
```

The external theories are optional: add `dumbo-asp[dl]` (clingo-dl), `dumbo-asp[clingcon]`, `dumbo-asp[lpx]`
(clingo-lpx), or `dumbo-asp[theories]` for all of them (see [External theories](#external-theories)).

Runtime type checks of the API (with [typeguard](https://typeguard.readthedocs.io/)) are off by default, as they slow
down import and execution; set the environment variable `DUMBO_ASP_TYPECHECK=1` to turn them on (the tests do).

The expanded core templates are cached in `~/.cache/dumbo-asp` (`$XDG_CACHE_HOME`, or `%LOCALAPPDATA%` on Windows), so
only the first run after installing or upgrading pays for building them. Set `DUMBO_ASP_CACHE_DIR` to use another
folder, or `DUMBO_ASP_NO_CACHE=1` to disable the cache; `Template.core_templates_cache_file()` gives the file in use.

## Quick start

<!-- quick-start:begin -->
```python
from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

program = SymbolicProgram.parse("""
link(a,b). link(b,c).
__apply_template__("@dumbo/transitive closure", (relation, link), (closure, reach)).
""")
expanded = Template.expand_program(program)  # plain ASP: the application becomes two rules on reach/2
model = Model.of_program(expanded)            # the unique answer set (see enumerate_models for more)
assert model.filter(lambda atom: atom.predicate_name == "reach").as_facts == "reach(a,b).\nreach(a,c).\nreach(b,c)."
```
<!-- quick-start:end -->

## Command line

```bash
$ dumbo-asp test my_templates.asp program.asp   # run examples, tests and lint (exit code 1 on failures)
$ dumbo-asp expand program.asp --prefix p       # print the program with templates expanded
$ dumbo-asp search grid connected               # search the core templates (no words: whole catalogue)
$ dumbo-asp describe "@dumbo/transitive closure"
```

The same is available as `python -m dumbo_asp ...`. Files given together are read as a single program. `expand`
starts with comments saying what the program needs to run with clingo: its theory, and the suggested clingo options
(see below).

## For AI assistants (MCP)

`dumbo-asp mcp` is a server of the [Model Context Protocol](https://modelcontextprotocol.io), with the extra `mcp`: an
assistant, as Claude, searches the core templates, and expands, tests, solves and explains the programs it writes. The
assistant starts it. With Claude Code, and [uv](https://docs.astral.sh/uv/) to install it:

```bash
$ claude mcp add dumbo-asp -- uvx --from "dumbo-asp[mcp]" dumbo-asp mcp
```

Each program runs in its own process, which is stopped if it takes too long. Programs cannot read files, and scripts run
only in tests, if harmless (see [Tests](#tests)). To let an assistant work on the recipes of
[ASP Chef](https://asp-chef.alviano.net), use the server of the npm package `asp-chef`: the two can be used together.

## Templates

A template is defined by `__template__("name"). ... __end__.` and applied by
`__apply_template__("name", (template_predicate, program_predicate), ...)`, which renames the predicates of
the template; predicates of the template starting with `__` are local to each application (except dunder predicates such as `__x__`, which are kept as they are).
`Template.expand_program(program)` expands all applications. The core templates are named `@dumbo/...`.

[docs](docs/README.md) has guides, from a problem to a program, and the reference of the core templates.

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
    __doc__("Compute the transitive closure (in `closure/2`) of the relation encoded by predicate `relation/2`.").
    __topic__("closures").
    __input__(relation(X,Y), "the relation").
    __output__(closure(X,Z), "X-Z if Z is reachable from X in one or more steps").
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

`__input__` and `__output__` declare the global predicates of the template (the others are local, `__x`): the
inputs are read, the outputs are derived (and possibly read). A predicate the template extends, with facts given by
the program and more derived by the template, is declared by both; usually, it is clearer to keep them apart (an
input `start/1` and an output `reach/1`) and let the user map both to one predicate, as in the test above.
An application whose input is read from a predicate that the program has only with other arities is an error; if the
right one comes from another file, declare it (`#defined road/2.`).
So is an application that maps a predicate the template does not have, as `(nodes, town)` for `node/1`.

The arguments of a declared predicate are variables, whose names tell what they are, or tuples of variables:
`__input__(link(From,To,Weight), "directed edges")`, `__output__(assign((Row,Col),Value), "one value per cell")`. An
input the template works without is marked by `optional` at the end: `__input__(level(Level), "the priority of the
cost, default 0", optional)`. The name and the arity can be given instead of the arguments, as in
`__input__(link, 3, "directed edges")`; the name is a constant, or a string. In Python, see the attributes
`arguments`, `optional` and `signature` of `template.metadata.inputs`; `description` includes them all.

The **example** `__example__. ... __end_example__.` is a concrete usage of the template: some input, the
`__apply_template__` call, and possibly the expected result. It is run as a test too: it must have an answer set,
and meet its expectations if it states some. `Template.search()` shows its `__apply_template__` lines, and
`Template.describe()` the whole example and the tests.

`template.run_tests()` runs the example and the tests of a template, and `template.lint()` reports missing
metadata or tests, malformed tests, predicates that are used but not declared (or the other way around), declared
twice, or declared in the wrong role (an output never derived by the template, an input derived by it). The same
atoms can be used in your own templates.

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
| `__expect_models__(min, max)`  | there are between `min` and `max` models (`__expect_models__(min, #sup)`: at least `min`) |
| `__expect_true__(atom, ...)`   | the atoms are in every answer set                                              |
| `__expect_false__(atom, ...)`  | the atoms are in no answer set                                                 |
| `__expect_possible__(atom, ...)` | each atom is in some answer set                                              |
| `__expect_cost__(cost, ...)`   | the cost of the optimal answer sets, one integer per level (highest first)     |
| `__expect_answer_set__(atom, ...)` | some answer set, restricted to the compared predicates, is exactly these atoms |
| `__expect_no_answer_set__(atom, ...)` | no answer set, restricted to the compared predicates, is exactly these atoms |
| `__expect_horizon__(n)`        | an incremental program (see below) has its first answer set at horizon `n`     |

`__project__(name, ...)` restricts models to the given predicates: `__expect_models__` counts different
restrictions, and `__expect_model__` compares the projected predicates plus those in its arguments (all predicates
not starting with `__` if neither names one, so `__expect_model__.` expects an empty model). Without
`__project__`, models are the answer sets without predicates starting with `__`. With weak constraints, only
optimal answer sets count, and all expectations but `unsat`, `__expect_models__(0)` and `__expect_no_answer_set__`
also require an answer set. A program whose weak constraints have no ground instance has cost 0 at every level.

`__expect_answer_set__` and `__expect_no_answer_set__` compare the same predicates as `__expect_model__`, and several
`__expect_answer_set__` with `__expect_models__(n)` state the whole set of answer sets. They are checked with one
solve that forces the atoms (with optimization, its cost is compared with the optimum), not by enumerating answer
sets, so they work also on programs with millions of them. The other expectations enumerate answer sets until they
are decided, up to `Template.MAX_TEST_ANSWER_SETS` (10,000): an expectation that these answer sets cannot decide fails,
and the failure says that the limit was reached.

A test block can also have these settings:

| setting                   | effect                                                                                  |
|---------------------------|-----------------------------------------------------------------------------------------|
| `__project__(name, ...)`  | the predicates of the models (see above)                                                |
| `__timeout__(seconds)`    | the test fails if it does not finish in time, with the best cost found when optimizing  |
| `__input_file__("path")`  | the facts (and rules) of a file are added to the test, as they are (without templates)  |
| `__max_steps__(n)`        | the largest horizon of an incremental program (default `Template.MAX_TEST_STEPS`, 100)  |
| `__const__(name, value)`  | the value of a constant, overriding its `#const` (as `clingo -c name=value`)            |
| `__preferred__`           | only the answer sets preferred by the `#heuristic` directives count (see below)         |

A relative path in `__input_file__` is relative to the file of the test with `dumbo-asp test`, and to the
`base_path` argument of `Template.test_program` (by default the current directory) otherwise. The timeout interrupts
solving, and the worker process running the test is stopped if grounding takes longer (see below).

With `__preferred__`, a test sees only the answer sets preferred according to the `#heuristic` directives, as with
`clingo --heuristic=Domain --enum-mode=domRec`: `#heuristic p(X). [1,false]` keeps the answer sets whose `p` atoms
are subset-minimal (as applied by `@dumbo/subset-minimal (arity N)`), and `[1,true]` those where they are
subset-maximal. clingo gives one answer set for each preferred assignment of the atoms in `#heuristic`; tests see
all the answer sets with a preferred assignment, so that the other atoms are free. Without `__preferred__`,
`#heuristic` does not change the answer sets. `__preferred__` is not supported with weak constraints, theories or
incremental programs.

Tests see the atoms of the answer sets: `#show` (also of terms, as `#show q(X) : p(X).`) and `#project` do not
change them; use `__project__` instead.

Python scripts (`#script (python) ... #end.`) can define the functions of `@f(...)` terms. As scripts could run
arbitrary code, tests run only harmless ones, in a small subset of Python checked before running them:

- imports are `from module import name` of `math`, `itertools`, `fractions`, some of `functools` (`reduce`,
  `lru_cache`, ...) and the symbols of `clingo` (`Number`, `String`, `Function`, ...);
- names are those of the script and common built-in functions (`len`, `range`, `sorted`, `int`, `str`, ...);
- attributes are those of symbols (`number`, `arguments`, ...), strings, numbers and collections (`split`,
  `append`, `items`, ...), and no name starts with `_`; there are no classes.

Scripts also run in a namespace of their own (not that of the Python program running the tests), with only those
built-in functions and imports. Other scripts fail (kind `__script__`, saying why) unless trusted, with `Template.TRUST_SCRIPTS = True` or
`dumbo-asp test --trust-scripts`: only for programs you trust. Tests with scripts run in a worker process (give them a
`__timeout__`, as even a harmless script can loop forever). Lua scripts are not supported by the clingo package on
PyPI.

#### Testing your own templates and programs

`Template.test_program(program)` (or `dumbo-asp test file.asp ...`) runs the example and the tests of every
template defined in the program, which can apply the other templates of the program, and reports the lint problems
of each template (pass `lint=False` to skip them). It returns one `Template.TestOutcome` per test, instead of
stopping at the first failure. An outcome has `passed` and the message `failure`, and describes a failure also as
data, so that a tool can show a diff: `kind` (the expectation that failed, or `__timeout__`, `__input_file__`,
`__theory__`, `__script__`, `malformed`, `lint`, `error`), `expected` and `found` (atoms, or values such as `unsat`, `2..#sup` or `[1, 0]`), and
`sample`, an answer set related to the failure restricted to the compared predicates. `timeout=` (or
`dumbo-asp test --timeout SECONDS`) is the time limit of each test without `__timeout__`.

`jobs=N` (or `dumbo-asp test -j N`, with `-j 0` for one process per CPU) runs the tests in parallel in `N` worker
processes. Tests with a time limit always run in a worker process, which is stopped if the test overruns its limit,
also while grounding (solving stops by itself, reporting the best cost found). Workers are started with Python's
spawn method, so a script that calls `Template.test_program` with `jobs` or timeouts must guard its main code with
`if __name__ == "__main__":`.

`__test__` blocks can also appear outside templates: they test the program itself, and run together with the rest
of it (its rules and templates); they are dropped when the program is expanded. For example:

```
size(a,1). size(b,2).
item_size(X) :- size(_,X).
__apply_template__("@my/quadruple", (number, item_size), (quadruple, big)).

__test__("sizes are quadrupled").
    __expect_model__(big(4), big(8)).
__end_test__.

__test__("with more items").
    size(c,5).
    __expect_true__(big(20)).
__end_test__.
```

#### Incremental programs

A program with the parts `#program step(t).` and `#program check(t).` is incremental, as for clingo's `incmode`:
horizon 0 grounds `base` and `check(0)`, each horizon n > 0 grounds `step(n)` and `check(n)`, and the external
`query(n)` (declared by `#external query(t).` in `check(t)`, and not renamed by `__apply_template__`) is true at
horizon n only. Tests solve such programs
horizon after horizon, and check their expectations at the first horizon with an answer set: `__expect_horizon__(n)`
states which one, and `__expect__(unsat)` means that there is no answer set up to `__max_steps__`. `query/1` is not
part of the models, and the rules of a test block are in the `base` part, unless they start another part.

A template can put its rules in several parts: after its application, the program continues in the part where it
was applied. The planning templates `@dumbo/incremental ...` (inertia, one action per step, action effects, action
preconditions, goal, STRIPS state transition, STRIPS planning) are the incremental counterparts of the planning
templates for a fixed horizon: the first horizon with an answer set gives the shortest plans, with no horizon to
guess. For example:

```
action(a). action(b).
precondition(b,p).
adds(a,p). adds(b,q).
goal(q).
__apply_template__("@dumbo/incremental STRIPS planning").

__test__("a plan of two steps").
    __project__(occurs).
    __expect_horizon__(2).
    __expect_model__(occurs(a,1), occurs(b,2)).
__end_test__.
```

clingo resolves `#include` statements while parsing, so `#include <incmode>.` does not survive the expansion: give it
to clingo with the expanded program, as in `dumbo-asp expand plan.asp > plan.lp` and then
`echo '#include <incmode>.' | clingo plan.lp -`.

### External theories

Programs and templates can use the theory atoms of clingo-dl (difference logic: `&diff{ u - v } <= d`), clingcon
(constraint programming: `&dom`, `&sum`, `&distinct`, `&minimize`, ...) and clingo-lpx (linear programming over the
rationals: `&sum`, `&maximize`, ...). A template states the theory it needs with `__theory__(dl)` (or `clingcon`,
`lpx`), and a program with a fact `__theory__(dl).`; a program needs the theories of the templates it applies, and a
test can use one theory. Tests solve with it, and the values of the theory variables in an answer set are the atoms
`__value__(Variable, Value)` (integers, or strings such as `"1/3"` for clingo-lpx): they are not part of the models
unless projected or named, as in `__expect_value__(start(a), 0)` or `__project__(__value__)`.

Options of the theory solver follow its name, as on its command line: `__theory__(lpx, "--strict")` enables strict
inequalities (as `&sum{ x } > 0`; values may then contain `e`, an infinitesimal), and `__theory__(dl,
"--propagate=full")` sets a value. The options of a template are also used by the programs and templates applying it;
two values for the same option are an error, and so is an option the solver does not accept (in tests, a failure of
kind `__theory__`).

The theory variables named by a template, as `start` in `&diff{ end(T) - start(T) } <= 0`, are declared with
`__variable__(start, 1, "the start time of a task")` and mapped as predicates: `(start, begins)` in
`__apply_template__` renames them inside theory atoms; local ones (`__x`) are renamed for each application. Lint
reports theory variables that are not declared (or the other way around), and theory atoms without a theory.

clingo-dl gives one solution of the difference constraints per answer set (usually the earliest times, but this is
not guaranteed: constrain the values a test checks), clingo-lpx one solution per answer set, and clingcon one answer
set per assignment; when no value is compared (in `__project__` or the expectations), tests of clingcon programs
enumerate one answer set per Boolean part. Objectives of the theories (`&minimize`, `&maximize`) are optimized by
them: tests see the optimal values, but no cost for `__expect_cost__`; clingcon finds one optimal answer set, not
all of them. `__expect_value__` takes values as written: rationals are strings, as `"1/3"`. The core
templates `@dumbo/dl ...` (task times, precedences, no overlapping tasks, makespan within bound), `@dumbo/csp ...`
(variable domain, all different, linear inequalities) and `@dumbo/lpx ...` (linear inequalities, maximize) use them.
For example:

```
job(a). job(b).
len(a,3). len(b,2).
on(a,m). on(b,m).
deadline(5).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
__apply_template__("@dumbo/dl no overlapping tasks", (uses, on)).
__apply_template__("@dumbo/dl makespan within bound", (task, job), (bound, deadline)).

__test__("b first").
    :- not ordered(b,a).
    __expect_value__(start(a), 2).
    __expect_value__(end(a), 5).
__end_test__.
```

The expanded program is solved by the theory's own solver, as `clingo-dl` or `clingcon` (with the theory's Python
package, `python -m clingodl`, `python -m clingcon` or `python -m clingolpx`).

### Suggested clingo options

Templates and programs can suggest options of clingo's search, as `--opt-strategy=usc` (core-guided optimization)
or `--configuration=crafty`, with a weight and a priority as in `#heuristic` and weak constraints:

```
__clingo_option__("--opt-strategy", "usc").            % weight 1 at priority 0
__clingo_option__("--configuration", "crafty", 2, 1). % weight 2 at priority 1
__clingo_option__("--eq-dfs").                         % a flag, without value
__clingo_option__("--no-init-moms").                   % a flag switched off (the value "no" of --init-moms)
```

Values are strings, as `"usc,k,disjoint"`, and are compared as a whole: `"usc"` and `"usc,k"` are different
values of `--opt-strategy`. Suggestions are inherited by the templates and programs that apply a template. The values
of an option are compared
as weak constraints are: at the highest priority first, by the largest weight of a suggestion of the value (not the
sum, so that applying a template more times, or through several templates, does not count more). The best value is
used by tests and printed by `dumbo-asp expand`; if two values are equally good, the option is left to clingo's
default, and lint reports the conflict. A program overrides its templates by suggesting at a higher priority.

Only the options of the search can be suggested (see `clingo_options.SEARCH_OPTIONS`): the configuration (one of
`auto`, `frumpy`, `jumpy`, `tweety`, `handy`, `crafty`, `trendy`, `many`), the heuristic, the optimization strategy,
restarts, deletion, preprocessing, parallel search, ... (not `--dom-mod`, which changes the answer sets of
`__preferred__`). Options that change the answer sets have their own settings
(`__const__`, `__project__`, `__preferred__`), and the options of a theory go in `__theory__`. Some core templates
suggest options that were measured to help on typical instances, as `--opt-strategy=usc,oll,stratify` for
`@dumbo/traveling salesperson`.

### Tuple packing: graph templates on grid coordinates

Graph templates take nodes as single terms (`node/1`, `link/2`). Cells of a grid, or any other object identified by
several values, are passed as tuples: `node((R,C))` and `link((R1,C1),(R2,C2))`. Define the packed predicates
with a rule each, and map them in `__apply_template__`. For example, radio towers on a map must be connected by
the cables laid between them:

<!-- tuple-packing-example:begin -->
```
tower(1,1,north). tower(1,3,east). tower(3,3,south). tower(3,1,west).
cable(1,1,1,3). cable(1,1,3,1). cable(1,3,3,3).

site((R,C)) :- tower(R,C,_).
wired((R1,C1),(R2,C2)) :- cable(R1,C1,R2,C2).
__apply_template__("@dumbo/connected undirected graph", (node, site), (link, wired)).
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


## Programs, models and queries

`SymbolicProgram.parse(text)` gives a program whose rules keep their source text; among others, it offers
`predicates`, `herbrand_universe` and `herbrand_base`, `apply_predicate_renaming(a=Predicate.parse("b"))`,
`process_constants()` (for `#const`), `expand_global_safe_variables(...)` and `move_before(...)`.
`Model` is a set of ground atoms (and numbers or strings): `Model.of_program(program)` is the unique (optimal)
answer set of a program, `Model.of_atoms(...)` builds one from atoms, and `filter`, `map`, `project`, `rename`,
`as_facts` and `as_choice_rules` transform or serialize it.

The module `dumbo_asp.queries` answers questions about a program:

- `enumerate_models(program, true_atoms=..., false_atoms=..., unknown_atoms=..., up_to=0)`: the answer sets
  compatible with a partial assignment (`up_to=0` for all of them); `enumerate_counter_models(program, model)` the
  counter models of a model;
- `compute_minimal_unsatisfiable_subsets(program, up_to=1)`: minimal subsets of the rules that are unsatisfiable,
  to find why a program has no answer set (requires the `clingo` and `wasp` executables);
- `validate_in_all_models(...)`, `validate_in_all_models_of_the_reduct(...)`,
  `validate_cannot_be_true_in_any_stable_model(...)`, `validate_cannot_be_extended_to_stable_model(...)`: raise
  `ValueError` if the property does not hold;
- `explanation_graph(program, answer_set, herbrand_base, query)`: why the atoms of `query` are true or false in
  `answer_set`, as a graph to inspect with the [xASP navigator](https://xasp-navigator.alviano.net/) via
  `pack_xasp_navigator_url(graph, open_in_browser=True)`;
- `pack_asp_chef_url(recipe, the_input)`: the URL of an [ASP Chef](https://asp-chef.alviano.net/) recipe (a URL
  copied from ASP Chef) with the given input (a string, a model or several models).
