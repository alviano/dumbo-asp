# Changelog

## 0.29.0 (2026-12-28)

### Added
- `dumbo-asp mcp`: a server of the Model Context Protocol, for AI assistants (with the extra `mcp`). Its tools search and
  describe the core templates, and expand, test, solve and explain programs.

### Changed
- `__apply_template__`, `__template__` and `__end__` in a choice, a disjunction or a pool, as in
  `{__apply_template__("t")}.`, are an error: they used to be atoms like the others, and the template was not applied,
  silently.

## 0.28.0 (2026-12-25)

### Added
- Documentation in `docs`: three guides from a problem in words to a tested program (a timetable, a delivery route, a
  shortest plan), and the reference of the core templates, written from their metadata by `docs/build_reference.py`.
  The tests run the programs of the guides, and check that the reference is up to date.

### Changed
- An application that maps a predicate the template does not have, as `(nodes, town)` for a template with `node/1`, is
  an error, which suggests the closest name: the pair used to be ignored, silently.

## 0.27.0 (2026-12-25)

### Added
- `@dumbo/computed minimum spanning tree`: one minimum spanning tree, computed by the grounder without guess and
  optimization. A graph of 200 nodes and 450 links takes 0.1 s, and one of 2000 nodes and 5000 links 12 s;
  `@dumbo/minimum spanning tree` does not prove the optimum in 20 s with 40 nodes and 80 links.
- `python -m tests.templates.sizes` measures how large an input each core template takes, and
  `tests/templates/test_sizes.py` checks that their ground programs do not grow.

- Names for the arguments of the predicates of a template, and optional inputs: `__input__(link(From,To,Weight),
  "directed edges")`, `__input__(level(Level), "the priority of the cost", optional)`. `PredicateInfo` has
  `arguments`, `optional` and `signature`; the search of templates shows them, and `description` starts with them.
  `__input__(link, 3, "...")` is still accepted, and a description starting with `optional` marks an optional input.
  All the core templates declare them (names, for the predicates with two or more arguments).

### Changed
- `@dumbo/regions of grid cells` grounds and solves faster, with the same answer sets (checked against the previous
  encoding on 200 random and guessed inputs): a 14x14 grid of guessed cells takes 1.3 s, it was 14 s. The optional
  input `wanted_size/1` restricts the sizes reported: with 5 sizes, a 20x20 grid takes 3 s.
- An application whose input is read from a predicate that the program has only with other arities is an error
  (`link/2` read from `road`, in a program with `road/3` and no `road/2`): the template used to read nothing there,
  silently. So is a mapping of `link(3)` for a template with `link/2`. If the predicate comes from another file,
  declare it: `#defined road/2.`. Only templates declaring their interface are checked.

## 0.26.2 (2026-12-24)

### Fixed
- The core templates load safely from several threads at once: while one thread builds them (nothing cached), the
  others wait for the whole table. Two threads used to build it together, the second replacing the table under the
  first, which failed with `not a core template` and left the table broken for the process (an MCP server answering
  parallel template calls in a fresh cache). A build that fails now leaves no table, and the next call builds again.

## 0.26.1 (2026-12-22)

### Changed
- The tests of `@dumbo/cells enclosed in grid` name their barrier predicate `b` (it was `w`).

## 0.26.0 (2026-12-22)

### Added
- `@dumbo/value precedence` takes an optional `element/1` (all the elements of `assign/2`): grounding is then linear
  in elements x values instead of quadratic in the elements. `@dumbo/guess partition` passes its elements, so it
  grounds much smaller (1000 elements in 30 groups: 153k lines, it was 15M) and solves faster.
- `@dumbo/task precedences` takes an optional `time/1` (all the possible start times, as for `@dumbo/guess start
  times`): grounding is then linear in the time points for each precedence instead of quadratic.

### Changed
- `@dumbo/weighted shortest distance` bounds the path lengths to each node by its number of links from a start times
  the heaviest weight (a 40x40 grid: 3 s, it was 28 s).

Without the new inputs the templates behave and ground as before; with them the answer sets are the same.

## 0.25.0 (2026-12-22)

### Changed
- Faster grounding of core templates, with the same answer sets (checked against the previous encodings on random
  and guessed inputs):
  - `@dumbo/successor in natural order` (and its per-group variant), `@dumbo/value changes along sequence`, `@dumbo/tree
    centroids`, `@dumbo/goal at horizon`, `@dumbo/tasks end by the horizon`: a literal on the result of a `#min`/`#max`
    made grounding cubic (successor of 1000 elements: over 60 s, now 0.1 s). Every template ordering its input
    through `@dumbo/successor in natural order` benefits.
  - `@dumbo/equivalence closure` was cubic (transitivity joined the closure with itself); so was `@dumbo/regions of
    grid cells`, which now searches only from the cells with no smaller neighbour (a full 60x60 region: 1.8 s, it was
    over 60 s for 30x30).
  - `@dumbo/shortest distance` counted the reachable nodes inside its recursive rule (30x30 grid: 46 s, now 1.2 s).
  - `@dumbo/sliding moves in grid` passes the end of a slide back from where it stops instead of computing every line
    of sight (80x80 grid: 8.3 s, now 0.05 s).
  - `@dumbo/weighted shortest distance` bounds path lengths by the sum of the heaviest link into each node, not the
    sum of all weights.
  - Counts instead of a constraint per pair: `@dumbo/Latin Square`, `@dumbo/Sudoku`, `@dumbo/Diagonal Latin Square`,
    the Graeco-Latin squares (which also require each pair of values once when there are as many values as the
    size, so that the search is faster), `@dumbo/all different per group`, `@dumbo/relation is injective`, and
    `@dumbo/no overlapping tasks` (one count per resource and time point).

