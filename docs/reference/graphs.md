<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Graphs

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/undirected edges`](#dumboundirected-edges) | Normalize the links of an undirected graph given in either or both directions (`link/2`): each edge is reported once as `edge(X,Y)` with X < Y. |
| [`@dumbo/reachable nodes`](#dumboreachable-nodes) | Compute the nodes reached from the node(s) in `start/1`. |
| [`@dumbo/unique start node`](#dumbounique-start-node) | Compute the node (`first/1`) among `node/1` that no chosen link (`next/2`) enters, and require a unique such node: every other node is entered by a chosen… |
| [`@dumbo/connected graph`](#dumboconnected-graph) | Require every node in `node/1` to be reachable from the smallest node via directed links `link/2`. |
| [`@dumbo/connected undirected graph`](#dumboconnected-undirected-graph) | Require the undirected graph `node/1`, `link/2` to be connected (links in any direction). |
| [`@dumbo/spanning tree of undirected graph`](#dumbospanning-tree-of-undirected-graph) | Guess a spanning tree of the undirected graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/all simple directed paths and their length`](#dumboall-simple-directed-paths-and-their-length) | Compute all simple paths (no repeating nodes), and their length, of the directed graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/all simple directed paths`](#dumboall-simple-directed-paths) | Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/all simple directed paths of given length`](#dumboall-simple-directed-paths-of-given-length) | Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/cycle detection`](#dumbocycle-detection) | Detect cycles in the graph encoded by predicate `link/2`. |
| [`@dumbo/strongly connected components`](#dumbostrongly-connected-components) | Compute the strongly connected components (SCCs) of the graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/condensation graph`](#dumbocondensation-graph) | Compute the condensation graph of the graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/hamiltonian cycle`](#dumbohamiltonian-cycle) | Guess a Hamiltonian cycle (in `cycle/2`) of the directed graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/hamiltonian path`](#dumbohamiltonian-path) | Guess a Hamiltonian path (in `path/2`) of the directed graph encoded by predicates `node/1` and `link/2`. |
| [`@dumbo/graph coloring`](#dumbograph-coloring) | Guess a coloring (`assign/2`) of the nodes in `node/1` with colors in `color/1` such that linked nodes (`link/2`) have different colors. |
| [`@dumbo/independent set`](#dumboindependent-set) | Require the nodes in `selected/1` to form an independent set of the graph encoded by `link/2`: no two selected nodes are linked. `selected/1` is usually… |
| [`@dumbo/clique`](#dumboclique) | Require the nodes in `selected/1` to form a clique of the graph encoded by `link/2`: every two distinct selected nodes are linked (in some direction).… |
| [`@dumbo/vertex cover`](#dumbovertex-cover) | Require the nodes in `selected/1` to form a vertex cover of the graph encoded by `link/2`: every link has a selected endpoint. `selected/1` is usually… |
| [`@dumbo/dominating set`](#dumbodominating-set) | Require the nodes in `selected/1` to form a dominating set of the graph `node/1`, `link/2`: every node is selected or linked (in some direction) to a selected… |
| [`@dumbo/perfect matching`](#dumboperfect-matching) | Guess a perfect matching (in `matching/2`) of the undirected graph `node/1`, `link/2`: a set of links such that every node is in exactly one of them. |
| [`@dumbo/bipartite graph`](#dumbobipartite-graph) | Require the graph encoded by `node/1` and `link/2` to be bipartite, guessing the nodes of one part in `part/1` (the other part is the remaining nodes). |
| [`@dumbo/node degrees`](#dumbonode-degrees) | Compute the in-degree (`in_degree/2`) and out-degree (`out_degree/2`) of every node in `node/1` for the directed graph `link/2`; nodes without links have… |
| [`@dumbo/shortest distance`](#dumboshortest-distance) | Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following `link/2`. |
| [`@dumbo/weighted shortest distance`](#dumboweighted-shortest-distance) | Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following weighted links `link/3`. |
| [`@dumbo/acyclic graph`](#dumboacyclic-graph) | Require the directed graph encoded by `link/2` to have no cycles; `link/2` can be guessed (e.g. to guess a DAG or a precedence order). |
| [`@dumbo/undirected forest`](#dumboundirected-forest) | Require the undirected graph `edge/2` to have no cycle (a forest); `edge/2` can be guessed. |
| [`@dumbo/tree centroids`](#dumbotree-centroids) | Compute, for each node of the tree `node/1`, `link/2`, the size of the largest piece left when the node is removed (`largest_piece(Node,Size)`), and the… |
| [`@dumbo/topological levels`](#dumbotopological-levels) | Compute the level (`level/2`) of every node of the directed acyclic graph `node/1`, `link/2`: the number of links of the longest path reaching the node. |
| [`@dumbo/rooted spanning tree`](#dumborooted-spanning-tree) | Guess a spanning tree of the directed graph `node/1`, `link/2` rooted in the node in `root/1`: every other node gets one parent (`parent(Child,Parent)` with… |
| [`@dumbo/guess path between two nodes`](#dumboguess-path-between-two-nodes) | Guess a simple directed path (in `path/2`) from the node in `source/1` to the node in `target/1`, following `link/2`. |
| [`@dumbo/eulerian path`](#dumboeulerian-path) | Require the undirected graph `link/2` to have an Eulerian path (a walk using every link exactly once): all nodes with links are connected, and 0 or 2 of them… |
| [`@dumbo/articulation points`](#dumboarticulation-points) | Compute the articulation points (`articulation/1`) of the undirected graph `link/2`: the nodes whose removal disconnects their connected component. |
| [`@dumbo/bridges`](#dumbobridges) | Compute the bridges (`bridge(X,Y)` with X < Y) of the undirected graph `link/2`: the links whose removal disconnects their endpoints. |
| [`@dumbo/path positions`](#dumbopath-positions) | Number the nodes along a simple path or loop (`path/2`, e.g. guessed by `@dumbo/hamiltonian path` or `@dumbo/single loop in grid`): `position(Node,I)` with… |
| [`@dumbo/guess connected subset`](#dumboguess-connected-subset) | Guess a connected set of nodes (`selected/1`) of the undirected graph `node/1`, `link/2`, containing all nodes in `terminal/1`. |
| [`@dumbo/subgraph isomorphism`](#dumbosubgraph-isomorphism) | Guess an embedding (`map(PatternNode,Node)`, injective) of the directed pattern graph `pattern_node/1`, `pattern_link/2` into the graph `node/1`, `link/2`… |
| [`@dumbo/degree-constrained subgraph`](#dumbodegree-constrained-subgraph) | Guess a set of edges (`subgraph(X,Y)` with X < Y) of the undirected graph `link/2` such that every node with `degree_bounds(Node,Min,Max)` is the endpoint of… |
| [`@dumbo/connected per group`](#dumboconnected-per-group) | Require the nodes of each group (`in_group(Node,Group)`) to be connected using the links (`link/2`, in either direction) between nodes of the same group. |
| [`@dumbo/routing tree to targets`](#dumborouting-tree-to-targets) | Guess links (`route/2`) forming a tree that reaches every node in `target/1` from the node(s) in `root/1`, following directed links `link/2`: every routed… |
| [`@dumbo/reachable nodes per scenario`](#dumboreachable-nodes-per-scenario) | Compute, for every scenario, the nodes reached (`reach(Scenario,Node)`) from its start nodes (`start(Scenario,Node)`) following `link/2` without entering the… |
| [`@dumbo/edge crossings between layers`](#dumboedge-crossings-between-layers) | Compute the crossings (`crossing(X1,Y1,X2,Y2)`) of the links `link/2` drawn between layers (`in_layer(Node,Layer)`) when nodes are placed at… |
| [`@dumbo/stable matching`](#dumbostable-matching) | Guess a stable matching (`match(Left,Right)`) between the elements ranked in `left_pref(Left,Right,Score)` and `right_pref(Right,Left,Score)` (higher score =… |
| [`@dumbo/guess non-branching links`](#dumboguess-non-branching-links) | Guess links (`next/2`) among the directed links `link/2` between the nodes in `node/1`, with at most one link leaving and at most one entering each node… |

### `@dumbo/undirected edges`

Normalize the links of an undirected graph given in either or both directions (`link/2`): each edge is reported once as `edge(X,Y)` with X < Y. Self-loops are dropped. For both directions of every link, see [`@dumbo/symmetric closure`](closures.md#dumbosymmetric-closure).

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| output | `edge(X,Y)` | with X < Y for each edge |

Size: at least 4000 elements (the largest input tried).

```prolog
call(a,b).
call(b,a).
call(c,b).
call(c,c).
__apply_template__("@dumbo/undirected edges", (link, call), (edge, call_once)).
__expect_model__(call_once(a,b), call_once(b,c)).
```

<details><summary>More cases</summary>

Numbers:

```prolog
call(2,1).
call(1,3).
call(3,1).
__apply_template__("@dumbo/undirected edges", (link, call), (edge, call_once)).
__expect_model__(call_once(1,2), call_once(1,3)).
```

</details>

### `@dumbo/reachable nodes`

Compute the nodes reached from the node(s) in `start/1`. Reached nodes are stored in `reach/1`.

| | predicate | |
|---|---|---|
| input | `start/1` | the source nodes |
| input | `link(From,To)` | directed edges |
| output | `reach/1` | nodes reachable from some start node (start nodes included) |

Size: at least 4000 elements (the largest input tried).

```prolog
origin(a).
track(a,b).
track(b,c).
track(d,a).
__apply_template__("@dumbo/reachable nodes", (start, origin), (link, track), (reach, accessible)).
__expect_model__(accessible(a), accessible(b), accessible(c)).
```

<details><summary>More cases</summary>

Cycle and two start nodes:

```prolog
origin(a).
origin(c).
track(a,b).
track(b,a).
track(d,c).
__apply_template__("@dumbo/reachable nodes", (start, origin), (link, track), (reach, accessible)).
__expect_model__(accessible(a), accessible(b), accessible(c)).
```

</details>

### `@dumbo/unique start node`

Compute the node (`first/1`) among `node/1` that no chosen link (`next/2`) enters, and require a unique such node: every other node is entered by a chosen link (restrict `node/1` to cover only a part of a graph). Cycles detached from `first/1` are not excluded. Typical uses: the first node of a guessed path; with [`@dumbo/guess non-branching links`](graphs.md#dumboguess-non-branching-links) and [`@dumbo/reachable nodes`](graphs.md#dumboreachable-nodes) from `first/1`, a single path (see [`@dumbo/hamiltonian path`](graphs.md#dumbohamiltonian-path)).

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `next(From,To)` | the chosen links |
| output | `first/1` | the node no chosen link enters |

Size: at least 4000 elements (the largest input tried).

```prolog
n(1).
n(2).
n(3).
go(1,2).
go(2,3).
__apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
__expect_true__(start(1)).
```

<details><summary>More cases</summary>

Two separate chains:

```prolog
n(1).
n(2).
n(3).
n(4).
go(1,2).
go(3,4).
__apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
__expect__(unsat).
```

A node left out is a start:

```prolog
n(1).
n(2).
n(3).
go(1,2).
__apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
__expect__(unsat).
```

Pure cycle has no start:

```prolog
n(1).
n(2).
go(1,2).
go(2,1).
__apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
__expect__(unsat).
```

A detached cycle is not excluded:

```prolog
n(1).
n(2).
n(3).
n(4).
go(1,2).
go(3,4).
go(4,3).
__apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
__expect_model__(start(1)).
```

</details>

### `@dumbo/connected graph`

Require every node in `node/1` to be reachable from the smallest node via directed links `link/2`. The smallest node is according to natural order. If `link/2` is symmetric, this is connectivity of the undirected graph (see [`@dumbo/connected undirected graph`](graphs.md#dumboconnected-undirected-graph) otherwise); for a directed graph it is weaker than strong connectivity. Nodes can be tuples, e.g. `node((R,C))` for grid cells.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |

Size: at least 4000 elements (the largest input tried).

```prolog
room(1).
room(2).
room(3).
passage(1,2).
passage(2,3).
__apply_template__("@dumbo/connected graph", (node, room), (link, passage)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
room(1).
room(2).
room(3).
passage(1,2).
__apply_template__("@dumbo/connected graph", (node, room), (link, passage)).
__expect__(unsat).
```

```prolog
room(1).
room(2).
room(3).
passage(1,2).
passage(1,3).
__apply_template__("@dumbo/connected graph", (node, room), (link, passage)).
__expect__(sat).
```

Graph on grid coordinates:

```prolog
cell(1,1).
cell(1,2).
cell(2,2).
node((R,C)) :- cell(R,C).
link((R1,C1),(R2,C2)) :- cell(R1,C1), cell(R2,C2), |R1-R2| + |C1-C2| = 1.
__apply_template__("@dumbo/connected graph").
__expect__(sat).
```

Reachability from the smallest node only:

```prolog
node(1).
node(2).
node(3).
link(1,2).
link(1,3).
link(3,2).
__apply_template__("@dumbo/connected graph").
__expect__(sat).
```

Links are directed:

```prolog
node(1).
node(2).
node(3).
link(2,1).
link(3,2).
__apply_template__("@dumbo/connected graph").
__expect__(unsat).
```

</details>

### `@dumbo/connected undirected graph`

Require the undirected graph `node/1`, `link/2` to be connected (links in any direction). Nodes can be tuples: e.g. `node((R,C))` for points on a map and `link((R1,C1),(R2,C2))` for the connections between them. Each node is trivially connected to itself, so do not require a node to reach itself.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y)` | edges, in either or both directions |

Size: at least 4000 elements (the largest input tried).

```prolog
tower(1,1,north).
tower(1,3,east).
tower(3,3,south).
cable(1,1,1,3).
cable(3,3,1,3).
site((R,C)) :- tower(R,C,_).
wired((R1,C1),(R2,C2)) :- cable(R1,C1,R2,C2).
__apply_template__("@dumbo/connected undirected graph", (node, site), (link, wired)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
tower(1,1,north).
tower(1,3,east).
tower(3,3,south).
cable(1,1,1,3).
site((R,C)) :- tower(R,C,_).
wired((R1,C1),(R2,C2)) :- cable(R1,C1,R2,C2).
__apply_template__("@dumbo/connected undirected graph", (node, site), (link, wired)).
__expect__(unsat).
```

Links in one direction:

```prolog
node(1).
node(2).
node(3).
link(2,1).
link(3,2).
__apply_template__("@dumbo/connected undirected graph").
__expect__(sat).
```

</details>

### `@dumbo/spanning tree of undirected graph`

Guess a spanning tree of the undirected graph encoded by predicates `node/1` and `link/2`. The spanning tree is encoded by predicate `tree/2`.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y)` | edges; only links X-Y with X < Y are used, so give them in that direction or in both |
| output | `tree(X,Y)` | guessed edges X-Y (X < Y) of a spanning tree |

Size: about 200 elements; beyond that, solving is what takes too long.

Too slow? [`@dumbo/rooted spanning tree`](graphs.md#dumborooted-spanning-tree) takes much larger graphs: give the links in both directions, and any node as root.

```prolog
room(1).
room(2).
room(3).
corridor(1,2).
corridor(2,3).
__apply_template__("@dumbo/spanning tree of undirected graph", (node, room), (link, corridor), (tree, kept)).
__expect_model__(kept(1,2), kept(2,3)).
```

<details><summary>More cases</summary>

Path graph:

```prolog
link(2,1).
link(2,3).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/symmetric closure", (relation, link), (closure, link)).
__apply_template__("@dumbo/spanning tree of undirected graph").
__expect_model__(tree(1,2), tree(2,3)).
```

Empty graph:

```prolog
node(X) :- link(X,_).
__apply_template__("@dumbo/spanning tree of undirected graph").
__expect__(sat).
```

</details>

### `@dumbo/all simple directed paths and their length`

Compute all simple paths (no repeating nodes), and their length, of the directed graph encoded by predicates `node/1` and `link/2`. The length of the paths is optionally bounded by `max_length/1`. Paths are encoded by predicates `path/1`, `in_path/2` and `path_length/2`.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| input (optional) | `max_length/1` | bound on the number of links of a path |
| output | `path/1` | paths, as reversed lists (Last,(...,(First,nil))) |
| output | `in_path(Node,Path)` | Node occurs in Path |
| output | `path_length(Path,Length)` | Path has Length links |

Size: about 10 elements; beyond that, grounding is what takes too long.

```prolog
stop(1).
stop(2).
line(1,2).
__apply_template__("@dumbo/all simple directed paths and their length", (node, stop), (link, line)).
__expect_model__(path((1,nil)), path((2,nil)), path((2,(1,nil))), in_path(1,(1,nil)), in_path(2,(2,nil)),
            in_path(2,(2,(1,nil))), in_path(1,(2,(1,nil))), path_length((1,nil),0), path_length((2,nil),0),
            path_length((2,(1,nil)),1)).
```

<details><summary>More cases</summary>

Cycle and self-loop:

```prolog
stop(1).
stop(2).
line(1,2).
line(2,1).
line(2,2).
__apply_template__("@dumbo/all simple directed paths and their length", (node, stop), (link, line)).
__expect_model__(in_path(1,(1,(2,nil))), in_path(1,(1,nil)), in_path(1,(2,(1,nil))), in_path(2,(1,(2,nil))),
            in_path(2,(2,(1,nil))), in_path(2,(2,nil)), path((1,(2,nil))), path((1,nil)), path((2,(1,nil))), path((2,nil)),
            path_length((1,(2,nil)),1), path_length((1,nil),0), path_length((2,(1,nil)),1), path_length((2,nil),0)).
```

</details>

### `@dumbo/all simple directed paths`

Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`. The length of the paths is optionally bounded by `max_length/1`. Paths are encoded by predicates `path/1` and `in_path/2`.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| input (optional) | `max_length/1` | bound on the number of links of a path |
| output | `path/1` | paths, as reversed lists (Last,(...,(First,nil))) |
| output | `in_path(Node,Path)` | Node occurs in Path |

Size: about 10 elements; beyond that, grounding is what takes too long.

```prolog
stop(1).
stop(2).
stop(3).
line(1,2).
line(2,3).
max_hops(1).
__apply_template__("@dumbo/all simple directed paths", (node, stop), (link, line), (max_length, max_hops)).
__expect_model__(path((1,nil)), path((2,nil)), path((3,nil)), path((2,(1,nil))), path((3,(2,nil))),
            in_path(1,(1,nil)), in_path(2,(2,nil)), in_path(3,(3,nil)), in_path(1,(2,(1,nil))),
            in_path(2,(2,(1,nil))), in_path(2,(3,(2,nil))), in_path(3,(3,(2,nil)))).
```

<details><summary>More cases</summary>

All paths:

```prolog
link(1,2).
link(2,3).
link(2,4).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/all simple directed paths").
__expect_model__(path((1,nil)), path((2,nil)), path((3,nil)), path((4,nil)), path((2,(1,nil))), path((3,(2,nil))),
            path((4,(2,nil))), path((3,(2,(1,nil)))), path((4,(2,(1,nil))))).
```

Paths of at most one link:

```prolog
link(1,2).
link(2,3).
link(2,4).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
max_length(1).
__apply_template__("@dumbo/all simple directed paths").
__expect_true__(path((2,(1,nil))), path((3,(2,nil))), path((4,(2,nil)))).
__expect_false__(path((3,(2,(1,nil)))), path((4,(2,(1,nil))))).
```

Cycle and self-loop:

```prolog
stop(1).
stop(2).
line(1,2).
line(2,1).
line(2,2).
__apply_template__("@dumbo/all simple directed paths", (node, stop), (link, line), (max_length, max_hops)).
__expect_model__(in_path(1,(1,(2,nil))), in_path(1,(1,nil)), in_path(1,(2,(1,nil))), in_path(2,(1,(2,nil))),
            in_path(2,(2,(1,nil))), in_path(2,(2,nil)), path((1,(2,nil))), path((1,nil)), path((2,(1,nil))), path((2,nil))).
```

</details>

### `@dumbo/all simple directed paths of given length`

Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`. The length of the paths is fixed to `length/1`. Paths are encoded by predicates `path/1` and `in_path/2`.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| input | `length/1` | the number of links of the paths |
| output | `path/1` | paths, as reversed lists (Last,(...,(First,nil))) |
| output | `in_path(Node,Path)` | Node occurs in Path |

Size: about 200 elements; beyond that, solving is what takes too long.

```prolog
stop(1).
stop(2).
stop(3).
line(1,2).
line(2,3).
hops(2).
__apply_template__("@dumbo/all simple directed paths of given length", (node, stop), (link, line), (length, hops)).
__expect_model__(path((3,(2,(1,nil)))), in_path(1,(3,(2,(1,nil)))), in_path(2,(3,(2,(1,nil)))),
            in_path(3,(3,(2,(1,nil))))).
```

<details><summary>More cases</summary>

Paths of two links:

```prolog
link(1,2).
link(2,3).
link(2,4).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
length(2).
__apply_template__("@dumbo/all simple directed paths of given length").
__expect_model__(path((3,(2,(1,nil)))), path((4,(2,(1,nil))))).
```

</details>

### `@dumbo/cycle detection`

Detect cycles in the graph encoded by predicate `link/2`. Nodes involved in the detected cycles are stored in predicate `cycle/1`.

| | predicate | |
|---|---|---|
| input | `link(From,To)` | directed edges |
| output | `cycle/1` | nodes on some directed cycle (including self-loops) |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
depends_on(a,b).
depends_on(b,a).
depends_on(b,c).
__apply_template__("@dumbo/cycle detection", (link, depends_on), (cycle, in_cycle)).
__expect_model__(in_cycle(a), in_cycle(b)).
```

<details><summary>More cases</summary>

One cycle:

```prolog
link(1,2).
link(2,3).
link(2,4).
link(3,1).
__apply_template__("@dumbo/cycle detection").
__expect_model__(cycle(1), cycle(2), cycle(3)).
```

</details>

### `@dumbo/strongly connected components`

Compute the strongly connected components (SCCs) of the graph encoded by predicates `node/1` and `link/2`. SCCs are encoded by predicates `scc/1` and `in_scc/2`. The ID of every SCC is its smallest node (in the natural order of terms).

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| output | `scc/1` | SCC IDs (smallest node of the SCC) |
| output | `in_scc(Node,SCC)` | Node belongs to SCC ID |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
page(1).
page(2).
page(3).
links_to(1,2).
links_to(2,1).
links_to(2,3).
__apply_template__("@dumbo/strongly connected components", (node, page), (link, links_to)).
__expect_model__(scc(1), scc(3), in_scc(1,1), in_scc(2,1), in_scc(3,3)).
```

<details><summary>More cases</summary>

One cycle and a sink:

```prolog
link(1,2).
link(2,3).
link(2,4).
link(3,1).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/strongly connected components").
__expect_model__(in_scc(1,1), in_scc(2,1), in_scc(3,1), in_scc(4,4)).
```

</details>

### `@dumbo/condensation graph`

Compute the condensation graph of the graph encoded by predicates `node/1` and `link/2`. SCCs are encoded by predicates `scc/1` and `in_scc/2`, and links among SCCs are encoded by `scc_link/2`. The ID of every SCC is its smallest node (in the natural order of terms).

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| output | `scc/1` | SCC IDs (smallest node of the SCC) |
| output | `in_scc(Node,SCC)` | Node belongs to SCC ID |
| output | `scc_link(From,To)` | links between different SCCs |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
module(1).
module(2).
module(3).
imports(1,2).
imports(2,1).
imports(2,3).
__apply_template__("@dumbo/condensation graph", (node, module), (link, imports)).
__expect_model__(scc(1), scc(3), in_scc(1,1), in_scc(2,1), in_scc(3,3), scc_link(1,3)).
```

<details><summary>More cases</summary>

One cycle and a sink:

```prolog
link(1,2).
link(2,3).
link(2,4).
link(3,1).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/condensation graph").
__expect_model__(scc_link(1,4)).
```

</details>

### `@dumbo/hamiltonian cycle`

Guess a Hamiltonian cycle (in `cycle/2`) of the directed graph encoded by predicates `node/1` and `link/2`. Every node has exactly one successor and one predecessor in the cycle, and all nodes are reachable from the smallest node. For undirected graphs, give links in both directions.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| output | `cycle(From,To)` | guessed edges of the cycle |

Size: about 1000 elements; beyond that, solving is what takes too long.

```prolog
venue(1).
venue(2).
venue(3).
shuttle(1,2).
shuttle(2,3).
shuttle(3,1).
__apply_template__("@dumbo/hamiltonian cycle", (node, venue), (link, shuttle), (cycle, tour)).
__expect_model__(tour(1,2), tour(2,3), tour(3,1)).
```

<details><summary>More cases</summary>

```prolog
venue(1).
venue(2).
venue(3).
shuttle(1,2).
shuttle(2,3).
shuttle(3,2).
__apply_template__("@dumbo/hamiltonian cycle", (node, venue), (link, shuttle), (cycle, tour)).
__expect__(unsat).
```

</details>

### `@dumbo/hamiltonian path`

Guess a Hamiltonian path (in `path/2`) of the directed graph encoded by predicates `node/1` and `link/2`. The path visits every node exactly once; it starts from any node (to fix an endpoint, add e.g. `:- path(X,start).` to the program). For undirected graphs, give links in both directions.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| output | `path(From,To)` | guessed edges of the path |

Size: about 400 elements; beyond that, solving is what takes too long.

```prolog
exhibit(1).
exhibit(2).
exhibit(3).
aisle(1,2).
aisle(2,3).
aisle(3,2).
__apply_template__("@dumbo/hamiltonian path", (node, exhibit), (link, aisle), (path, visit)).
__expect_model__(visit(1,2), visit(2,3)).
```

<details><summary>More cases</summary>

```prolog
exhibit(1).
exhibit(2).
exhibit(3).
aisle(1,2).
aisle(1,3).
__apply_template__("@dumbo/hamiltonian path", (node, exhibit), (link, aisle), (path, visit)).
__expect__(unsat).
```

```prolog
exhibit(1).
__apply_template__("@dumbo/hamiltonian path", (node, exhibit), (link, aisle), (path, visit)).
__expect__(sat).
```

</details>

### `@dumbo/graph coloring`

Guess a coloring (`assign/2`) of the nodes in `node/1` with colors in `color/1` such that linked nodes (`link/2`) have different colors. Links are treated as undirected.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y)` | edges, in either or both directions |
| input | `color/1` | the available colors |
| output | `assign(Node,Color)` | for each node |

Size: at least 4000 elements (the largest input tried).

```prolog
country(a).
country(b).
colour(r).
colour(g).
border(a,b).
painted(a,r).
__apply_template__("@dumbo/graph coloring", (node, country), (link, border), (color, colour), (assign, painted)).
__expect_model__(painted(a,r), painted(b,g)).
```

<details><summary>More cases</summary>

```prolog
country(a).
country(b).
country(c).
colour(r).
colour(g).
border(a,b).
border(b,c).
border(a,c).
__apply_template__("@dumbo/graph coloring", (node, country), (link, border), (color, colour), (assign, painted)).
__expect__(unsat).
```

</details>

### `@dumbo/independent set`

Require the nodes in `selected/1` to form an independent set of the graph encoded by `link/2`: no two selected nodes are linked. `selected/1` is usually guessed, e.g. `{selected(X) : node(X)}.`, possibly with `#maximize`.

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| input | `selected/1` | the selected nodes |

Size: at least 4000 elements (the largest input tried).

```prolog
conflict(a,b).
conflict(b,c).
invited(a).
invited(c).
__apply_template__("@dumbo/independent set", (link, conflict), (selected, invited)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
conflict(a,b).
conflict(b,c).
invited(a).
invited(b).
__apply_template__("@dumbo/independent set", (link, conflict), (selected, invited)).
__expect__(unsat).
```

</details>

### `@dumbo/clique`

Require the nodes in `selected/1` to form a clique of the graph encoded by `link/2`: every two distinct selected nodes are linked (in some direction). `selected/1` is usually guessed, possibly with `#maximize`.

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| input | `selected/1` | the selected nodes |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
friend(a,b).
friend(b,c).
friend(c,a).
group(a).
group(b).
group(c).
__apply_template__("@dumbo/clique", (link, friend), (selected, group)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
friend(a,b).
friend(b,c).
group(a).
group(b).
group(c).
__apply_template__("@dumbo/clique", (link, friend), (selected, group)).
__expect__(unsat).
```

</details>

### `@dumbo/vertex cover`

Require the nodes in `selected/1` to form a vertex cover of the graph encoded by `link/2`: every link has a selected endpoint. `selected/1` is usually guessed, possibly with `#minimize`.

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| input | `selected/1` | the selected nodes |

Size: at least 4000 elements (the largest input tried).

```prolog
corridor(a,b).
corridor(b,c).
guard(b).
__apply_template__("@dumbo/vertex cover", (link, corridor), (selected, guard)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
corridor(a,b).
corridor(b,c).
guard(a).
__apply_template__("@dumbo/vertex cover", (link, corridor), (selected, guard)).
__expect__(unsat).
```

</details>

### `@dumbo/dominating set`

Require the nodes in `selected/1` to form a dominating set of the graph `node/1`, `link/2`: every node is selected or linked (in some direction) to a selected node. `selected/1` is usually guessed, possibly with `#minimize`.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y)` | edges, in either or both directions |
| input | `selected/1` | the selected nodes |

Size: at least 4000 elements (the largest input tried).

```prolog
server(a).
server(b).
server(c).
connected_to(a,b).
connected_to(c,b).
monitor(b).
__apply_template__("@dumbo/dominating set", (node, server), (link, connected_to), (selected, monitor)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
server(a).
server(b).
server(c).
connected_to(a,b).
connected_to(c,b).
monitor(a).
__apply_template__("@dumbo/dominating set", (node, server), (link, connected_to), (selected, monitor)).
__expect__(unsat).
```

</details>

### `@dumbo/perfect matching`

Guess a perfect matching (in `matching/2`) of the undirected graph `node/1`, `link/2`: a set of links such that every node is in exactly one of them. Matched pairs are reported once, as `matching(X,Y)` with X < Y.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y)` | edges, in either or both directions |
| output | `matching(X,Y)` | with X < Y for each matched pair |

Size: at least 4000 elements (the largest input tried).

```prolog
dancer(1..4).
compatible(1,2).
compatible(2,3).
compatible(3,4).
__apply_template__("@dumbo/perfect matching", (node, dancer), (link, compatible), (matching, couple)).
__expect_model__(couple(1,2), couple(3,4)).
```

<details><summary>More cases</summary>

```prolog
dancer(1..3).
compatible(1,2).
compatible(2,3).
__apply_template__("@dumbo/perfect matching", (node, dancer), (link, compatible), (matching, couple)).
__expect__(unsat).
```

</details>

### `@dumbo/bipartite graph`

Require the graph encoded by `node/1` and `link/2` to be bipartite, guessing the nodes of one part in `part/1` (the other part is the remaining nodes). Links are treated as undirected; the guess of `part/1` is not unique.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y)` | edges, in either or both directions |
| output | `part/1` | the nodes of one of the two parts |

Size: at least 4000 elements (the largest input tried).

```prolog
person(1..4).
rivals(1,2).
rivals(2,3).
rivals(3,4).
rivals(4,1).
__apply_template__("@dumbo/bipartite graph", (node, person), (link, rivals), (part, team_a)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
person(1..3).
rivals(1,2).
rivals(2,3).
rivals(3,1).
__apply_template__("@dumbo/bipartite graph", (node, person), (link, rivals), (part, team_a)).
__expect__(unsat).
```

```prolog
person(1..2).
rivals(1,2).
team_a(1).
__apply_template__("@dumbo/bipartite graph", (node, person), (link, rivals), (part, team_a)).
__expect_model__(team_a(1)).
```

</details>

### `@dumbo/node degrees`

Compute the in-degree (`in_degree/2`) and out-degree (`out_degree/2`) of every node in `node/1` for the directed graph `link/2`; nodes without links have degree 0. For an undirected graph given in both directions, the two degrees coincide.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| output | `in_degree(Node,Degree)` | Degree is the number of incoming links |
| output | `out_degree(Node,Degree)` | Degree is the number of outgoing links |

Size: at least 4000 elements (the largest input tried).

```prolog
page(a).
page(b).
page(c).
hyperlink(a,b).
hyperlink(c,b).
__apply_template__("@dumbo/node degrees", (node, page), (link, hyperlink), (in_degree, cited), (out_degree, cites)).
__expect_model__(cited(a,0), cited(b,2), cited(c,0), cites(a,1), cites(b,0), cites(c,1)).
```

<details><summary>More cases</summary>

Self-loop:

```prolog
page(a).
hyperlink(a,a).
__apply_template__("@dumbo/node degrees", (node, page), (link, hyperlink), (in_degree, cited), (out_degree, cites)).
__expect_model__(cited(a,1), cites(a,1)).
```

</details>

### `@dumbo/shortest distance`

Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following `link/2`. Unweighted: each link counts 1.

| | predicate | |
|---|---|---|
| input | `start/1` | the source nodes |
| input | `link(From,To)` | directed edges |
| output | `distance(Node,Length)` | Length of a shortest path from some start node |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
hub(a).
flight(a,b).
flight(b,c).
flight(a,c).
flight(c,d).
__apply_template__("@dumbo/shortest distance", (start, hub), (link, flight), (distance, hops)).
__expect_model__(hops(a,0), hops(b,1), hops(c,1), hops(d,2)).
```

<details><summary>More cases</summary>

Two start nodes and an unreachable node:

```prolog
hub(a).
hub(c).
flight(a,b).
flight(b,c).
flight(c,d).
flight(e,a).
__apply_template__("@dumbo/shortest distance", (start, hub), (link, flight), (distance, hops)).
__expect_model__(hops(a,0), hops(b,1), hops(c,0), hops(d,1)).
```

</details>

### `@dumbo/weighted shortest distance`

Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following weighted links `link/3`. Weights must be positive integers. For each node, path lengths up to its number of links from a start times the heaviest weight are considered, so grounding grows with the weights: prefer [`@dumbo/shortest distance`](graphs.md#dumboshortest-distance) for unit weights.

| | predicate | |
|---|---|---|
| input | `start/1` | the source nodes |
| input | `link(From,To,Weight)` | directed edges with positive integer weight |
| output | `distance(Node,Length)` | Length of a shortest path from some start node |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
terminal(a).
rail(a,b,5).
rail(a,c,1).
rail(c,b,2).
rail(b,d,1).
__apply_template__("@dumbo/weighted shortest distance", (start, terminal), (link, rail), (distance, minutes)).
__expect_model__(minutes(a,0), minutes(b,3), minutes(c,1), minutes(d,4)).
```

<details><summary>More cases</summary>

Cycle:

```prolog
terminal(a).
rail(a,b,2).
rail(b,a,1).
rail(b,c,2).
rail(a,c,5).
__apply_template__("@dumbo/weighted shortest distance", (start, terminal), (link, rail), (distance, minutes)).
__expect_model__(minutes(a,0), minutes(b,2), minutes(c,4)).
```

</details>

### `@dumbo/acyclic graph`

Require the directed graph encoded by `link/2` to have no cycles; `link/2` can be guessed (e.g. to guess a DAG or a precedence order).

| | predicate | |
|---|---|---|
| input | `link(From,To)` | directed edges |

Size: at least 4000 elements (the largest input tried).

```prolog
before(a,b).
before(b,c).
before(a,c).
__apply_template__("@dumbo/acyclic graph", (link, before)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
before(a,b).
before(b,c).
before(c,a).
__apply_template__("@dumbo/acyclic graph", (link, before)).
__expect__(unsat).
```

A self-loop is a cycle:

```prolog
before(a,b).
before(b,b).
__apply_template__("@dumbo/acyclic graph", (link, before)).
__expect__(unsat).
```

</details>

### `@dumbo/undirected forest`

Require the undirected graph `edge/2` to have no cycle (a forest); `edge/2` can be guessed. Each edge is given once (in either direction); a self-loop is a cycle, and the same edge in both directions counts once. The check orients each edge with at most one parent per node and no directed cycle: the orientation is a local guess, so one forest has an answer set for each choice of roots (project on the edges to count forests). For directed graphs see [`@dumbo/acyclic graph`](graphs.md#dumboacyclic-graph).

| | predicate | |
|---|---|---|
| input | `edge(A,B)` | an edge between A and B |

Size: at least 4000 elements (the largest input tried).

```prolog
shelf(1..4).
{ bracket(A,B) : shelf(A), shelf(B), A < B }.
:- #count{A,B : bracket(A,B)} != 3.
:- bracket(1,2), bracket(2,3), bracket(1,3).
__apply_template__("@dumbo/undirected forest", (edge, bracket)).
__expect__(sat).
```

<details><summary>More cases</summary>

A triangle is a cycle:

```prolog
e(a,b).
e(b,c).
e(c,a).
__apply_template__("@dumbo/undirected forest", (edge, e)).
__expect__(unsat).
```

A square with a tail is a cycle:

```prolog
e(1,2).
e(2,3).
e(3,4).
e(4,1).
e(4,5).
__apply_template__("@dumbo/undirected forest", (edge, e)).
__expect__(unsat).
```

Two trees, one edge given both ways:

```prolog
e(1,2).
e(2,1).
e(2,3).
e(4,5).
__apply_template__("@dumbo/undirected forest", (edge, e)).
__expect__(sat).
```

A self-loop:

```prolog
e(1,1).
__apply_template__("@dumbo/undirected forest", (edge, e)).
__expect__(unsat).
```

</details>

### `@dumbo/tree centroids`

Compute, for each node of the tree `node/1`, `link/2`, the size of the largest piece left when the node is removed (`largest_piece(Node,Size)`), and the centroids (`centroid/1`): the nodes whose largest piece has at most half of the nodes (2*Size <= N). `link/2` gives each edge in one direction or both; the tree must be connected, with N-1 edges. The tree is rooted at its smallest node and each subtree is counted through the descendants, so grounding grows with N times the depth (fine for thousands of nodes, not for a long path of 10^5). For another bound on the pieces use `largest_piece/2` directly.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes of the tree |
| input | `link(X,Y)` | the edges of the tree, in one direction or both |
| output | `largest_piece(Node,Size)` | the largest piece left when Node is removed has Size nodes |
| output | `centroid/1` | the nodes whose largest piece has at most half of the nodes |

Size: at least 4000 elements (the largest input tried).

```prolog
hut(a;b;c;d;e).
trail(a,b).
trail(b,c).
trail(c,d).
trail(d,e).
__apply_template__("@dumbo/tree centroids", (node, hut), (link, trail), (centroid, hub)).
__project__(hub).
__expect_model__(hub(c)).
```

<details><summary>More cases</summary>

Two centroids:

```prolog
n(1..4).
e(1,2).
e(2,3).
e(3,4).
__apply_template__("@dumbo/tree centroids", (node, n), (link, e)).
__project__(centroid, largest_piece).
__expect_model__(centroid(2), centroid(3), largest_piece(1,3), largest_piece(2,2), largest_piece(3,2), largest_piece(4,3)).
```

A star, edges in both directions:

```prolog
n(0..4).
e(0,1..4).
e(1..4,0).
__apply_template__("@dumbo/tree centroids", (node, n), (link, e)).
__project__(centroid).
__expect_model__(centroid(0)).
```

A single node:

```prolog
n(7).
__apply_template__("@dumbo/tree centroids", (node, n), (link, e)).
__project__(centroid, largest_piece).
__expect_model__(centroid(7), largest_piece(7,0)).
```

</details>

### `@dumbo/topological levels`

Compute the level (`level/2`) of every node of the directed acyclic graph `node/1`, `link/2`: the number of links of the longest path reaching the node. Nodes without incoming links have level 0, and every link goes from a lower to a higher level, so levels give a topological order. Nodes on (or after) a cycle get no meaningful level: check [`@dumbo/acyclic graph`](graphs.md#dumboacyclic-graph) if needed.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges, without cycles |
| output | `level(Node,Level)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
course(a).
course(b).
course(c).
course(d).
prerequisite(a,b).
prerequisite(b,c).
prerequisite(a,c).
prerequisite(d,c).
__apply_template__("@dumbo/topological levels", (node, course), (link, prerequisite), (level, semester)).
__expect_model__(semester(a,0), semester(b,1), semester(c,2), semester(d,0)).
```

<details><summary>More cases</summary>

Longest path wins:

```prolog
course(a).
course(b).
course(c).
course(d).
course(e).
prerequisite(a,b).
prerequisite(b,c).
prerequisite(c,d).
prerequisite(a,d).
__apply_template__("@dumbo/topological levels", (node, course), (link, prerequisite), (level, semester)).
__expect_model__(semester(a,0), semester(b,1), semester(c,2), semester(d,3), semester(e,0)).
```

</details>

### `@dumbo/rooted spanning tree`

Guess a spanning tree of the directed graph `node/1`, `link/2` rooted in the node in `root/1`: every other node gets one parent (`parent(Child,Parent)` with `link(Parent,Child)`) and all nodes descend from the root. For undirected graphs, give links in both directions; see also [`@dumbo/spanning tree of undirected graph`](graphs.md#dumbospanning-tree-of-undirected-graph).

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` | directed edges |
| input | `root/1` | the root of the tree |
| output | `parent(Child,Parent)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
pc(s).
pc(a).
pc(b).
server(s).
cable(s,a).
cable(a,b).
__apply_template__("@dumbo/rooted spanning tree", (node, pc), (link, cable), (root, server), (parent, uplink)).
__expect_model__(uplink(a,s), uplink(b,a)).
```

<details><summary>More cases</summary>

```prolog
pc(s).
pc(a).
pc(b).
server(s).
cable(s,a).
cable(b,a).
__apply_template__("@dumbo/rooted spanning tree", (node, pc), (link, cable), (root, server), (parent, uplink)).
__expect__(unsat).
```

</details>

### `@dumbo/guess path between two nodes`

Guess a simple directed path (in `path/2`) from the node in `source/1` to the node in `target/1`, following `link/2`. No node is visited twice and the path has no detached cycles. For undirected graphs, give links in both directions. Typical uses: routing, Numberlink/Flow (one application per color, plus [`@dumbo/at most one per group`](sets-and-counting.md#dumboat-most-one-per-group) on the cells).

| | predicate | |
|---|---|---|
| input | `link(From,To)` | directed edges |
| input | `source/1` | the start of the path |
| input | `target/1` | the end of the path |
| output | `path(From,To)` | guessed edges of the path |

Size: at least 4000 elements (the largest input tried).

```prolog
trail(a,b).
trail(b,c).
trail(a,c).
trail(c,a).
camp(a).
summit(c).
:- hike(a,c).
__apply_template__("@dumbo/guess path between two nodes", (link, trail), (source, camp), (target, summit), (path, hike)).
__expect_model__(hike(a,b), hike(b,c)).
```

<details><summary>More cases</summary>

```prolog
trail(a,b).
trail(c,b).
camp(a).
summit(c).
__apply_template__("@dumbo/guess path between two nodes", (link, trail), (source, camp), (target, summit), (path, hike)).
__expect__(unsat).
```

```prolog
trail(a,b).
trail(b,c).
trail(c,d).
trail(d,c).
camp(a).
summit(b).
:- not hike(c,d).
__apply_template__("@dumbo/guess path between two nodes", (link, trail), (source, camp), (target, summit), (path, hike)).
__expect__(unsat).
```

</details>

### `@dumbo/eulerian path`

Require the undirected graph `link/2` to have an Eulerian path (a walk using every link exactly once): all nodes with links are connected, and 0 or 2 of them have odd degree. With `closed/0` true, require an Eulerian circuit (no node of odd degree). Links can be given in either or both directions; self-loops are allowed.

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| input (optional) | `closed/0` | require a circuit |

Size: at least 4000 elements (the largest input tried).

```prolog
stroke(a,b).
stroke(b,c).
stroke(c,a).
stroke(c,d).
__apply_template__("@dumbo/eulerian path", (link, stroke)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
stroke(a,b).
stroke(b,c).
stroke(c,a).
stroke(c,d).
closed.
__apply_template__("@dumbo/eulerian path", (link, stroke)).
__expect__(unsat).
```

```prolog
stroke(a,b).
stroke(a,c).
stroke(a,d).
__apply_template__("@dumbo/eulerian path", (link, stroke)).
__expect__(unsat).
```

```prolog
stroke(a,b).
stroke(c,d).
__apply_template__("@dumbo/eulerian path", (link, stroke)).
__expect__(unsat).
```

A self-loop away from the other links:

```prolog
stroke(a,b).
stroke(c,c).
__apply_template__("@dumbo/eulerian path", (link, stroke)).
__expect__(unsat).
```

A self-loop keeps the degree even:

```prolog
stroke(a,b).
stroke(b,c).
stroke(c,a).
stroke(a,a).
closed.
__apply_template__("@dumbo/eulerian path", (link, stroke)).
__expect__(sat).
```

</details>

### `@dumbo/articulation points`

Compute the articulation points (`articulation/1`) of the undirected graph `link/2`: the nodes whose removal disconnects their connected component. Links can be given in either or both directions. Grounding is quadratic in the size of the graph.

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| output | `articulation/1` | the articulation points |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
cable(a,b).
cable(b,c).
cable(c,a).
cable(c,d).
__apply_template__("@dumbo/articulation points", (link, cable), (articulation, critical)).
__expect_model__(critical(c)).
```

<details><summary>More cases</summary>

```prolog
cable(a,b).
cable(b,c).
cable(c,a).
__apply_template__("@dumbo/articulation points", (link, cable), (articulation, critical)).
__project__(critical).
__expect_model__.
```

</details>

### `@dumbo/bridges`

Compute the bridges (`bridge(X,Y)` with X < Y) of the undirected graph `link/2`: the links whose removal disconnects their endpoints. Links can be given in either or both directions. Grounding is quadratic in the number of links.

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| output | `bridge(X,Y)` | with X < Y for each bridge |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
cable(a,b).
cable(b,c).
cable(c,a).
cable(c,d).
__apply_template__("@dumbo/bridges", (link, cable), (bridge, critical_cable)).
__expect_model__(critical_cable(c,d)).
```

<details><summary>More cases</summary>

Tree with links in both directions:

```prolog
cable(a,b).
cable(b,a).
cable(b,c).
__apply_template__("@dumbo/bridges", (link, cable), (bridge, critical_cable)).
__expect_model__(critical_cable(a,b), critical_cable(b,c)).
```

</details>

### `@dumbo/path positions`

Number the nodes along a simple path or loop (`path/2`, e.g. guessed by [`@dumbo/hamiltonian path`](graphs.md#dumbohamiltonian-path) or [`@dumbo/single loop in grid`](grids.md#dumbosingle-loop-in-grid)): `position(Node,I)` with the first node at position 1. The path starts at the node in `start/1` if given (required for loops), otherwise at the node without predecessor. Typical uses: Hidato and Numbrix (`:- hint(R,C,N), not position((R,C),N).`), turning a guessed path into a sequence.

| | predicate | |
|---|---|---|
| input | `path(From,To)` | the edges of a simple path or loop |
| input (optional) | `start/1` | first node (required for loops) |
| output | `position(Node,Position)` | from 1 |

Size: at least 4000 elements (the largest input tried).

```prolog
route(b,c).
route(a,b).
route(c,d).
__apply_template__("@dumbo/path positions", (path, route), (position, stop_number)).
__expect_model__(stop_number(a,1), stop_number(b,2), stop_number(c,3), stop_number(d,4)).
```

<details><summary>More cases</summary>

```prolog
route(b,c).
route(c,a).
route(a,b).
start(c).
__apply_template__("@dumbo/path positions", (path, route), (position, stop_number)).
__expect_model__(stop_number(c,1), stop_number(a,2), stop_number(b,3)).
```

</details>

### `@dumbo/guess connected subset`

Guess a connected set of nodes (`selected/1`) of the undirected graph `node/1`, `link/2`, containing all nodes in `terminal/1`. Combine with [`@dumbo/minimize selected`](optimization.md#dumbominimize-selected) for a Steiner tree, or with size constraints for districting; the empty set is accepted when there are no terminals. For grid cells, use `node((R,C))` and links between adjacent cells (see [`@dumbo/adjacent grid cells`](grids.md#dumboadjacent-grid-cells)).

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(X,Y)` | edges, in either or both directions |
| input (optional) | `terminal/1` | nodes that must be selected |
| output | `selected/1` | the guessed connected set |

Size: at least 4000 elements (the largest input tried).

```prolog
parcel(a).
parcel(b).
parcel(c).
parcel(d).
borders(a,b).
borders(b,c).
borders(c,d).
required(a).
required(c).
:- reserve(d).
__apply_template__("@dumbo/guess connected subset", (node, parcel), (link, borders), (terminal, required), (selected, reserve)).
__expect_model__(reserve(a), reserve(b), reserve(c)).
```

<details><summary>More cases</summary>

```prolog
parcel(a).
parcel(b).
parcel(c).
borders(a,b).
required(a).
required(c).
__apply_template__("@dumbo/guess connected subset", (node, parcel), (link, borders), (terminal, required), (selected, reserve)).
__expect__(unsat).
```

</details>

### `@dumbo/subgraph isomorphism`

Guess an embedding (`map(PatternNode,Node)`, injective) of the directed pattern graph `pattern_node/1`, `pattern_link/2` into the graph `node/1`, `link/2`: every pattern link is mapped to a link. With `induced/0` true, pattern non-links must also be mapped to non-links (induced subgraph). For undirected graphs, give links in both directions; with the same number of nodes and `induced`, this is graph isomorphism.

| | predicate | |
|---|---|---|
| input | `pattern_node/1` | the nodes of the pattern |
| input | `pattern_link(X,Y)` | the links of the pattern |
| input | `node/1` | the nodes of the graph |
| input | `link(X,Y)` | the links of the graph |
| input (optional) | `induced/0` | require an induced subgraph |
| output | `map(PatternNode,Node)` |  |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
p(1).
p(2).
pl(1,2).
v(a).
v(b).
v(c).
e(b,c).
__apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
__expect_model__(m(1,b), m(2,c)).
```

<details><summary>More cases</summary>

```prolog
p(1).
p(2).
p(3).
pl(1,2).
pl(2,3).
pl(3,1).
v(a).
v(b).
v(c).
e(a,b).
e(b,c).
__apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
__expect__(unsat).
```

```prolog
p(1).
p(2).
pl(1,2).
v(a).
v(b).
e(a,b).
e(b,a).
induced.
__apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
__expect__(unsat).
```

Induced: self-loops are links too:

```prolog
p(1).
p(2).
pl(1,2).
v(a).
v(b).
v(c).
e(a,b).
e(b,c).
e(c,c).
induced.
__apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
__expect_model__(m(1,a), m(2,b)).
```

</details>

### `@dumbo/degree-constrained subgraph`

Guess a set of edges (`subgraph(X,Y)` with X < Y) of the undirected graph `link/2` such that every node with `degree_bounds(Node,Min,Max)` is the endpoint of Min to Max chosen edges. Nodes without bounds are not constrained, and self-loops are ignored. Typical uses: b-matchings (bounds 0..b), 2-factors (2..2), selecting exactly half of the edges of each node.

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | edges, in either or both directions |
| input | `degree_bounds(Node,Min,Max)` |  |
| output | `subgraph(X,Y)` | with X < Y for each chosen edge |

Size: at least 4000 elements (the largest input tried).

```prolog
possible_link(a,b).
possible_link(b,c).
possible_link(c,a).
ports(a,2,2).
ports(b,2,2).
ports(c,2,2).
__apply_template__("@dumbo/degree-constrained subgraph", (link, possible_link), (degree_bounds, ports), (subgraph, wired)).
__expect_model__(wired(a,b), wired(a,c), wired(b,c)).
```

<details><summary>More cases</summary>

```prolog
possible_link(a,b).
possible_link(b,c).
ports(a,1,1).
ports(b,0,1).
ports(c,1,1).
__apply_template__("@dumbo/degree-constrained subgraph", (link, possible_link), (degree_bounds, ports), (subgraph, wired)).
__expect__(unsat).
```

</details>

### `@dumbo/connected per group`

Require the nodes of each group (`in_group(Node,Group)`) to be connected using the links (`link/2`, in either direction) between nodes of the same group. Groups can be guessed. Typical uses: connected colour classes, districts, Fillomino-like regions (with grid cells as `(R,C)` nodes).

| | predicate | |
|---|---|---|
| input | `in_group(Node,Group)` |  |
| input | `link(X,Y)` | edges, in either or both directions |

Size: about 1000 elements; beyond that, solving is what takes too long.

```prolog
district(a,1).
district(b,1).
district(c,2).
border(a,b).
border(b,c).
__apply_template__("@dumbo/connected per group", (in_group, district), (link, border)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
district(a,1).
district(b,2).
district(c,1).
border(a,b).
border(b,c).
__apply_template__("@dumbo/connected per group", (in_group, district), (link, border)).
__expect__(unsat).
```

</details>

### `@dumbo/routing tree to targets`

Guess links (`route/2`) forming a tree that reaches every node in `target/1` from the node(s) in `root/1`, following directed links `link/2`: every routed node other than a root has exactly one incoming route. The tree is not required to be minimal: combine with [`@dumbo/minimize selected`](optimization.md#dumbominimize-selected) (e.g. on the routed links) for a minimum Steiner arborescence. For undirected graphs, give links in both directions.

| | predicate | |
|---|---|---|
| input | `link(From,To)` | directed edges |
| input | `root/1` | the source(s) |
| input | `target/1` | the nodes to reach |
| output | `route(From,To)` | the guessed links |

Size: about 200 elements; beyond that, solving is what takes too long.

```prolog
cable(s,a).
cable(a,b).
cable(a,c).
cable(s,c).
sender(s).
receiver(b).
receiver(c).
:- used(s,c).
__apply_template__("@dumbo/routing tree to targets", (link, cable), (root, sender), (target, receiver), (route, used)).
__expect_model__(used(s,a), used(a,b), used(a,c)).
```

<details><summary>More cases</summary>

```prolog
cable(s,a).
cable(b,a).
sender(s).
receiver(b).
__apply_template__("@dumbo/routing tree to targets", (link, cable), (root, sender), (target, receiver), (route, used)).
__expect__(unsat).
```

</details>

### `@dumbo/reachable nodes per scenario`

Compute, for every scenario, the nodes reached (`reach(Scenario,Node)`) from its start nodes (`start(Scenario,Node)`) following `link/2` without entering the nodes blocked in that scenario (`blocked(Scenario,Node)`). Typical uses: what still works when a component fails, reachability for each agent or commodity.

| | predicate | |
|---|---|---|
| input | `start(Scenario,Node)` |  |
| input | `link(From,To)` | directed edges |
| input (optional) | `blocked(Scenario,Node)` | that cannot be entered, not even as a start node |
| output | `reach(Scenario,Node)` |  |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
origin(s1,t).
origin(s2,t).
channel(t,a).
channel(a,b).
failed(s1,a).
__apply_template__("@dumbo/reachable nodes per scenario", (start, origin), (link, channel), (blocked, failed), (reach, supplied)).
__expect_model__(supplied(s1,t), supplied(s2,t), supplied(s2,a), supplied(s2,b)).
```

<details><summary>More cases</summary>

Cycle and two start nodes:

```prolog
origin(s1,a).
origin(s1,c).
channel(a,b).
channel(b,a).
channel(b,d).
failed(s1,d).
__apply_template__("@dumbo/reachable nodes per scenario", (start, origin), (link, channel), (blocked, failed), (reach, supplied)).
__expect_model__(supplied(s1,a), supplied(s1,b), supplied(s1,c)).
```

</details>

### `@dumbo/edge crossings between layers`

Compute the crossings (`crossing(X1,Y1,X2,Y2)`) of the links `link/2` drawn between layers (`in_layer(Node,Layer)`) when nodes are placed at `position(Node,P)` in their layer: two links between the same two layers cross if their endpoints are in opposite orders. Each crossing is reported once, with X1 before X2. Typical use: layered graph drawing, minimizing crossings with [`@dumbo/minimize selected`](optimization.md#dumbominimize-selected) and positions from [`@dumbo/guess permutation per group`](ordering.md#dumboguess-permutation-per-group).

| | predicate | |
|---|---|---|
| input | `link(X,Y)` | links between nodes of two layers |
| input | `in_layer(Node,Layer)` |  |
| input | `position(Node,Position)` | Position in the layer of Node |
| output | `crossing(X1,Y1,X2,Y2)` | for crossing links X1-Y1 and X2-Y2 |

Size: about 2000 elements; beyond that, grounding is what takes too long.

```prolog
edge(a,x).
edge(b,y).
layer(a,1).
layer(b,1).
layer(x,2).
layer(y,2).
pos(a,1).
pos(b,2).
pos(x,2).
pos(y,1).
__apply_template__("@dumbo/edge crossings between layers", (link, edge), (in_layer, layer), (position, pos), (crossing, cross)).
__expect_model__(cross(a,x,b,y)).
```

<details><summary>More cases</summary>

```prolog
edge(a,x).
edge(b,y).
layer(a,1).
layer(b,1).
layer(x,2).
layer(y,2).
pos(a,1).
pos(b,2).
pos(x,1).
pos(y,2).
__apply_template__("@dumbo/edge crossings between layers", (link, edge), (in_layer, layer), (position, pos), (crossing, cross)).
__project__(cross).
__expect_model__.
```

</details>

### `@dumbo/stable matching`

Guess a stable matching (`match(Left,Right)`) between the elements ranked in `left_pref(Left,Right,Score)` and `right_pref(Right,Left,Score)` (higher score = more preferred; pairs must be ranked by both sides). Every left element is matched to a distinct right element, and no unmatched pair prefers each other to their partners. With `strong/0` true, a pair also blocks when the right element is indifferent (strong stability).

| | predicate | |
|---|---|---|
| input | `left_pref(Left,Right,Score)` |  |
| input | `right_pref(Right,Left,Score)` |  |
| input (optional) | `strong/0` | require strong stability |
| output | `match(Left,Right)` |  |

Size: about 100 elements; beyond that, solving is what takes too long.

```prolog
student_likes(ann,s1,2).
student_likes(ann,s2,1).
student_likes(bob,s1,2).
student_likes(bob,s2,1).
school_likes(s1,ann,1).
school_likes(s1,bob,2).
school_likes(s2,ann,2).
school_likes(s2,bob,1).
__apply_template__("@dumbo/stable matching", (left_pref, student_likes), (right_pref, school_likes), (match, admitted)).
__expect_model__(admitted(bob,s1), admitted(ann,s2)).
```

<details><summary>More cases</summary>

```prolog
student_likes(ann,s1,2).
student_likes(ann,s2,1).
student_likes(bob,s1,2).
student_likes(bob,s2,1).
school_likes(s1,ann,1).
school_likes(s1,bob,1).
school_likes(s2,ann,1).
school_likes(s2,bob,1).
strong.
__apply_template__("@dumbo/stable matching", (left_pref, student_likes), (right_pref, school_likes), (match, admitted)).
__expect__(unsat).
```

A free right element blocks:

```prolog
left_pref(a,x,2).
left_pref(a,y,1).
right_pref(x,a,1).
right_pref(y,a,1).
__apply_template__("@dumbo/stable matching").
__expect_model__(match(a,x)).
```

</details>

### `@dumbo/guess non-branching links`

Guess links (`next/2`) among the directed links `link/2` between the nodes in `node/1`, with at most one link leaving and at most one entering each node: paths and cycles that never branch (self-loops excluded). Typical uses: chains of tasks, partial tours; with [`@dumbo/unique start node`](graphs.md#dumbounique-start-node) and [`@dumbo/reachable nodes`](graphs.md#dumboreachable-nodes), one path. Unlike [`@dumbo/degree-constrained subgraph`](graphs.md#dumbodegree-constrained-subgraph), links are directed and in and out are counted apart.

| | predicate | |
|---|---|---|
| input | `node/1` | the nodes |
| input | `link(From,To)` |  |
| output | `next(From,To)` | the chosen links |

Size: at least 4000 elements (the largest input tried).

```prolog
n(1).
n(2).
n(3).
l(1,2).
l(1,3).
__apply_template__("@dumbo/guess non-branching links", (node, n), (link, l), (next, go)).
__project__(go).
__expect_models__(3).
__expect_no_answer_set__(go(1,2), go(1,3)).
```

<details><summary>More cases</summary>

A chain of three:

```prolog
n(1).
n(2).
n(3).
l(1,2).
l(2,3).
__apply_template__("@dumbo/guess non-branching links", (node, n), (link, l), (next, go)).
__project__(go).
__expect_models__(4).
__expect_answer_set__(go(1,2), go(2,3)).
```

Cycles are allowed, self-loops are not:

```prolog
n(1).
n(2).
l(1,2).
l(2,1).
l(1,1).
__apply_template__("@dumbo/guess non-branching links", (node, n), (link, l), (next, go)).
__project__(go).
__expect_models__(4).
__expect_answer_set__(go(1,2), go(2,1)).
__expect_false__(go(1,1)).
```

</details>
