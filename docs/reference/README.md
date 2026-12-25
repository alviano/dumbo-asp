<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Reference of the core templates

200 templates in 13 topics. Each entry has what the template reads (input) and defines (output), and an example that is run as a test. New to templates? Start from the [guides](../README.md#guides).

**Reading an example.** Facts and rules are the program that uses the template; `__apply_template__` maps each predicate of the template to one of the program; the `__expect...__` facts say what the result is: `__expect_model__(p(a))` that the answer set is `p(a)`, `__expect__(unsat)` that there is none ([all of them](../../README.md#tests)).

**Size** is the largest input solved within 10 seconds and 4 GB on one machine, among generated inputs of 10 to 4000 elements (cells, for grids), with the template alone in the program. Take it as an order of magnitude: other inputs, and the rest of a program, can be easier or harder.

## [Graphs](graphs.md)

- [`@dumbo/undirected edges`](graphs.md#dumboundirected-edges): Normalize the links of an undirected graph given in either or both directions (`link/2`): each edge is reported once as `edge(X,Y)` with X < Y.
- [`@dumbo/reachable nodes`](graphs.md#dumboreachable-nodes): Compute the nodes reached from the node(s) in `start/1`.
- [`@dumbo/unique start node`](graphs.md#dumbounique-start-node): Compute the node (`first/1`) among `node/1` that no chosen link (`next/2`) enters, and require a unique such node: every other node is entered by a chosen…
- [`@dumbo/connected graph`](graphs.md#dumboconnected-graph): Require every node in `node/1` to be reachable from the smallest node via directed links `link/2`.
- [`@dumbo/connected undirected graph`](graphs.md#dumboconnected-undirected-graph): Require the undirected graph `node/1`, `link/2` to be connected (links in any direction).
- [`@dumbo/spanning tree of undirected graph`](graphs.md#dumbospanning-tree-of-undirected-graph): Guess a spanning tree of the undirected graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/all simple directed paths and their length`](graphs.md#dumboall-simple-directed-paths-and-their-length): Compute all simple paths (no repeating nodes), and their length, of the directed graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/all simple directed paths`](graphs.md#dumboall-simple-directed-paths): Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/all simple directed paths of given length`](graphs.md#dumboall-simple-directed-paths-of-given-length): Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/cycle detection`](graphs.md#dumbocycle-detection): Detect cycles in the graph encoded by predicate `link/2`.
- [`@dumbo/strongly connected components`](graphs.md#dumbostrongly-connected-components): Compute the strongly connected components (SCCs) of the graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/condensation graph`](graphs.md#dumbocondensation-graph): Compute the condensation graph of the graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/hamiltonian cycle`](graphs.md#dumbohamiltonian-cycle): Guess a Hamiltonian cycle (in `cycle/2`) of the directed graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/hamiltonian path`](graphs.md#dumbohamiltonian-path): Guess a Hamiltonian path (in `path/2`) of the directed graph encoded by predicates `node/1` and `link/2`.
- [`@dumbo/graph coloring`](graphs.md#dumbograph-coloring): Guess a coloring (`assign/2`) of the nodes in `node/1` with colors in `color/1` such that linked nodes (`link/2`) have different colors.
- [`@dumbo/independent set`](graphs.md#dumboindependent-set): Require the nodes in `selected/1` to form an independent set of the graph encoded by `link/2`: no two selected nodes are linked. `selected/1` is usually…
- [`@dumbo/clique`](graphs.md#dumboclique): Require the nodes in `selected/1` to form a clique of the graph encoded by `link/2`: every two distinct selected nodes are linked (in some direction).…
- [`@dumbo/vertex cover`](graphs.md#dumbovertex-cover): Require the nodes in `selected/1` to form a vertex cover of the graph encoded by `link/2`: every link has a selected endpoint. `selected/1` is usually…
- [`@dumbo/dominating set`](graphs.md#dumbodominating-set): Require the nodes in `selected/1` to form a dominating set of the graph `node/1`, `link/2`: every node is selected or linked (in some direction) to a selected…
- [`@dumbo/perfect matching`](graphs.md#dumboperfect-matching): Guess a perfect matching (in `matching/2`) of the undirected graph `node/1`, `link/2`: a set of links such that every node is in exactly one of them.
- [`@dumbo/bipartite graph`](graphs.md#dumbobipartite-graph): Require the graph encoded by `node/1` and `link/2` to be bipartite, guessing the nodes of one part in `part/1` (the other part is the remaining nodes).
- [`@dumbo/node degrees`](graphs.md#dumbonode-degrees): Compute the in-degree (`in_degree/2`) and out-degree (`out_degree/2`) of every node in `node/1` for the directed graph `link/2`; nodes without links have…
- [`@dumbo/shortest distance`](graphs.md#dumboshortest-distance): Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following `link/2`.
- [`@dumbo/weighted shortest distance`](graphs.md#dumboweighted-shortest-distance): Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following weighted links `link/3`.
- [`@dumbo/acyclic graph`](graphs.md#dumboacyclic-graph): Require the directed graph encoded by `link/2` to have no cycles; `link/2` can be guessed (e.g. to guess a DAG or a precedence order).
- [`@dumbo/undirected forest`](graphs.md#dumboundirected-forest): Require the undirected graph `edge/2` to have no cycle (a forest); `edge/2` can be guessed.
- [`@dumbo/tree centroids`](graphs.md#dumbotree-centroids): Compute, for each node of the tree `node/1`, `link/2`, the size of the largest piece left when the node is removed (`largest_piece(Node,Size)`), and the…
- [`@dumbo/topological levels`](graphs.md#dumbotopological-levels): Compute the level (`level/2`) of every node of the directed acyclic graph `node/1`, `link/2`: the number of links of the longest path reaching the node.
- [`@dumbo/rooted spanning tree`](graphs.md#dumborooted-spanning-tree): Guess a spanning tree of the directed graph `node/1`, `link/2` rooted in the node in `root/1`: every other node gets one parent (`parent(Child,Parent)` with…
- [`@dumbo/guess path between two nodes`](graphs.md#dumboguess-path-between-two-nodes): Guess a simple directed path (in `path/2`) from the node in `source/1` to the node in `target/1`, following `link/2`.
- [`@dumbo/eulerian path`](graphs.md#dumboeulerian-path): Require the undirected graph `link/2` to have an Eulerian path (a walk using every link exactly once): all nodes with links are connected, and 0 or 2 of them…
- [`@dumbo/articulation points`](graphs.md#dumboarticulation-points): Compute the articulation points (`articulation/1`) of the undirected graph `link/2`: the nodes whose removal disconnects their connected component.
- [`@dumbo/bridges`](graphs.md#dumbobridges): Compute the bridges (`bridge(X,Y)` with X < Y) of the undirected graph `link/2`: the links whose removal disconnects their endpoints.
- [`@dumbo/path positions`](graphs.md#dumbopath-positions): Number the nodes along a simple path or loop (`path/2`, e.g. guessed by `@dumbo/hamiltonian path` or `@dumbo/single loop in grid`): `position(Node,I)` with…
- [`@dumbo/guess connected subset`](graphs.md#dumboguess-connected-subset): Guess a connected set of nodes (`selected/1`) of the undirected graph `node/1`, `link/2`, containing all nodes in `terminal/1`.
- [`@dumbo/subgraph isomorphism`](graphs.md#dumbosubgraph-isomorphism): Guess an embedding (`map(PatternNode,Node)`, injective) of the directed pattern graph `pattern_node/1`, `pattern_link/2` into the graph `node/1`, `link/2`…
- [`@dumbo/degree-constrained subgraph`](graphs.md#dumbodegree-constrained-subgraph): Guess a set of edges (`subgraph(X,Y)` with X < Y) of the undirected graph `link/2` such that every node with `degree_bounds(Node,Min,Max)` is the endpoint of…
- [`@dumbo/connected per group`](graphs.md#dumboconnected-per-group): Require the nodes of each group (`in_group(Node,Group)`) to be connected using the links (`link/2`, in either direction) between nodes of the same group.
- [`@dumbo/routing tree to targets`](graphs.md#dumborouting-tree-to-targets): Guess links (`route/2`) forming a tree that reaches every node in `target/1` from the node(s) in `root/1`, following directed links `link/2`: every routed…
- [`@dumbo/reachable nodes per scenario`](graphs.md#dumboreachable-nodes-per-scenario): Compute, for every scenario, the nodes reached (`reach(Scenario,Node)`) from its start nodes (`start(Scenario,Node)`) following `link/2` without entering the…
- [`@dumbo/edge crossings between layers`](graphs.md#dumboedge-crossings-between-layers): Compute the crossings (`crossing(X1,Y1,X2,Y2)`) of the links `link/2` drawn between layers (`in_layer(Node,Layer)`) when nodes are placed at…
- [`@dumbo/stable matching`](graphs.md#dumbostable-matching): Guess a stable matching (`match(Left,Right)`) between the elements ranked in `left_pref(Left,Right,Score)` and `right_pref(Right,Left,Score)` (higher score =…
- [`@dumbo/guess non-branching links`](graphs.md#dumboguess-non-branching-links): Guess links (`next/2`) among the directed links `link/2` between the nodes in `node/1`, with at most one link leaving and at most one entering each node…

## [Closures](closures.md)

- [`@dumbo/key on first argument (arity N)`](closures.md#dumbokey-on-first-argument-arity-n): Require the first argument of `predicate/N` to be a key (N = 2..9): no two instances share it, as in a database primary key.
- [`@dumbo/reflexive closure`](closures.md#dumboreflexive-closure): Compute the reflexive closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.
- [`@dumbo/symmetric closure`](closures.md#dumbosymmetric-closure): Compute the symmetric closure (in `closure/2`) of the relation encoded by predicate `relation/2`.
- [`@dumbo/transitive closure`](closures.md#dumbotransitive-closure): Compute the transitive closure (in `closure/2`) of the relation encoded by predicate `relation/2`.
- [`@dumbo/antisymmetric part`](closures.md#dumboantisymmetric-part): Remove X-Y if Y-X is also in the relation encoded by predicate `relation/2` (loops X-X are kept).
- [`@dumbo/equivalence closure`](closures.md#dumboequivalence-closure): Compute the equivalence closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.
- [`@dumbo/inverse relation`](closures.md#dumboinverse-relation): Compute the inverse relation (in `inverse/2`) of the relation encoded by predicate `relation/2`.
- [`@dumbo/relation composition`](closures.md#dumborelation-composition): Compute the relation composition (in `composed/2`) of the relation encoded by predicate `relation/2`.
- [`@dumbo/relation is a function`](closures.md#dumborelation-is-a-function): Require `relation/2` to be a total function from `domain/1`: every element of the domain is mapped to exactly one value.
- [`@dumbo/relation is injective`](closures.md#dumborelation-is-injective): Require `relation/2` to be injective: no two different elements are related to the same value.
- [`@dumbo/relation is surjective`](closures.md#dumborelation-is-surjective): Require `relation/2` to be surjective onto `codomain/1`: every element of the codomain is the value of some element.
- [`@dumbo/relation is a partial order`](closures.md#dumborelation-is-a-partial-order): Require `relation/2` to be a partial order on `element/1`: reflexive, antisymmetric and transitive.
- [`@dumbo/relation is a total order`](closures.md#dumborelation-is-a-total-order): Require `relation/2` to be a total order on `element/1`: a partial order in which every two elements are comparable.
- [`@dumbo/transitive reduction`](closures.md#dumbotransitive-reduction): Compute the transitive reduction (in `reduction/2`) of the acyclic relation `relation/2`: the links X-Y not implied by longer chains (the Hasse diagram of an…
- [`@dumbo/guess total function`](closures.md#dumboguess-total-function): Guess a total function (`function/2`) from `domain/1` to `codomain/1`: every element of the domain is mapped to exactly one value.
- [`@dumbo/guess one-to-one assignment`](closures.md#dumboguess-one-to-one-assignment): Guess an assignment (`assign(Left,Right)`) of every element of `left/1` to a distinct element of `right/1`, using only the pairs in `allowed/2`.

## [Sets and counting](sets-and-counting.md)

- [`@dumbo/subsets`](sets-and-counting.md#dumbosubsets): Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in subset relationship.
- [`@dumbo/supersets`](sets-and-counting.md#dumbosupersets): Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in superset relationship.
- [`@dumbo/strict subsets`](sets-and-counting.md#dumbostrict-subsets): Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict subset relationship.
- [`@dumbo/strict supersets`](sets-and-counting.md#dumbostrict-supersets): Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict superset relationship.
- [`@dumbo/equal sets`](sets-and-counting.md#dumboequal-sets): Add to `equals/2` the pairs of sets (encoded by `set/1` and `in_set/2`) with the same elements.
- [`@dumbo/discard duplicate sets`](sets-and-counting.md#dumbodiscard-duplicate-sets): Add to `unique/1` one set (encoded by `set/1` and `in_set/2`) for each group of sets with the same elements, namely the one with the largest ID (according to…
- [`@dumbo/exactly one per group`](sets-and-counting.md#dumboexactly-one-per-group): Require that every group in `group/1` contains exactly one selected element (`selected/1`), where `in_group/2` gives the elements of each group.
- [`@dumbo/at most one per group`](sets-and-counting.md#dumboat-most-one-per-group): Require that every group (given by `in_group/2`) contains at most one selected element (`selected/1`).
- [`@dumbo/set union`](sets-and-counting.md#dumboset-union): Compute the union (`in_union/3`) of every pair of sets encoded by `set/1` and `in_set/2`.
- [`@dumbo/set intersection`](sets-and-counting.md#dumboset-intersection): Compute the intersection (`in_intersection/3`) of every pair of sets encoded by `set/1` and `in_set/2`.
- [`@dumbo/set difference`](sets-and-counting.md#dumboset-difference): Compute the difference (`in_difference/3`) of every pair of sets encoded by `set/1` and `in_set/2`.
- [`@dumbo/set cardinality`](sets-and-counting.md#dumboset-cardinality): Compute the number of elements (`cardinality/2`) of every set encoded by `set/1` and `in_set/2`; empty sets have cardinality 0.
- [`@dumbo/disjoint sets`](sets-and-counting.md#dumbodisjoint-sets): Add to `disjoint/2` the pairs of distinct sets (encoded by `set/1` and `in_set/2`) without common elements.
- [`@dumbo/exact cover`](sets-and-counting.md#dumboexact-cover): Require the sets in `selected/1` to form an exact cover of `element/1`: every element belongs to exactly one selected set (`in_set/2`). `selected/1` is…
- [`@dumbo/set cover`](sets-and-counting.md#dumboset-cover): Require the sets in `selected/1` to cover `element/1`: every element belongs to at least one selected set (`in_set/2`). `selected/1` is usually guessed…
- [`@dumbo/exactly k per group`](sets-and-counting.md#dumboexactly-k-per-group): Require that every group with a quota (`quota(Group,K)`) contains exactly K selected elements (`selected/1`), where `in_group/2` gives the elements of each…
- [`@dumbo/at least k per group`](sets-and-counting.md#dumboat-least-k-per-group): Require that every group with a quota (`quota(Group,K)`) contains at least K selected elements (`selected/1`), where `in_group/2` gives the elements of each…
- [`@dumbo/at most k per group`](sets-and-counting.md#dumboat-most-k-per-group): Require that every group with a quota (`quota(Group,K)`) contains at most K selected elements (`selected/1`), where `in_group/2` gives the elements of each…
- [`@dumbo/count per group`](sets-and-counting.md#dumbocount-per-group): Count (`count/2`) the elements of each group, where `in_group/2` gives the elements of each group.
- [`@dumbo/sum per group`](sets-and-counting.md#dumbosum-per-group): Sum (`sum/2`) the weights (`weight/2`) of the elements of each group, where `in_group/2` gives the elements of each group.
- [`@dumbo/min and max per group`](sets-and-counting.md#dumbomin-and-max-per-group): Compute the minimum (`min/2`) and maximum (`max/2`) value (`value/2`) of the elements of each group, where `in_group/2` gives the elements of each group.
- [`@dumbo/argmax per group`](sets-and-counting.md#dumboargmax-per-group): Add to `argmax/2` the elements with the largest value (`value/2`) in each group, where `in_group/2` gives the elements of each group.
- [`@dumbo/capacity per group`](sets-and-counting.md#dumbocapacity-per-group): Require that the weights (`weight/2`) of the elements of each group with a capacity (`capacity(Group,C)`) sum to at most C, where `in_group/2` gives the…
- [`@dumbo/guess subset`](sets-and-counting.md#dumboguess-subset): Guess a subset (`selected/1`) of the elements in `element/1`, optionally with at least `min_size/1` and at most `max_size/1` elements.
- [`@dumbo/subset sum`](sets-and-counting.md#dumbosubset-sum): Guess a subset (`selected/1`) of the elements with a value (`value(Element,V)`) whose values sum to `target/1`.
- [`@dumbo/all different per group`](sets-and-counting.md#dumboall-different-per-group): Require the elements of each group (`in_group/2`) to have pairwise different values (`assign(Element,Value)`).
- [`@dumbo/sum per group equals target`](sets-and-counting.md#dumbosum-per-group-equals-target): Require the values (`assign(Element,Value)`) of the elements of each group with a target (`target(Group,Sum)`) to sum to Sum, where `in_group/2` gives the…
- [`@dumbo/all equal per group`](sets-and-counting.md#dumboall-equal-per-group): Require the elements of each group (`in_group/2`) to have the same value (`assign(Element,Value)`).
- [`@dumbo/hitting set`](sets-and-counting.md#dumbohitting-set): Require the elements in `selected/1` to hit every set of `in_set(Element,Set)`: each set has at least one selected element. `selected/1` is usually guessed…
- [`@dumbo/set packing`](sets-and-counting.md#dumboset-packing): Require the sets in `selected/1` to be pairwise disjoint: no element (`in_set(Element,Set)`) belongs to two selected sets. `selected/1` is usually guessed…
- [`@dumbo/guess partition`](sets-and-counting.md#dumboguess-partition): Guess a partition of the elements in `element/1` into at most `max_groups/1` groups, numbered from 1: `in_group(Element,Group)`.

## [Grids](grids.md)

- [`@dumbo/generate grid`](grids.md#dumbogenerate-grid): Generate `grid/2`, `row/1` and `col/1` from `rows/1` and `cols/1`.
- [`@dumbo/guess grid values`](grids.md#dumboguess-grid-values): Guess an assignment (`assign/2`) of values (`value/1`) for cells of a grid (`grid/2`).
- [`@dumbo/enforce clues in assign`](grids.md#dumboenforce-clues-in-assign): Verify that the given clues (`clue/2`) are assigned (`assign/2`) correctly.
- [`@dumbo/transpose grid`](grids.md#dumbotranspose-grid): Exchange row and column: `assign((R,C),V)` gives `transposed((C,R),V)`.
- [`@dumbo/cells between in line`](grids.md#dumbocells-between-in-line): Compute the cells strictly between the two cells of each `pair/2` in the same row or column.
- [`@dumbo/runs in line`](grids.md#dumboruns-in-line): Compute the runs (maximal blocks of consecutive positions) of `on(Line,Pos)` as `run(Line,Index,Start,Length)`.
- [`@dumbo/connected grid cells`](grids.md#dumboconnected-grid-cells): Require the cells in `cell/2` to form one region of orthogonally adjacent cells.
- [`@dumbo/grid moves by offsets`](grids.md#dumbogrid-moves-by-offsets): Compute the moves (`move(R1,C1,R2,C2)`) between cells of `grid/2` obtained by adding an offset `offset(DR,DC)`.
- [`@dumbo/adjacent grid cells`](grids.md#dumboadjacent-grid-cells): Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the grid `grid/2`.
- [`@dumbo/king adjacent grid cells`](grids.md#dumboking-adjacent-grid-cells): Compute the cells touching each other orthogonally or diagonally (`adjacent(R1,C1,R2,C2)`, in both orders) in the grid `grid/2`.
- [`@dumbo/cells enclosed in grid`](grids.md#dumbocells-enclosed-in-grid): Split the open cells of the grid `grid/2` (those not in `barrier/2`) into the cells connected to the border of the grid through orthogonally adjacent open…
- [`@dumbo/no adjacent grid cells`](grids.md#dumbono-adjacent-grid-cells): Forbid two orthogonally adjacent cells both in `cell/2`.
- [`@dumbo/no 2x2 block`](grids.md#dumbono-2x2-block): Forbid 2x2 blocks of cells all in `cell/2`.
- [`@dumbo/rectangular regions of grid cells`](grids.md#dumborectangular-regions-of-grid-cells): Require every region of the cells in `cell/2` (a maximal set of orthogonally adjacent cells) to be a filled rectangle. `cell/2` can be guessed.
- [`@dumbo/neighbor count in grid`](grids.md#dumboneighbor-count-in-grid): Count (`count/3`) for every cell of `grid/2` the cells in `on/2` among its 8 neighbours (king moves).
- [`@dumbo/line of sight in grid`](grids.md#dumboline-of-sight-in-grid): Compute the cells visible from each cell of `grid/2` along rows and columns (`visible(R1,C1,R2,C2)`): visibility stops at the cells in `blocker/2`.
- [`@dumbo/regions of grid cells`](grids.md#dumboregions-of-grid-cells): Compute the regions (maximal sets of orthogonally adjacent cells) of the cells in `cell/2`: `region(R,C,Id)` gives the region of each cell, identified by its…
- [`@dumbo/lines of grid`](grids.md#dumbolines-of-grid): Compute the rows and columns of the grid `grid/2` as lines: `line(Line,Pos,Row,Col)` with `Line = (row,Row)` and `Pos = Col`, or `Line = (col,Col)` and `Pos =…
- [`@dumbo/single loop in grid`](grids.md#dumbosingle-loop-in-grid): Guess a single closed loop through orthogonally adjacent cells of `cell/2`: `loop(R1,C1,R2,C2)` with (R1,C1) < (R2,C2) for each step, and `on_loop/2` for the…
- [`@dumbo/visible count along line`](grids.md#dumbovisible-count-along-line): Count (`visible_count(Line,N)`) the positions of each line seen from its start: a position with `value(Line,Pos,V)` is seen if all earlier positions have…
- [`@dumbo/polyomino placement`](grids.md#dumbopolyomino-placement): Place every shape on the grid `grid/2`, each exactly once and without overlaps: `shape(Shape,DR,DC)` gives the cells of a shape as offsets, and the shape can…
- [`@dumbo/toroidal adjacent grid cells`](grids.md#dumbotoroidal-adjacent-grid-cells): Compute the orthogonally adjacent cells (`adjacent(R1,C1,R2,C2)`, in both orders) of the rectangular grid `grid/2` seen as a torus: the last row is adjacent…
- [`@dumbo/sliding moves in grid`](grids.md#dumbosliding-moves-in-grid): Compute where a piece sliding from each free cell of `grid/2` in each of the 4 directions stops: `slide(R1,C1,DR,DC,R2,C2)`, with (DR,DC) one of (0,1)…

## [Latin squares](latin-squares.md)

- [`@dumbo/Latin Square`](latin-squares.md#dumbolatin-square): Guess a Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.
- [`@dumbo/Sudoku`](latin-squares.md#dumbosudoku): Guess a Sudoku solution of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.
- [`@dumbo/Diagonal Latin Square`](latin-squares.md#dumbodiagonal-latin-square): Guess a Diagonal Latin Square of size given by `size/1`, using values from `value/1` and satisfying the clues in `clue/2`.
- [`@dumbo/Graeco-Latin squares`](latin-squares.md#dumbograeco-latin-squares): Guess two Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`.
- [`@dumbo/Diagonal Graeco-Latin squares`](latin-squares.md#dumbodiagonal-graeco-latin-squares): Guess two Diagonal Latin Squares of size given by `size/1`, using values from `value/1` and `value'/1`, and satisfying the clues in `clue/2` and `clue'/2`.

## [Ordering](ordering.md)

- [`@dumbo/successor in natural order`](ordering.md#dumbosuccessor-in-natural-order): Compute the successor relation (`next/2`) of the elements in `element/1` according to natural order, together with `first/1` and `last/1`.
- [`@dumbo/rank in natural order`](ordering.md#dumborank-in-natural-order): Compute the position (`rank/2`, from 1) of each element in `element/1` according to natural order.
- [`@dumbo/guess permutation`](ordering.md#dumboguess-permutation): Guess a bijection (`position/2`) between the elements in `element/1` and the positions 1..N, where N is the number of elements.
- [`@dumbo/at most k in sliding window`](ordering.md#dumboat-most-k-in-sliding-window): Require every window of `window/1` consecutive positions of each sequence to contain at most `max_in_window/1` positions in `on(Sequence,Pos)`.
- [`@dumbo/value changes along sequence`](ordering.md#dumbovalue-changes-along-sequence): Compute the positions where the value of a sequence differs from the previous position (`change(Sequence,Pos)`), and their number (`changes(Sequence,N)`).…
- [`@dumbo/running total along sequence`](ordering.md#dumborunning-total-along-sequence): Compute the running total of each sequence: `total(Sequence,Stage,Sum)` is the sum of the values (`value(Sequence,Stage,V)`) at the stages up to Stage.
- [`@dumbo/successor in natural order per group`](ordering.md#dumbosuccessor-in-natural-order-per-group): Compute, within each group, the successor relation (`next(Group,X,Y)`) of its elements (`in_group(Element,Group)`) according to natural order, together with…
- [`@dumbo/guess increasing mapping`](ordering.md#dumboguess-increasing-mapping): Guess an order-preserving injective mapping (`map(S,T)`) of the elements of `source/1` into `target/1`: if S1 < S2 then their images satisfy T1 < T2 (natural…
- [`@dumbo/guess permutation per group`](ordering.md#dumboguess-permutation-per-group): Guess, for each group, a bijection (`position(Element,P)`) between its elements (`in_group(Element,Group)`) and the positions 1..N, where N is the size of the…
- [`@dumbo/precedences in positions`](ordering.md#dumboprecedences-in-positions): Require every `before(X,Y)` to put X at an earlier position than Y, given the positions `position(Element,P)`.
- [`@dumbo/guess permutation respecting precedences`](ordering.md#dumboguess-permutation-respecting-precedences): Guess an order of the elements in `element/1` as positions 1..N (`position/2`) such that X comes before Y for every `before(X,Y)` (a linear extension)…

## [Scheduling](scheduling.md)

- [`@dumbo/guess start times`](scheduling.md#dumboguess-start-times): Guess a start time (`start/2`) in `time/1` for every task in `task/1`.
- [`@dumbo/no overlapping tasks`](scheduling.md#dumbono-overlapping-tasks): Require tasks using the same resource (`uses/2`) not to overlap in time: task T runs from `start(T,S)` to S + `duration(T,D)` (excluded).
- [`@dumbo/task precedences`](scheduling.md#dumbotask-precedences): Require every task T2 with `before(T1,T2)` to start after T1 ends: `start(T2,S2)` with S2 >= S1 + `duration(T1,D1)`.
- [`@dumbo/resource usage over time`](scheduling.md#dumboresource-usage-over-time): Compute, for every resource and time in `time/1`, the total demand (`usage(Resource,Time,Amount)`) of the tasks running at that time: task T uses…
- [`@dumbo/task end times`](scheduling.md#dumbotask-end-times): Compute the end time (`end(Task,S+D)`) of every task from `start(Task,S)` and `duration(Task,D)`; combine with `@dumbo/minimize the maximum` to minimize the…
- [`@dumbo/time windows`](scheduling.md#dumbotime-windows): Require every task to start no earlier than its release time (`release(Task,R)`) and to end no later than its deadline (`deadline(Task,D)`); tasks without one…
- [`@dumbo/task lateness`](scheduling.md#dumbotask-lateness): Compute the lateness (`lateness(Task,L)`, 0 if on time) of every task with a due date (`due(Task,D)`), and the late tasks (`late/1`).
- [`@dumbo/tasks end by the horizon`](scheduling.md#dumbotasks-end-by-the-horizon): Require every task to end by the horizon: a task T with `start(T,S)` and `duration(T,D)` occupies the time steps S..S+D-1, and the last of them must be at…
- [`@dumbo/dl task times`](scheduling.md#dumbodl-task-times): Difference logic (clingo-dl): integer start and end times of the tasks in `task/1`, as the theory variables `start(Task)` and `end(Task)`, with start >= 0 and…
- [`@dumbo/dl task precedences`](scheduling.md#dumbodl-task-precedences): Difference logic (clingo-dl): every task T2 with `before(T1,T2)` starts after T1 ends, `end(T1) <= start(T2)`, on the theory variables of `@dumbo/dl task…
- [`@dumbo/dl no overlapping tasks`](scheduling.md#dumbodl-no-overlapping-tasks): Difference logic (clingo-dl): tasks using the same resource (`uses(Task,Resource)`) do not overlap, on the theory variables of `@dumbo/dl task times`; the…
- [`@dumbo/dl makespan within bound`](scheduling.md#dumbodl-makespan-within-bound): Difference logic (clingo-dl): every task in `task/1` ends by the bound in `bound/1`, `end(Task) <= Bound`, on the theory variables of `@dumbo/dl task times`.

## [Planning](planning.md)

- [`@dumbo/inertia`](planning.md#dumboinertia): Frame axiom for planning: a fluent holding at time T keeps holding at T+1 unless it is terminated at T+1.
- [`@dumbo/one action per step`](planning.md#dumboone-action-per-step): Guess exactly one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`.
- [`@dumbo/action preconditions`](planning.md#dumboaction-preconditions): Require that an action occurring at T (`occurs(Action,T)`) has all its preconditions (`precondition(Action,Fluent)`) true at T-1 (`holds(Fluent,T-1)`).
- [`@dumbo/goal at horizon`](planning.md#dumbogoal-at-horizon): Require every fluent in `goal/1` to hold (`holds(Fluent,T)`) at the last time step of `time/1`.
- [`@dumbo/fluent always holds`](planning.md#dumbofluent-always-holds): Require every fluent in `always/1` to hold (`holds(Fluent,T)`) at every time step of `time/1` (an invariant or safety condition).
- [`@dumbo/fluent eventually holds`](planning.md#dumbofluent-eventually-holds): Require every fluent in `eventually/1` to hold (`holds(Fluent,T)`) at some time step of `time/1`.
- [`@dumbo/fluent never holds`](planning.md#dumbofluent-never-holds): Require every fluent in `never/1` to be false (no `holds(Fluent,T)`) at every time step of `time/1`.
- [`@dumbo/actions without gaps`](planning.md#dumboactions-without-gaps): Guess at most one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`, with no idle step before an action: plans of any length…
- [`@dumbo/action effects`](planning.md#dumboaction-effects): Effects of actions: an action occurring at T (`occurs(Action,T)`) makes the fluents in `adds(Action,Fluent)` true and those in `deletes(Action,Fluent)` false…
- [`@dumbo/parallel actions`](planning.md#dumboparallel-actions): Guess any set of actions (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`, where conflicting actions never occur together.
- [`@dumbo/minimize plan length`](planning.md#dumbominimize-plan-length): Minimize the last time step with an action (`occurs(Action,T)`), reported in `plan_length/1` (0 for the empty plan).
- [`@dumbo/earliest goal time`](planning.md#dumboearliest-goal-time): Compute the earliest time step (`goal_time/1`) of `time/1` at which every fluent in `goal/1` holds at once (`holds(Fluent,T)`); unsatisfiable when there is…
- [`@dumbo/STRIPS state transition`](planning.md#dumbostrips-state-transition): Compute the fluents that hold at each time step (`holds(Fluent,T)`) of `time/1` from the initial fluents (`init/1`) and the actions that occur…
- [`@dumbo/inertia of multi-valued fluents`](planning.md#dumboinertia-of-multi-valued-fluents): Frame axiom for multi-valued fluents: a fluent keeps its value (`value(Fluent,Value,T)`) from T to T+1 unless it is assigned at T+1…
- [`@dumbo/multi-valued action effects`](planning.md#dumbomulti-valued-action-effects): Effects of actions on multi-valued fluents: an action occurring at T (`occurs(Action,T)`) gives Fluent the Value in `sets(Action,Fluent,Value)` at T.
- [`@dumbo/no repeated state`](planning.md#dumbono-repeated-state): Require the states at different time steps to differ: no two time steps of `time/1` have the same values of the fluents (`value(Fluent,Value,T)`).
- [`@dumbo/incremental inertia`](planning.md#dumboincremental-inertia): Frame axiom for incremental planning (clingo's incmode): `holds(Fluent,0)` for the fluents in `init/1`, and at each step t a fluent holds if it is initiated…
- [`@dumbo/incremental one action per step`](planning.md#dumboincremental-one-action-per-step): Guess exactly one action (`occurs(Action,t)`) among `action/1` at each step t of incremental planning (clingo's incmode).
- [`@dumbo/incremental action effects`](planning.md#dumboincremental-action-effects): Effects of actions at each step t of incremental planning (clingo's incmode): an action occurring at t (`occurs(Action,t)`) makes the fluents in…
- [`@dumbo/incremental action preconditions`](planning.md#dumboincremental-action-preconditions): Require at each step t of incremental planning (clingo's incmode) that an action occurring at t (`occurs(Action,t)`) has all its preconditions…
- [`@dumbo/incremental goal`](planning.md#dumboincremental-goal): Require every fluent in `goal/1` to hold (`holds(Fluent,t)`) at the horizon t of incremental planning (clingo's incmode), the step where the external…
- [`@dumbo/incremental STRIPS state transition`](planning.md#dumboincremental-strips-state-transition): Compute the fluents that hold at each step t of incremental planning (clingo's incmode), `holds(Fluent,t)`, from the initial fluents (`init/1`) and the…
- [`@dumbo/incremental STRIPS planning`](planning.md#dumboincremental-strips-planning): Find a shortest plan by incremental solving (clingo's incmode): one action of `action/1` per step (`occurs(Action,T)`), STRIPS preconditions and effects from…

## [Optimization](optimization.md)

- [`@dumbo/subset-minimal (arity N)`](optimization.md#dumbosubset-minimal-arity-n): Prefer the answer sets whose `predicate/N` atoms are subset-minimal (N = 0..9), with `#heuristic`: in tests with `__preferred__` (or clingo --heuristic=Domain…
- [`@dumbo/minimize selected`](optimization.md#dumbominimize-selected): Minimize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` costs W, any other costs 1.
- [`@dumbo/maximize selected`](optimization.md#dumbomaximize-selected): Maximize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` is worth W, any other is worth 1.
- [`@dumbo/minimize the maximum`](optimization.md#dumbominimize-the-maximum): Minimize the largest value in `value(Element,V)`, reported in `maximum/1`: e.g. the makespan of a schedule (the latest end time) or the bottleneck load.
- [`@dumbo/minimum spanning tree`](optimization.md#dumbominimum-spanning-tree): Guess a spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight.
- [`@dumbo/computed minimum spanning tree`](optimization.md#dumbocomputed-minimum-spanning-tree): Compute one spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight: no guess and no optimization, so it is…
- [`@dumbo/soft exactly k per group`](optimization.md#dumbosoft-exactly-k-per-group): Prefer every group with a quota (`quota(Group,K)`) to contain exactly K selected elements (`selected/1`): each unit of difference costs 1, where `in_group/2`…
- [`@dumbo/minimize chosen option cost`](optimization.md#dumbominimize-chosen-option-cost): Choose exactly one option (`chosen(Group,Option)`) for every group with options (`option(Group,Option,Cost)`), minimizing the sum of the costs of the chosen…
- [`@dumbo/knapsack`](optimization.md#dumboknapsack): Select items (`selected/1`) among those with a `weight(Item,W)`, so that their total weight is at most `capacity/1` and their total `value(Item,V)` is maximal.
- [`@dumbo/bin packing`](optimization.md#dumbobin-packing): Assign every item with a `size(Item,S)` to one of the bins in `bin/1` (`packed(Item,Bin)`), so that the sizes in each bin sum to at most `capacity/1`, using…
- [`@dumbo/traveling salesperson`](optimization.md#dumbotraveling-salesperson): Guess a Hamiltonian cycle (`cycle/2`) of minimal total cost in the directed graph given by `node/1` and `link(From,To,Cost)` (one integer cost per link).
- [`@dumbo/lpx maximize`](optimization.md#dumbolpx-maximize): Linear programming (clingo-lpx): maximize the sum of K*V over `objective(Variable,K)`, on rational variables.

## [Symmetry breaking](symmetry-breaking.md)

- [`@dumbo/value precedence`](symmetry-breaking.md#dumbovalue-precedence): Break the symmetry of interchangeable values: the elements (in natural order) take values (`assign(Element,Value)`) from `value/1` so that each value other…
- [`@dumbo/ordered interchangeable groups`](symmetry-breaking.md#dumboordered-interchangeable-groups): Break the symmetry of interchangeable groups in `group/1`: non-empty groups come first, and they are sorted by their smallest element…
- [`@dumbo/lexicographically ordered rows`](symmetry-breaking.md#dumbolexicographically-ordered-rows): Break the symmetry of interchangeable rows: every row in `row/1` is lexicographically smaller than or equal to the next one (natural order of rows), comparing…

## [Logic and constraints](logic-and-constraints.md)

- [`@dumbo/satisfy clauses`](logic-and-constraints.md#dumbosatisfy-clauses): Guess a truth assignment (`true/1`) satisfying the clauses given by their literals: `positive(Clause,Var)` and `negative(Clause,Var)`.
- [`@dumbo/qualitative constraint network`](logic-and-constraints.md#dumboqualitative-constraint-network): Guess one base relation (`label(X,Y,R)`) for every ordered pair of distinct entities in `entity/1` so that every triple is consistent with the composition…
- [`@dumbo/csp variable domain`](logic-and-constraints.md#dumbocsp-variable-domain): Constraint programming (clingcon): the integer variables in `domain(Variable,Min,Max)` take a value between Min and Max (both included).
- [`@dumbo/csp all different`](logic-and-constraints.md#dumbocsp-all-different): Constraint programming (clingcon): the integer variables of each group (`in_group(Variable,Group)`) take pairwise different values.
- [`@dumbo/csp linear inequalities`](logic-and-constraints.md#dumbocsp-linear-inequalities): Constraint programming (clingcon): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on integer variables.
- [`@dumbo/lpx linear inequalities`](logic-and-constraints.md#dumbolpx-linear-inequalities): Linear programming (clingo-lpx): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on rational variables.

## [Utilities](utilities.md)

- [`@dumbo/exact copy (arity N)`](utilities.md#dumboexact-copy-arity-n): Copy `input/N` into `output/N` (N = 0..9); `__debug__` atoms are derived if `output/N` is also derived outside the template.
- [`@dumbo/collect arguments (arity N)`](utilities.md#dumbocollect-arguments-arity-n): Collect in `output/1` every argument of every `input/N` atom (N = 1..9), for example the nodes of the edges in `link/2`.
- [`@dumbo/collect argument I of N`](utilities.md#dumbocollect-argument-i-of-n): Collect in `output/1` the I-th argument of every `input/N` atom (1 <= I <= N <= 9), for example the sources of the edges in `link/2`.
- [`@dumbo/cartesian product`](utilities.md#dumbocartesian-product): Compute the cartesian product (`product/2`) of the elements in `left/1` and `right/1`.
- [`@dumbo/range from bound`](utilities.md#dumborange-from-bound): Compute the integers from 1 to N (`value/1`) for every N in `bound/1`, e.g. the values of a grid from its size.
- [`@dumbo/default value`](utilities.md#dumbodefault-value): Copy `input/1` into `output/1`, or use the values in `default/1` if `input/1` is empty.
- [`@dumbo/order-encoded integer guess`](utilities.md#dumboorder-encoded-integer-guess): Guess an integer `value(X,V)` in Min..Max for every variable with `range(X,Min,Max)` (none if Min > Max), using the order encoding: `geq(X,V)` holds iff the…

## [Debugging](debugging.md)

- [`@dumbo/fail if debug messages`](debugging.md#dumbofail-if-debug-messages): Make the program inconsistent if some `__debug__/*` atom is derived (arity 0..99).
- [`@dumbo/debug expected exactly one instance (arity N)`](debugging.md#dumbodebug-expected-exactly-one-instance-arity-n): Derive `__debug__` atoms unless `predicate/N` has exactly one instance (N = 1..9).
- [`@dumbo/debug expected some instances (arity N)`](debugging.md#dumbodebug-expected-some-instances-arity-n): Derive `__debug__` atoms if `predicate/N` has no instances (N = 1..9).
- [`@dumbo/init`](debugging.md#dumboinit): Define `__debug_off__` (false unless `@dumbo/debug off` is applied), to avoid clingo warnings about it being undefined in the bodies of rules with…
- [`@dumbo/debug off`](debugging.md#dumbodebug-off): Disable debug messages (e.g. in production): bodies of rules with atomic `__debug__/*` heads are extended with `not __debug_off__`, so that they derive…
- [`@dumbo/debug relation is a function`](debugging.md#dumbodebug-relation-is-a-function): Derive `__debug__` atoms for every element of `domain/1` that is not mapped to exactly one value by `relation/2`.
- [`@dumbo/debug values in domain`](debugging.md#dumbodebug-values-in-domain): Derive `__debug__` atoms for every value of `predicate/1` that is not in `domain/1`.
- [`@dumbo/debug relation within domains`](debugging.md#dumbodebug-relation-within-domains): Derive `__debug__` atoms for every pair of `relation/2` whose first argument is not in `domain/1` or whose second argument is not in `codomain/1`.