## 0.24.0 (2026-12-22)

### Changed
- Requires dumbo-utils 0.7 (it was 0.5), which no longer depends on valid8 (nor on decopatch, makefun and six).
  Validation errors are always `ValueError`: `Model.of_atoms` given something that is not made of atoms (e.g. a
  program) raised `TypeError` and now raises `ValueError`, as for the other invalid atoms.

## 0.23.0 (2026-12-22)

### Added
- Graphs: `@dumbo/undirected forest` (no cycle in an undirected graph, which can be guessed) and `@dumbo/tree
  centroids` (`largest_piece/2` and `centroid/1` of a tree).
- Grids: `@dumbo/cells enclosed in grid` (open cells connected to the border, `outside/2`, or enclosed by barriers,
  `enclosed/2`) and `@dumbo/rectangular regions of grid cells` (every region of the cells is a filled rectangle).
- Planning: `@dumbo/no repeated state` (no two time steps with the same `value(Fluent,Value,T)`).
- Ordering: `@dumbo/running total along sequence` (`total(Sequence,Stage,Sum)`).

## 0.22.1 (2026-12-22)

### Changed
- Requires dumbo-utils 0.5.1 (it was 0.4.x), which no longer pulls in typer, click, dataclass-type-validator,
  distlib and shellingham: installing dumbo-asp brings in fewer packages.

## 0.22.0 (2026-12-21)

### Added
- Planning with multi-valued fluents: `@dumbo/inertia of multi-valued fluents` (`value(Fluent,Value,T)` keeps its
  value until assigned; at most one value per step) and `@dumbo/multi-valued action effects` (`sets(Action,Fluent,
  Value)` gives `assigned/3`).

## 0.21.0 (2026-12-21)

### Changed
- `@dumbo/visible count along line` takes its input as `value(Line,Pos,V)` (it was `height/3`): programs mapping
  `height` in `__apply_template__` must map `value` instead.

## 0.20.1 (2026-12-21)

### Changed
- Neutral domains in the texts of core templates (docs, examples, tests and predicate descriptions): no puzzle or
  problem used in benchmarks of agents reading the catalogue is named as a typical use, and examples no longer use
  their predicates (e.g. `@dumbo/connected undirected graph` connects towers by cables, `@dumbo/cells between in
  line` checks segments, graph examples use tracks, corridors, flights, trails and links instead of roads between
  towns). The README example of tuple packing changes accordingly. The templates behave as before.

## 0.20.0 (2026-12-21)

### Added
- More options of the search can be suggested (as `--global-restarts`, `--rand-prob`, `--vsids-progress`), and
  flags can be switched off, as `__clingo_option__("--no-init-moms")`.

### Fixed
- Test workers with no more jobs exit by themselves (they were killed), and coverage measures them.

## 0.19.0 (2026-12-21)

### Added
- `__clingo_option__("--option", "value", Weight, Priority)` in templates and programs: suggested options of clingo's
  search, inherited by the programs and templates applying a template, and resolved as weak constraints (the best
  value at the highest priority; equally good values are left to the default and reported by lint). Tests use them,
  and `dumbo-asp expand` prints them, with the theory, as comments; `Template.expand` gives them
  (`Template.Expansion`). Only options of the search can be suggested (`clingo_options.SEARCH_OPTIONS`), with values
  made of words and numbers, and `--configuration` only with a named preset.
- Measured suggestions in core templates: `--opt-strategy=usc,oll,stratify` for `@dumbo/satisfy clauses`,
  `@dumbo/traveling salesperson` and `@dumbo/minimum spanning tree`; `--configuration=crafty` and
  `--opt-strategy=bb` for `@dumbo/knapsack`; `--opt-strategy=bb` for `@dumbo/bin packing`.

## 0.18.0 (2026-12-21)

### Added
- `__preferred__` in test blocks: only the answer sets preferred according to `#heuristic` count (as clingo's
  `--heuristic=Domain --enum-mode=domRec`, but with all the answer sets of each preferred assignment).
- Templates `@dumbo/subset-minimal (arity N)` (N = 0..9): prefer the answer sets whose `predicate/N` atoms are
  subset-minimal.

