# Templates of dumbo-asp

A template is a tested piece of ASP that you apply to your own predicates. The library has 200 of them, for the steps
that many programs share: assign, connect, order, schedule, plan, optimize.

- **[Guides](#guides)**: a problem in words, solved step by step.
- **[Reference](reference/README.md)**: every template, with its predicates, an example and the size it takes.
- **[README](../README.md#templates)**: how templates are written, expanded and tested.

## Guides

Each guide ends with the whole program, which is also a file you can run.

| guide | the problem | what it shows |
|---|---|---|
| [A timetable](guides/timetable.md) | lessons, teachers and rooms | assignments, "all different", a preference |
| [A delivery route](guides/delivery-route.md) | the shortest round of a van | graphs, one-way and two-way links, positions on a route |
| [A shortest plan](guides/shortest-plan.md) | hanging the pictures of an exhibition | actions with conditions and effects, unknown and fixed horizon |

## From a problem to templates

1. Write the steps of the problem, one line each: what is chosen, what is required, what is preferred.
2. Look for a template for each step, one step at a time: `dumbo-asp search one-to-one assignment`.
3. Read its predicates: `dumbo-asp describe "@dumbo/guess one-to-one assignment"`.
4. Write rules that turn your facts into the inputs of the template, then apply it.
5. Write the other steps as plain rules. A step that takes one short rule needs no template.
6. Add `__test__` blocks with small cases whose answer you know, and run `dumbo-asp test program.asp`.

Some steps and where to start:

| the step | templates |
|---|---|
| give each element one value | [`guess total function`](reference/closures.md#dumboguess-total-function) |
| give each element its own place | [`guess one-to-one assignment`](reference/closures.md#dumboguess-one-to-one-assignment) |
| no two elements of a group share a value | [`all different per group`](reference/sets-and-counting.md#dumboall-different-per-group) |
| a limit on each group | [`at most k per group`](reference/sets-and-counting.md#dumboat-most-k-per-group), [`capacity per group`](reference/sets-and-counting.md#dumbocapacity-per-group) |
| what can be reached, and how far it is | [`reachable nodes`](reference/graphs.md#dumboreachable-nodes), [`weighted shortest distance`](reference/graphs.md#dumboweighted-shortest-distance) |
| everything chosen is connected | [`connected undirected graph`](reference/graphs.md#dumboconnected-undirected-graph), [`connected grid cells`](reference/grids.md#dumboconnected-grid-cells) |
| visit everything once | [`hamiltonian cycle`](reference/graphs.md#dumbohamiltonian-cycle), [`traveling salesperson`](reference/optimization.md#dumbotraveling-salesperson) |
| tasks on shared machines | [`guess start times`](reference/scheduling.md#dumboguess-start-times), [`no overlapping tasks`](reference/scheduling.md#dumbono-overlapping-tasks) |
| actions that change a state | [`incremental STRIPS planning`](reference/planning.md#dumboincremental-strips-planning), [`STRIPS state transition`](reference/planning.md#dumbostrips-state-transition) |
| a preference | [`minimize selected`](reference/optimization.md#dumbominimize-selected), [`minimize the maximum`](reference/optimization.md#dumbominimize-the-maximum) |

## Common mistakes

- **Two arguments instead of a tuple.** `node/1` takes one term. A cell is `node((1,2))`, with double parentheses.
- **Another number of arguments.** `link/2` cannot be read from `road/3`: this is an error. Write
  `link(X,Y) :- road(X,Y,_).`, or use a template with weights.
- **A misspelt predicate of the template, or a pair the wrong way round.** The template's predicate goes first:
  `(node, shop)`. Both `(nodes, shop)` and `(shop, node)` are errors, which say what the template has. Up to version
  0.27.0 such a pair was ignored without a message.
- **An input left out.** The template then reads the predicate of the same name in your program. This is handy if you
  chose the same names, and wrong if you use `link/2` for something else.
- **A template for every rule.** `:- at(X,S), closed(S).` is shorter and clearer than any template.
