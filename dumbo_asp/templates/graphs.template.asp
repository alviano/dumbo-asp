__template__("@dumbo/reachable nodes").
    __doc__(
        "Compute the nodes reached from the node(s) in `start/1`.",
        "Reached nodes are stored in `reach/1`."
    ).
    __topic__("graphs").
    __input__("start", 1, "the source nodes").
    __input__("link", 2, "directed edges").
    __output__("reach", 1, "nodes reachable from some start node (start nodes included)").
    __example__("__apply_template__(\"@dumbo/reachable nodes\", (start, depot), (link, road), (reach, served)).").
    __test__("depot(a). road(a,b). road(b,c). road(d,a).", "served(a). served(b). served(c).").

    reach(X) :- start(X).
    reach(Y) :- reach(X), link(X,Y).
__end__.

__template__("@dumbo/connected graph").
    __doc__(
        "Require every node in `node/1` to be reachable from the smallest node via directed links `link/2`.",
        "The smallest node is according to natural order.",
        "If `link/2` is symmetric, this is connectivity of the undirected graph (see `@dumbo/connected undirected graph` otherwise); for a directed graph it is weaker than strong connectivity.",
        "Nodes can be tuples, e.g. `node((R,C))` for grid cells."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "directed edges").
    __example__("__apply_template__(\"@dumbo/connected graph\", (node, room), (link, door)).").
    __test__("room(1). room(2). room(3). door(1,2). door(2,3).", "SAT").
    __test__("room(1). room(2). room(3). door(1,2).", "UNSAT").
    __test__("room(1). room(2). room(3). door(1,2). door(1,3).", "SAT").

    __start(X) :- X = #min{Y : node(Y)}.
    __apply_template__("@dumbo/reachable nodes", (start, __start), (reach, __reach)).
    :- node(X), not __reach(X).
__end__.

__template__("@dumbo/connected undirected graph").
    __doc__(
        "Require the undirected graph `node/1`, `link/2` to be connected (links in any direction).",
        "Nodes can be tuples: e.g. for Hashi use `node((R,C))` for islands and `link((R1,C1),(R2,C2))` for bridges.",
        "Each node is trivially connected to itself, so do not require a node to reach itself."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "edges, in either or both directions").
    __example__(
        "isl((R,C)) :- island(R,C,_).",
        "adj((R1,C1),(R2,C2)) :- bridge(R1,C1,R2,C2,_).",
        "__apply_template__(\"@dumbo/connected undirected graph\", (node, isl), (link, adj))."
    ).
    __test__("island(1,1,1). island(1,3,2). island(3,3,1). bridge(1,1,1,3,1). bridge(3,3,1,3,1).", "SAT").
    __test__("island(1,1,1). island(1,3,1). island(3,3,1). bridge(1,1,1,3,1).", "UNSAT").

    __apply_template__("@dumbo/symmetric closure", (relation, link), (closure, __link)).
    __apply_template__("@dumbo/connected graph", (link, __link)).
__end__.

__template__("@dumbo/spanning tree of undirected graph").
    __doc__(
        "Guess a spanning tree of the undirected graph encoded by predicates `node/1` and `link/2`.",
        "The spanning tree is encoded by predicate `tree/2."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "edges; only links X-Y with X < Y are used, so give them in that direction or in both").
    __output__("tree", 2, "guessed edges X-Y (X < Y) of a spanning tree").
    __example__("__apply_template__(\"@dumbo/spanning tree of undirected graph\", (node, city), (link, road), (tree, built)).").
    __test__("city(1). city(2). city(3). road(1,2). road(2,3).", "built(1,2). built(2,3).").

    {tree(X,Y) : link(X,Y), X < Y} = C - 1 :- C = #count{X : node(X)}.
    __apply_template__("@dumbo/symmetric closure", (relation, tree), (closure, __tree)).
    __apply_template__("@dumbo/connected graph", (link, __tree)).
__end__.