## 0.17.1 (2026-12-20)

### Changed
- Faster tests and lint (about 2.8 times on the core templates): statements without names to rename are not
  rewritten, and statements without `&` are not searched for theory atoms.

## 0.17.0 (2026-12-20)

### Added
- `__const__(name, value)` in test blocks: the value of a constant, overriding its `#const` (as `clingo -c`).
- Python scripts (`#script (python)`) in tests, for the functions of `@f(...)` terms: tests run only harmless
  scripts, in a small subset of Python (`dumbo_asp.primitives.scripts`), unless trusted (`Template.TRUST_SCRIPTS =
  True`, `dumbo-asp test --trust-scripts`); tests with scripts run in a worker process, and scripts in a namespace
  of their own with restricted built-in functions and imports.

## 0.16.1 (2026-12-20)

### Changed
- Releases are published to PyPI only by the release workflow (trusted publishing), with attestations of provenance.

## 0.16.0 (2026-12-20)

### Added
- External theories: clingo-dl (`dl`), clingcon and clingo-lpx (`lpx`), optional dependencies (`dumbo-asp[dl]`,
  `[clingcon]`, `[lpx]`, `[theories]`). `__theory__(name)` in templates and programs; tests solve with the theory
  (also incremental programs and in worker processes), the values of theory variables are the atoms
  `__value__(Variable, Value)`, and `__expect_value__(variable, value)` checks them; `__expect_answer_set__` and
  `__expect_no_answer_set__` over values are checked on the enumerated answer sets.
- `__variable__(name, arity, description)`: the theory variables of a template, mapped by `__apply_template__` and
  renamed inside theory atoms (local ones, `__x`, for each application); lint reports undeclared or unused theory
  variables, and theory atoms without a theory.
- Templates `@dumbo/dl task times`, `@dumbo/dl task precedences`, `@dumbo/dl no overlapping tasks`,
  `@dumbo/dl makespan within bound`, `@dumbo/csp variable domain`, `@dumbo/csp all different`,
  `@dumbo/csp linear inequalities`, `@dumbo/lpx linear inequalities` and `@dumbo/lpx maximize`.
- Names in metadata can be constants as well as strings: `__input__(relation, 2, "...")`; the core templates, the
  README and the examples use constants.
- `Template.expand_program_with_theories` (the program, the theories and their options),
  `SymbolicRule.theory_variables`, `has_theory_atoms` and `apply_theory_variable_renaming`; `describe` and `search`
  show theories and theory variables; the TextMate grammar highlights theory atoms and the new keywords.
- Tests of clingcon programs enumerate one answer set per Boolean part when no value is compared, and keep only the
  optimal answer sets of `&minimize`/`&maximize`; failures of `__expect_value__` show the value found, and values
  written as expressions (`1/3`) are malformed (rationals are strings, `"1/3"`).
- Lint reports templates needing two theories; `search` shows the theory of a template.
- Options of the theory solvers: `__theory__(lpx, "--strict")`, `__theory__(dl, "--propagate=full")`; they are used
  by the programs and templates applying the template (`Template.theory_options`), and `describe` shows them.

### Changed
- Names in metadata must be names (`_*[a-z]`, letters, digits, `_` and `'`), also when written as strings.
- `query/1`, the external of incremental solving, cannot be renamed by `__apply_template__`, and the incremental
  goal templates no longer declare it as input; a program using `query/1` without `#external query(t).` is malformed,
  and so is `__expect_horizon__(n)` beyond `__max_steps__`.

### Fixed
- `Template.instantiate` of templates applying templates with `#program` parts (as `@dumbo/incremental STRIPS
  state transition`) left an internal `#program` part, so the rules after the application were never grounded.
- Input files with `#program step(t).`/`check(t).` parts are solved incrementally.
- `describe` aligns the roles of the interface.

## 0.15.0 (2026-12-20)

### Added
- Incremental programs (`#program step(t).` and `#program check(t).`, as in clingo's `incmode`) in tests: they are
  solved horizon after horizon, and checked at the first horizon with an answer set; `__expect_horizon__(n)`,
  `__max_steps__(n)` (default `Template.MAX_TEST_STEPS`, 100) and the TextMate grammar keywords for them.
- Templates can put rules in several `#program` parts: after an application, the program continues in the part where
  the template was applied.
- Incremental planning templates: `@dumbo/incremental inertia`, `@dumbo/incremental one action per step`,
  `@dumbo/incremental action effects`, `@dumbo/incremental action preconditions`, `@dumbo/incremental goal`,
  `@dumbo/incremental STRIPS state transition` and `@dumbo/incremental STRIPS planning` (a shortest plan).

### Fixed
- The rules of a test block start in the `base` part, also when the program before it ends in another part; the
  parts other than `base` were not grounded by tests, which gave wrong results for incremental programs.

## 0.14.0 (2026-12-20)

### Added
- Lint checks the role of declared predicates: an `__output__` the template never derives, an `__input__` it derives
  (unless also declared as output: a predicate the template extends), and predicates declared twice.
- `SymbolicRule.head_predicates`: the predicates a statement can derive.

## 0.13.0 (2026-12-20)

### Changed
- `@dumbo/single start of chosen links` (0.12.0) is renamed `@dumbo/unique start node`, and `@dumbo/hamiltonian path`
  applies it.
- `@dumbo/antisymmetric closure` is renamed `@dumbo/antisymmetric part`: it removes pairs rather than adding them.
- `@dumbo/tasks end by the horizon` lets a task use the last time step: S + D - 1 <= H (it was S + D <= H).
- Template docs revised: typos, optional inputs marked as such, backticks around predicates, outputs explained
  (e.g. `place/4` of `@dumbo/polyomino placement`); examples and tests list facts one predicate per line; more tests.

### Fixed
- `@dumbo/eulerian path`: a node whose only link is a self-loop must be connected to the others.
- `@dumbo/subgraph isomorphism` with `induced`: a pattern node without a self-loop cannot map to a node with one.
- `@dumbo/spanning tree of undirected graph` accepts the empty graph.
- `@dumbo/guess increasing mapping` is unsatisfiable when there is no target (sources were left unmapped).
- `@dumbo/no overlapping tasks`: tasks of duration 0 overlap nothing.
- `@dumbo/guess permutation per group`: an element in two groups makes the program unsatisfiable (it got odd
  positions).
- `@dumbo/ordered interchangeable groups` did not order groups whose numbers had gaps, or were not integers.

## 0.12.0 (2026-12-20)

### Added
- Templates `@dumbo/precedences in positions` and `@dumbo/guess permutation respecting precedences` (ordering),
  `@dumbo/guess non-branching links` and `@dumbo/single start of chosen links` (graphs), `@dumbo/earliest goal time`
  and `@dumbo/STRIPS state transition` (planning), `@dumbo/tasks end by the horizon` (scheduling); proposed from
  tigerASP's library of modelling patterns.

## 0.11.0 (2026-12-19)

### Added
- Test expectations `__expect_answer_set__(atom, ...)` and `__expect_no_answer_set__(atom, ...)`: answer sets as
  wholes, checked by forcing the atoms in one solve (no enumeration), comparing the cost with the optimum.
- `__expect_models__(min, max)` and `__expect_models__(min, #sup)`: a range of models.
- `__timeout__(seconds)` in test blocks, `timeout=` in `Template.test_program` and `dumbo-asp test --timeout`: a test
  that does not finish in time fails, with the best cost found when optimizing; tests with a time limit run in a
  worker process, stopped also while grounding.
- `jobs=` in `Template.test_program` and `dumbo-asp test -j N`: tests run in parallel in worker processes.
- `__input_file__("path")` in test blocks: the facts of a file, relative to the file of the test (`dumbo-asp test`)
  or to `base_path=` in `Template.test_program`; `Template.with_resolved_input_files`.
- `TestOutcome` (and `TestFailure`) describe failures as data: `kind`, `expected`, `found` and `sample`.
- The TextMate grammar highlights the new keywords.

### Changed
- `python -m dumbo_asp` runs only as the main module (needed by worker processes).
- An expectation that cannot be decided within `MAX_TEST_ANSWER_SETS` answer sets fails saying so, and the others are
  decided on the answer sets found (before, any test reaching the limit failed).

### Fixed
- `__expect_cost__(0, ...)` passes when the weak constraints of the program have no ground instance (clingo reports
  no cost).

## 0.10.0 (2026-12-19)

### Added
- Templates `@dumbo/knapsack`, `@dumbo/bin packing` and `@dumbo/traveling salesperson` (optimization),
  `@dumbo/hitting set` and `@dumbo/set packing` (sets and counting), `@dumbo/action effects`,
  `@dumbo/parallel actions` and `@dumbo/minimize plan length` (planning).

### Changed
- Symmetry-breaking templates are loaded before optimization ones, so that the latter can use them.

## 0.9.1 (2026-12-19)

### Fixed
- Rules with non-ASCII text are no longer corrupted when edited (clingo columns count bytes).
- `with_named_anonymous_variables` with several `_` on one line; `with_extended_body` on rules built from an AST.
- `apply_predicate_renaming` (and template mappings) rename atoms only, not terms in comparisons, tuples or `@f` calls.
- `herbrand_base` and variable expansion take `#const` into account; conditional literals with strong negation or
  comparisons are expanded; atoms with arithmetic, intervals or pools can be matched.
- `disable()` of rules containing `%`; `to_zero_simplification_version` on `#false :- a.`; chained `__const__`.
- `ValueError` (instead of other exceptions or invalid text) for `__end_with__` without `__with__`, `head_atom` of
  choices and disjunctions, variables of directives, head aggregates in `to_zero_simplification_version`, and messages
  containing braces.
- Templates: a missing `__end__` (or `__end__` without `__template__`) is an error instead of dropping rules;
  `__shared_costs__` is kept in tests; the same `#const` from several applications; `limit` checked at the end;
  quoted template names; `__expect`-prefixed local predicates.
- `@dumbo/stable matching` accepted matchings blocked by a free right element.
- Queries: counter models and reduct checks with choice rules and disjunction; `validate_*` with generators and
  `#show`; `enumerate_models` with `#show` (no duplicates, shown terms); explanation graphs with arithmetic, intervals
  and pools, and query atoms missing from the Herbrand base; minimal unsatisfiable subsets are now minimal and keep
  directives; `compute_substitutions` after a failing query.
- Models: strong negation kept by `rename`, `substitute` and `project`; `of_elements` with special strings; total
  order on models with mixed elements.

## 0.9.0 (2026-12-19)

### Fixed

- `SymbolicRule.to_zero_simplification_version` (and so `SymbolicProgram.to_zero_simplification_version`) writes the
  names and the values of a single global variable as tuples of one element, `("X",)` and `(X,)`: before, the names
  were never a tuple, and the values only if the name of the variable was one character long. It also works on
  disabled rules (the result stays disabled), which raised a parsing error.
- Strong negation: `SymbolicAtom` supports strongly negated atoms (`-p(X)`, with `strongly_negated` and matching
  only atoms with the same sign), so `SymbolicAtom.of_ground_atom(-p(1))`, `positive_body_literals` and
  `negative_body_literals` of rules with `-p` work, `head_elements` keeps the `-` (also of pools, `-a(1;2)`), and
  `is_fact` is true for `-a.` (strongly negated `__const__` and `__with__` facts are left as they are).
- `SymbolicAtom.parse("#false")` has a predicate (`#false/0`), so `predicate_arity` and `match` work on it.
- `SymbolicTerm` supports negative numbers: `SymbolicTerm.of_int(-3)` and `SymbolicTerm.parse("-1")` give number
  terms (they raised `ValueError`). `SymbolicTerm.of_string` escapes quotes, backslashes and newlines.
- `ValueError` with a clear message, instead of `AttributeError`, `RuntimeError` or a bare `ValueError`, for:
  `SymbolicTerm.int_value`, `string_value`, `function_name` and `function_arity` on other kinds of terms;
  `SymbolicAtom.parse` of comparisons and aggregates; `Predicate.parse("p/x")`; and the body accessors of rules on
  directives.
- `SymbolicRule.serialize_as_strings` drops only ground comparisons that hold (or not, in the negative body):
  comparisons with variables, as `X = 1`, were dropped too.
- `SymbolicRule.choice_lower_bound` is the string `"0"` when missing (it was the int `0`).
- `Model.of_elements` takes strings that are not terms (`"hello world"`) as strings, as documented, instead of
  raising; `Model.block_up` raises `ValueError` on numbers and strings, which it wrote as atoms.
- `SymbolicProgram.herbrand_base_false_predicate_only` and `pack_xasp_navigator_url` no longer fail on models with
  numbers or strings.

### Added

- Docstrings for the public API (programs, rules, atoms, terms, predicates, models, queries, templates).
- The package type-checks with mypy (in CI too): `Template.expand_program` has overloads, so its result is a
  `SymbolicProgram` unless `return_templates=True`.
- Releases are tagged (`v0.6.0` to `v0.8.0` so far), and pushing a tag `vX.Y.Z` publishes to PyPI from GitHub Actions
  (trusted publishing) and creates a GitHub release with the notes of this file.
- The VS Code extension (`editors/dumbo-asp`) has the metadata of the Marketplace, and is packaged in CI; pushing a
  tag `vscode-vX.Y.Z` publishes it to the Visual Studio Marketplace and Open VSX.
- Tests of `pack_asp_chef_url` with models, and of `pack_xasp_navigator_url`.

### Changed

- CI uses the v7 actions, caches the poetry environment and the build of wasp, reports coverage (failing below
  94%), and Dependabot keeps actions and dependencies up to date.
- Imports are sorted (ruff rule `I`).

## 0.8.0 (2026-12-19)

### Added

- **Command line** `dumbo-asp` (also `python -m dumbo_asp`): `test` runs the examples, tests and lint of the
  templates in the given files, and their test blocks outside templates (exit code 1 on failures); `expand`,
  `search` and `describe`.
- `Template.test_program(program, lint=True)` runs all the tests of a program and returns a `Template.TestOutcome`
  per test (`passed`, `failure`), instead of stopping at the first failure. The tests of a template can apply the
  other templates of the program.
- `__test__` blocks outside templates test the program itself, together with the rest of it; they are dropped by
  the expansion.
- `Template.run_test_program(text, prefix=...)`, and a `prefix` argument for `run_test` and `run_tests`.
- `dumbo_asp.__version__`, a `py.typed` marker, and more classifiers.
- README: quick start, command line, testing your own templates and programs, and an overview of programs, models
  and queries (the examples are tested).

### Changed

- `typeguard` is a declared dependency (it was only installed through `dumbo-utils`).
- `dumbo_asp/primitives/templates.py` is split into `template_testing.py`, `template_catalogue.py`,
  `template_cache.py` and `core_template_families.py`; `Template` keeps the same API (the classes `TestCase`,
  `TestFailure` and `CatalogueEntry` are defined in the new modules, and `Template.TestCase` and the others still
  name them).
- Lint with ruff (pyflakes, bugbear and pyupgrade rules), in CI too. CI also checks that the PyCharm bundle is built
  from the grammar, and installs clingo and wasp so that the tests of minimal unsatisfiable subsets run.

## 0.7.0 (2026-12-19)

### Added

- Syntax highlighting for PyCharm and VS Code (`editors/dumbo-asp`, a TextMate grammar): clingo syntax plus
  template, example and test blocks, metadata, `__apply_template__`, expectations and local predicates; blocks fold.

### Changed

- **Tests and examples of templates are blocks of ASP code.** A test `__test__("name"). ... __end_test__.` (name
  optional) is a program that applies the template and states its expectations with `__expect__(sat|unsat)`,
  `__expect_model__(atom, ...)`, `__expect_models__(n)`, `__expect_true__`, `__expect_false__`,
  `__expect_possible__` and `__expect_cost__`, and `__project__(name, ...)` to restrict models; atoms are written
  without quoting. The example `__example__. ... __end_example__.` is a concrete usage (input, application,
  possibly expectations), and runs as a test: it must have an answer set and meet its expectations.
- **Breaking:** the one-line forms `__example__("...")` and `__test__("input", "expected")` are rejected;
  `Template.TestCase` is `(program, name="")`, and `Template.example_mapping()` is removed.
- `Template.lint()` reports templates without tests (no expectations in the example and no `__test__`), tests
  without expectations, unknown or malformed expectations, and duplicate test names. `Template.describe()` shows
  the example and the tests; `Template.search()` shows the `__apply_template__` lines of the example.
- The core templates were converted: 249 examples with input data, and 547 tests in all (including examples with
  expectations), every template having at least two except `@dumbo/init`. 31 tests were moved from the pytest
  suite, and 55 templates that had a single test got a test of an edge case (empty input, cycles, ties, loops,
  negative values, ...).

### Fixed

- `@dumbo/all simple directed paths` and `@dumbo/all simple directed paths and their length` did not terminate on
  graphs with cycles (without `max_length/1`), and produced non-simple paths for self-loops.
- `@dumbo/equivalence closure` (and its `guaranteed` variant) missed links implied by transitivity through
  symmetry, e.g. `a-c` from `a-b` and `c-b`.

## 0.6.0 (2026-12-19)

### Changed

- **Faster start-up:** a script that imports dumbo-asp and expands a program now starts in about 0.2s instead of
  3.7s (0.6s on the first run, which builds the cache of the core templates).
  - The expanded core templates are cached in the user cache folder (`~/.cache/dumbo-asp`, or `DUMBO_ASP_CACHE_DIR`;
    `DUMBO_ASP_NO_CACHE` disables it). The cache file is named after a digest of the package sources, the template
    files and the clingo version, so it is rebuilt after any change; stale and corrupted cache files are replaced.
    Tests use a temporary cache folder.
  - Runtime type checks (typeguard) are off unless the environment variable `DUMBO_ASP_TYPECHECK` is set: they took
    1.6s at import (typeguard re-parses a module for every decorated class) and slowed down every call. The tests
    turn them on in `tests/conftest.py`.
  - `SymbolicRule.head_atom` is cached, and the arguments of atoms and terms are built from their AST instead of
    being printed and parsed again (new `SymbolicTerm.of`).

## 0.5.2 (2026-12-19)

### Added

- 23 core templates, extracted from the encodings of the ASP Competition 2015 and 2017 benchmarks:
  - **graphs:** `degree-constrained subgraph`, `connected per group`, `routing tree to targets`,
    `reachable nodes per scenario`, `edge crossings between layers`, `stable matching` (optionally strong).
  - **grids:** `grid moves by offsets`, `toroidal adjacent grid cells`, `sliding moves in grid`.
  - **ordering:** `successor in natural order per group`, `guess increasing mapping`, `guess permutation per group`.
  - **sets and counting:** `all equal per group`.
  - **optimization:** `minimize chosen option cost` (incremental costs along sorted options).
  - **planning:** `actions without gaps`.
  - **logic and constraints** (new topic): `satisfy clauses` (SAT and weighted MaxSAT), `qualitative constraint network`
    (Allen's interval algebra, RCC8, point algebra, given their composition table).
  - **utilities:** `order-encoded integer guess`.

### Changed

- `@dumbo/acyclic graph` uses a linear well-founded check instead of the transitive closure: same models, far fewer
  ground rules (about 7 times fewer on 40 nodes with all links guessed).
- `@dumbo/adjacent grid cells` and `@dumbo/king adjacent grid cells` are built on `@dumbo/grid moves by offsets`.
- Core template files are loaded with `ordering` before `graphs` and `grids`, so that grid and graph templates can
  apply ordering templates.

## 0.5.1 (2026-12-17)

### Added

- 95 core templates, plus the `key on first argument (arity N)` family (N = 2..9), all with metadata and tests:
  - **graphs:** `undirected edges`, `path positions`, `guess connected subset`, `subgraph isomorphism`,
    `guess path between two nodes`, `eulerian path`, `articulation points`, `bridges`,
    `hamiltonian cycle`, `hamiltonian path`, `graph coloring`, `independent set`, `clique`,
    `vertex cover`, `dominating set`, `perfect matching`, `bipartite graph`, `node degrees`, `shortest distance`,
    `weighted shortest distance`, `acyclic graph`, `topological levels`, `rooted spanning tree`.
  - **closures:** `guess total function`, `guess one-to-one assignment`, `key on first argument (arity N)`,
    `relation is a function`, `relation is injective`, `relation is surjective`,
    `relation is a partial order`, `relation is a total order`, `transitive reduction`.
  - **sets and counting:** `guess subset`, `guess partition` (with symmetry breaking), `subset sum`,
    `all different per group`, `sum per group equals target`, `set union`, `set intersection`, `set difference`,
    `set cardinality`, `disjoint sets`,
    `exact cover`, `set cover`, `exactly k per group`, `at least k per group`, `at most k per group`,
    `count per group`, `sum per group`, `min and max per group`, `argmax per group`, `capacity per group`.
  - **grids:** `adjacent grid cells`, `king adjacent grid cells`, `no adjacent grid cells`, `no 2x2 block`,
    `neighbor count in grid`, `line of sight in grid`, `regions of grid cells`, `lines of grid`, `single loop in grid`,
    `visible count along line`, `polyomino placement`.
  - **ordering** (new topic): `successor in natural order`, `rank in natural order`, `guess permutation`,
    `at most k in sliding window`, `value changes along sequence`.
  - **scheduling** (new topic): `guess start times`, `no overlapping tasks`, `task precedences`,
    `resource usage over time`, `task end times`, `time windows`, `task lateness`.
  - **planning** (new topic): `inertia`, `one action per step`, `action preconditions`, `goal at horizon`,
    `fluent always holds`, `fluent eventually holds`, `fluent never holds`.
  - **optimization** (new topic): `minimize selected`, `maximize selected`, `minimize the maximum`,
    `minimum spanning tree`, `soft exactly k per group`; the cost priority is given by an optional `level/1`.
  - **symmetry breaking** (new topic): `value precedence`, `ordered interchangeable groups`,
    `lexicographically ordered rows`.
  - **utilities:** `default value` (for optional parameters), `cartesian product`, `range from bound`.
  - **debugging:** `debug relation is a function`, `debug values in domain`, `debug relation within domains`.

### Changed

- `Template.run_test` compares only optimal models when the program has weak constraints, and compares the
  predicates occurring in the expected facts in addition to the outputs of the template (so tests of templates
  without outputs, such as optimization templates, can check the guess).

## 0.5.0 (2026-12-15)

### Changed (may change the optimum of existing programs)

- **Weak constraints of different template applications no longer share cost tuples.** clingo pays the cost of
  each tuple once; before, a template with a weak constraint (or `#minimize`/`#maximize`) applied twice, or two
  templates penalizing the same tuple, paid the cost once instead of twice. Now every weak constraint produced by
  an application gets the term `"__application_<id>"` at the end of its tuple (nested applications get their own
  id, too), so costs add up. **Programs that apply a weak-constraint template more than once may get a different
  optimum.** Weak constraints written in the program itself are unchanged. A template that is meant to merge
  costs across its applications can contain `__shared_costs__.` to keep the previous behavior.
- **`Model.of_program` returns the unique (optimal) stable model, as intended:** it raises
  `Model.MultipleModelsError` if there are several stable models (or several optimal ones) with different shown
  atoms. Before, it returned the first model found (or one of the optimal models) without warning, and
  `MultipleModelsError` was never raised. Models are compared on their shown atoms (`#show`, or `#project` if
  given). To get any model of a program with several, build a `clingo.Control` and use `Model.of_control`, which
  keeps returning the first (or best found) model unless the control enumerates them (`--models=2 --project
  --opt-mode=optN`).
- `SymbolicRule.is_normal_rule` is false for rules whose head is a pool (`p(a;b).`) or a classically negated atom
  (`-q(1).`); before, using them as normal rules failed (e.g. `head_atom`).
- `SymbolicRule.predicates` reports the predicates of atoms only (also in aggregates, conditional literals,
  weak constraints and directives) and of `#show`/`#project`/`#defined` signatures; terms such as `f` in
  `#sum{1,f(X) : p(X)}` are no longer reported. It no longer fails on pools and classical negation.
- Local predicates of templates nested in core templates are named `__x_dumbo_<n>` instead of `__x_<uuid>`
  (they are still renamed with a unique id at each application).
- `@dumbo/strict subsets` and `@dumbo/strict supersets` no longer report unrelated sets (e.g. `{2}` and `{1,3}`).

### Fixed

- Syntax errors in `SymbolicTerm.parse` and `SymbolicAtom.parse` raise `Parser.Error` (with `llm_message`) instead
  of `TypeError`.
- A program with several syntax errors raises `Parser.Error` for the first one, instead of a `ValidationError`.
- `Parser.Error` accepts notes (`add_note`), as Python and pytest may add them; it was a frozen dataclass.
- `compute_minimal_unsatisfiable_subsets` and `explanation_graph` accept programs with directives: they select
  rules only, ignore `#show` and weak constraints, and `explanation_graph` rejects other directives with a clear
  error.
- `validate_in_all_models` and `validate_in_all_models_of_the_reduct` hold vacuously for programs without models,
  instead of raising `IndexError` (so `validate_cannot_be_true_in_any_stable_model` works for them, too).
- `pack_asp_chef_url` replaces the input already packed in the recipe URL, instead of keeping it.
- Unsupported cases raise `ValueError` instead of failing an `assert`.
- Memory leak: `SymbolicProgram.process_constants()` and `process_with_statements()` cached their results with
  `functools.cache`, which kept every processed program alive; results are now cached in the program itself.
- `compute_minimal_unsatisfiable_subsets` runs `clingo` and `wasp` directly instead of through `bash -c`, so paths
  with spaces (or shell characters) work; failures report the executable's error output.
- Parsing errors are raised without the internal clingo `RuntimeError` as context, so tracebacks show only the
  `Parser.Error`.
- `Model.as_facts` and `Model.as_choice_rules` escape strings (e.g. containing `"`), which produced invalid facts.
- `Model.map`, `rename`, `substitute` and `project` work on models with numbers and strings (they failed with
  `AttributeError`).
- Models with `p(...)` and `-p(...)` compare equal regardless of the order of their atoms (`p` comes first).
- `SymbolicAtom.strongly_negated` returns `False` instead of raising `AttributeError`.

### Dependencies

- `pyproject.toml` uses the standard `[project]` table (PEP 621) instead of the deprecated `[tool.poetry]`
  metadata, and adds readme, license, project URLs and classifiers; the build backend is `poetry-core>=2`. The
  wheel contains the same files as before.

- Removed `dateutils`, `cairocffi`, `Pillow` and `distlib`, which were not used (`distlib` is still installed by
  `dumbo-utils`).
- Upgraded `clingo` to 5.8.3, `pytest` to 9.2, `coverage` to 7.18, and all locked dependencies to their latest
  compatible versions.

### Added

- All clingo 5.8 statements are accepted, in programs and in templates: weak constraints, `#minimize`,
  `#maximize`, `#show`, `#const`, `#project`, `#heuristic`, `#external`, `#defined`, `#edge`, `#program`, ...
  Rules keep their source text; other statements are stored as clingo prints them (e.g. a `#minimize` becomes one
  weak constraint per element). Local and mapped predicates are renamed everywhere, including weak constraints,
  `#minimize` elements and `#show`/`#project`/`#defined` signatures. `SymbolicRule.is_rule`,
  `SymbolicRule.is_weak_constraint` and `SymbolicRule.ast_type` tell statements apart; methods that make sense
  for rules only (e.g. `head_atom`) raise `ValueError` on other statements.
- `Template.expand_program(..., prefix=...)`: local names `__x_<prefix>_<n>` numbered in order of appearance, so
  the same program and prefix always expand to the same text; expansions with different prefixes have disjoint
  local names. `prefix="auto"` uses `Template.auto_prefix(program)`, a digest of the program and of the core
  templates. Without a prefix, ids are uuids as before.
- `Template.instantiate_application(application_id, mapping)`, `Template.static_id`, `Template.shared_costs`.
- Template metadata (`__topic__`, `__input__`, `__output__`, `__example__`, `__test__`), checked by
  `Template.lint()` and `Template.run_tests()`, and a catalogue API: `Template.catalogue()`,
  `Template.search()`, `Template.describe()`, `Template.catalogue_entries()`, `Template.search_entries()`.
- Core templates: `@dumbo/connected undirected graph`, `@dumbo/connected grid cells`,
  `@dumbo/cells between in line`, `@dumbo/runs in line`, `@dumbo/transpose grid`,
  `@dumbo/exactly one per group`, `@dumbo/at most one per group`.
- Facts with pools (`set(s1;s2).`) are accepted by the template expansion.
- GitHub Actions workflow running the tests on Python 3.13 and 3.14; `pytest` from the project root runs `tests/`
  only.