__template__("@dumbo/all simple directed paths and their length").
    __doc__(
        "Compute all simple paths (no repeating nodes), and their length, of the directed graph encoded by predicates `node/1` and `link/2`.",
        "The length of the paths is bounded by `max_length/1`.",
        "Paths are encoded by predicates `path/1`, `in_path/2` and `path_length/2`."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "directed edges").
    __input__("max_length", 1, "optional bound on the number of links of a path").
    __output__("path", 1, "paths, as reversed lists (Last,(...,(First,nil)))").
    __output__("in_path", 2, "Node occurs in Path").
    __output__("path_length", 2, "Path has Length links").
    __example__("__apply_template__(\"@dumbo/all simple directed paths and their length\", (node, stop), (link, line)).").
    __test__("stop(1). stop(2). line(1,2).",
             "path((1,nil)). path((2,nil)). path((2,(1,nil))). in_path(1,(1,nil)). in_path(2,(2,nil)). in_path(2,(2,(1,nil))). in_path(1,(2,(1,nil))). path_length((1,nil),0). path_length((2,nil),0). path_length((2,(1,nil)),1).").

    path_length((N,nil),0) :- node(N).
    path_length((N',(N,P)),L+1) :- path_length((N,P),L), max_length(M), L < M, link(N,N'), not in_path(N',P).
    path_length((N',(N,P)),L+1) :- path_length((N,P),L), not max_length(_),    link(N,N'), not in_path(N',P).

    in_path(N,(N,P)) :- path_length((N,P),_).
    in_path(N',(N,P)) :- path_length((N,P),_), in_path(N',P).

    path(P) :- in_path(_,P).
__end__.

__template__("@dumbo/all simple directed paths").
    __doc__(
        "Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`.",
        "The length of the paths is bounded by `max_length/1`.",
        "Paths are encoded by predicates `path/1` and `in_path/2`."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "directed edges").
    __input__("max_length", 1, "optional bound on the number of links of a path").
    __output__("path", 1, "paths, as reversed lists (Last,(...,(First,nil)))").
    __output__("in_path", 2, "Node occurs in Path").
    __example__("__apply_template__(\"@dumbo/all simple directed paths\", (node, stop), (link, line), (max_length, max_hops)).").
    __test__("stop(1). stop(2). stop(3). line(1,2). line(2,3). max_hops(1).",
             "path((1,nil)). path((2,nil)). path((3,nil)). path((2,(1,nil))). path((3,(2,nil))). in_path(1,(1,nil)). in_path(2,(2,nil)). in_path(3,(3,nil)). in_path(1,(2,(1,nil))). in_path(2,(2,(1,nil))). in_path(2,(3,(2,nil))). in_path(3,(3,(2,nil))).").

    __apply_template__("@dumbo/all simple directed paths and their length", (path_length, __path_length)).
__end__.

__template__("@dumbo/all simple directed paths of given length").
    __doc__(
        "Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`.",
        "The length of the paths is fixed to `length/1`.",
        "Paths are encoded by predicates `path/1` and `in_path/2`."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "directed edges").
    __input__("length", 1, "the number of links of the paths").
    __output__("path", 1, "paths, as reversed lists (Last,(...,(First,nil)))").
    __output__("in_path", 2, "Node occurs in Path").
    __example__("__apply_template__(\"@dumbo/all simple directed paths of given length\", (node, stop), (link, line), (length, hops)).").
    __test__("stop(1). stop(2). stop(3). line(1,2). line(2,3). hops(2).",
             "path((3,(2,(1,nil)))). in_path(1,(3,(2,(1,nil)))). in_path(2,(3,(2,(1,nil)))). in_path(3,(3,(2,(1,nil)))).").

    __apply_template__("@dumbo/all simple directed paths and their length",
        (max_length, length),
        (path, __path),
        (in_path, __in_path),
        (path_length, __path_length)
    ).

    path(P) :- __path(P), __path_length(P,L), length(L).
    in_path(N,P) :- path(P), __in_path(N,P).
__end__.

__template__("@dumbo/cycle detection").
    __doc__("Detect cycles in the graph encoded by predicate `link/2`.").
    __doc__("Nodes involved in the detected cycles are stored in predicate `cycle/1`.").
    __topic__("graphs").
    __input__("link", 2, "directed edges").
    __output__("cycle", 1, "nodes on some directed cycle (including self-loops)").
    __example__("__apply_template__(\"@dumbo/cycle detection\", (link, depends_on), (cycle, in_cycle)).").
    __test__("depends_on(a,b). depends_on(b,a). depends_on(b,c).", "in_cycle(a). in_cycle(b).").

    cycle(X) :- link(X,Y), __path(Y,X).
    __path(X,Y) :- link(X,Y).
    __path(X,Z) :- link(X,Y), __path(Y,Z).
__end__.

__template__("@dumbo/strongly connected components").
    __doc__(
        "Compute the strongly connected components (SCCs) of the graph encoded by predicates `node/1` and `link/2`.",
        "SCCs are encoded by predicates `scc/1` and `in_scc/2`.",
        "The ID of every SCC is the smallest ID (according to their natural ordering) of the node in the SCC."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "directed edges").
    __output__("scc", 1, "SCC IDs (smallest node of the SCC)").
    __output__("in_scc", 2, "Node belongs to SCC ID").
    __example__("__apply_template__(\"@dumbo/strongly connected components\", (node, city), (link, road)).").
    __test__("city(1). city(2). city(3). road(1,2). road(2,1). road(2,3).",
             "scc(1). scc(3). in_scc(1,1). in_scc(2,1). in_scc(3,3).").

    __apply_template__("@dumbo/transitive closure", (relation, link), (closure, __reach)).
    __same_scc(X,Y) :- __reach(X,Y), __reach(Y,X).
    __same_scc(X,X) :- node(X).

    in_scc(X,ID) :- node(X), ID = #min{Y : __same_scc(X,Y)}.
    scc(ID) :- in_scc(X,ID).
__end__.

__template__("@dumbo/condensation graph").
    __doc__(
        "Compute the condensation graph of the graph encoded by predicates `node/1` and `link/2`.",
        "SCCs are encoded by predicates `scc/1` and `in_scc/2`, and links among SCCs are encoded by `scc_link/2`.",
        "The ID of every SCC is the smallest ID (according to their natural ordering) of the node in the SCC."
    ).
    __topic__("graphs").
    __input__("node", 1, "the nodes").
    __input__("link", 2, "directed edges").
    __output__("scc", 1, "SCC IDs (smallest node of the SCC)").
    __output__("in_scc", 2, "Node belongs to SCC ID").
    __output__("scc_link", 2, "links between different SCCs").
    __example__("__apply_template__(\"@dumbo/condensation graph\", (node, city), (link, road)).").
    __test__("city(1). city(2). city(3). road(1,2). road(2,1). road(2,3).",
             "scc(1). scc(3). in_scc(1,1). in_scc(2,1). in_scc(3,3). scc_link(1,3).").

    __apply_template__("@dumbo/strongly connected components").
    scc_link(C,C') :- link(X,Y), in_scc(X,C), in_scc(Y,C'), C != C'.
__end__.
