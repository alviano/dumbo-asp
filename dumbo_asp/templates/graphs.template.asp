__template__("@dumbo/reachable nodes").
    __doc__(
        "Compute the nodes reached from the node(s) in `start/1`.",
        "Reached nodes are stored in `reach/1`."
    ).
    __topic__("graphs").
    __input__(start, 1, "the source nodes").
    __input__(link(From,To), "directed edges").
    __output__(reach, 1, "nodes reachable from some start node (start nodes included)").

    __example__.
        origin(a).
        track(a,b). track(b,c). track(d,a).
        __apply_template__("@dumbo/reachable nodes", (start, origin), (link, track), (reach, accessible)).
        __expect_model__(accessible(a), accessible(b), accessible(c)).
    __end_example__.

    __test__("cycle and two start nodes").
        origin(a). origin(c).
        track(a,b). track(b,a). track(d,c).
        __apply_template__("@dumbo/reachable nodes", (start, origin), (link, track), (reach, accessible)).
        __expect_model__(accessible(a), accessible(b), accessible(c)).
    __end_test__.

    reach(X) :- start(X).
    reach(Y) :- reach(X), link(X,Y).
__end__.

__template__("@dumbo/unique start node").
    __doc__(
        "Compute the node (`first/1`) among `node/1` that no chosen link (`next/2`) enters, and require a unique such node: every other node is entered by a chosen link (restrict `node/1` to cover only a part of a graph).",
        "Cycles detached from `first/1` are not excluded. Typical uses: the first node of a guessed path; with `@dumbo/guess non-branching links` and `@dumbo/reachable nodes` from `first/1`, a single path (see `@dumbo/hamiltonian path`)."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(next(From,To), "the chosen links").
    __output__(first, 1, "the node no chosen link enters").

    __example__.
        n(1). n(2). n(3).
        go(1,2). go(2,3).
        __apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
        __expect_true__(start(1)).
    __end_example__.

    __test__("two separate chains").
        n(1). n(2). n(3). n(4).
        go(1,2). go(3,4).
        __apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
        __expect__(unsat).
    __end_test__.

    __test__("a node left out is a start").
        n(1). n(2). n(3).
        go(1,2).
        __apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
        __expect__(unsat).
    __end_test__.

    __test__("pure cycle has no start").
        n(1). n(2).
        go(1,2). go(2,1).
        __apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
        __expect__(unsat).
    __end_test__.

    __test__("a detached cycle is not excluded").
        n(1). n(2). n(3). n(4).
        go(1,2). go(3,4). go(4,3).
        __apply_template__("@dumbo/unique start node", (node, n), (next, go), (first, start)).
        __expect_model__(start(1)).
    __end_test__.

    first(X) :- node(X), not next(_,X).
    :- #count{X : first(X)} != 1.
__end__.

__template__("@dumbo/connected graph").
    __doc__(
        "Require every node in `node/1` to be reachable from the smallest node via directed links `link/2`.",
        "The smallest node is according to natural order.",
        "If `link/2` is symmetric, this is connectivity of the undirected graph (see `@dumbo/connected undirected graph` otherwise); for a directed graph it is weaker than strong connectivity.",
        "Nodes can be tuples, e.g. `node((R,C))` for grid cells."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").

    __example__.
        room(1). room(2). room(3).
        passage(1,2). passage(2,3).
        __apply_template__("@dumbo/connected graph", (node, room), (link, passage)).
        __expect__(sat).
    __end_example__.

    __test__.
        room(1). room(2). room(3).
        passage(1,2).
        __apply_template__("@dumbo/connected graph", (node, room), (link, passage)).
        __expect__(unsat).
    __end_test__.

    __test__.
        room(1). room(2). room(3).
        passage(1,2). passage(1,3).
        __apply_template__("@dumbo/connected graph", (node, room), (link, passage)).
        __expect__(sat).
    __end_test__.

    __test__("graph on grid coordinates").
        cell(1,1). cell(1,2). cell(2,2).
        node((R,C)) :- cell(R,C).
        link((R1,C1),(R2,C2)) :- cell(R1,C1), cell(R2,C2), |R1-R2| + |C1-C2| = 1.
        __apply_template__("@dumbo/connected graph").
        __expect__(sat).
    __end_test__.

    __test__("reachability from the smallest node only").
        node(1). node(2). node(3).
        link(1,2). link(1,3). link(3,2).
        __apply_template__("@dumbo/connected graph").
        __expect__(sat).
    __end_test__.

    __test__("links are directed").
        node(1). node(2). node(3).
        link(2,1). link(3,2).
        __apply_template__("@dumbo/connected graph").
        __expect__(unsat).
    __end_test__.

    __start(X) :- X = #min{Y : node(Y)}.
    __apply_template__("@dumbo/reachable nodes", (start, __start), (reach, __reach)).
    :- node(X), not __reach(X).
__end__.

__template__("@dumbo/connected undirected graph").
    __doc__(
        "Require the undirected graph `node/1`, `link/2` to be connected (links in any direction).",
        "Nodes can be tuples: e.g. `node((R,C))` for points on a map and `link((R1,C1),(R2,C2))` for the connections between them.",
        "Each node is trivially connected to itself, so do not require a node to reach itself."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(X,Y), "edges, in either or both directions").

    __example__.
        tower(1,1,north). tower(1,3,east). tower(3,3,south).
        cable(1,1,1,3). cable(3,3,1,3).
        site((R,C)) :- tower(R,C,_).
        wired((R1,C1),(R2,C2)) :- cable(R1,C1,R2,C2).
        __apply_template__("@dumbo/connected undirected graph", (node, site), (link, wired)).
        __expect__(sat).
    __end_example__.

    __test__.
        tower(1,1,north). tower(1,3,east). tower(3,3,south).
        cable(1,1,1,3).
        site((R,C)) :- tower(R,C,_).
        wired((R1,C1),(R2,C2)) :- cable(R1,C1,R2,C2).
        __apply_template__("@dumbo/connected undirected graph", (node, site), (link, wired)).
        __expect__(unsat).
    __end_test__.

    __test__("links in one direction").
        node(1). node(2). node(3).
        link(2,1). link(3,2).
        __apply_template__("@dumbo/connected undirected graph").
        __expect__(sat).
    __end_test__.

    __apply_template__("@dumbo/symmetric closure", (relation, link), (closure, __link)).
    __apply_template__("@dumbo/connected graph", (link, __link)).
__end__.

__template__("@dumbo/spanning tree of undirected graph").
    __doc__(
        "Guess a spanning tree of the undirected graph encoded by predicates `node/1` and `link/2`.",
        "The spanning tree is encoded by predicate `tree/2`."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(X,Y), "edges; only links X-Y with X < Y are used, so give them in that direction or in both").
    __output__(tree(X,Y), "guessed edges X-Y (X < Y) of a spanning tree").

    __example__.
        room(1). room(2). room(3).
        corridor(1,2). corridor(2,3).
        __apply_template__("@dumbo/spanning tree of undirected graph", (node, room), (link, corridor), (tree, kept)).
        __expect_model__(kept(1,2), kept(2,3)).
    __end_example__.

    __test__("path graph").
        link(2,1). link(2,3).
        __apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
        __apply_template__("@dumbo/symmetric closure", (relation, link), (closure, link)).
        __apply_template__("@dumbo/spanning tree of undirected graph").
        __expect_model__(tree(1,2), tree(2,3)).
    __end_test__.

    __test__("empty graph").
        node(X) :- link(X,_).
        __apply_template__("@dumbo/spanning tree of undirected graph").
        __expect__(sat).
    __end_test__.

    {tree(X,Y) : link(X,Y), X < Y} = C - 1 :- C = #count{X : node(X)}, C > 0.
    __apply_template__("@dumbo/symmetric closure", (relation, tree), (closure, __tree)).
    __apply_template__("@dumbo/connected graph", (link, __tree)).
__end__.

__template__("@dumbo/all simple directed paths and their length").
    __doc__(
        "Compute all simple paths (no repeating nodes), and their length, of the directed graph encoded by predicates `node/1` and `link/2`.",
        "The length of the paths is optionally bounded by `max_length/1`.",
        "Paths are encoded by predicates `path/1`, `in_path/2` and `path_length/2`."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __input__(max_length, 1, "bound on the number of links of a path", optional).
    __output__(path, 1, "paths, as reversed lists (Last,(...,(First,nil)))").
    __output__(in_path(Node,Path), "Node occurs in Path").
    __output__(path_length(Path,Length), "Path has Length links").

    __example__.
        stop(1). stop(2).
        line(1,2).
        __apply_template__("@dumbo/all simple directed paths and their length", (node, stop), (link, line)).
        __expect_model__(path((1,nil)), path((2,nil)), path((2,(1,nil))), in_path(1,(1,nil)), in_path(2,(2,nil)),
            in_path(2,(2,(1,nil))), in_path(1,(2,(1,nil))), path_length((1,nil),0), path_length((2,nil),0),
            path_length((2,(1,nil)),1)).
    __end_example__.

    __test__("cycle and self-loop").
        stop(1). stop(2).
        line(1,2). line(2,1). line(2,2).
        __apply_template__("@dumbo/all simple directed paths and their length", (node, stop), (link, line)).
        __expect_model__(in_path(1,(1,(2,nil))), in_path(1,(1,nil)), in_path(1,(2,(1,nil))), in_path(2,(1,(2,nil))),
            in_path(2,(2,(1,nil))), in_path(2,(2,nil)), path((1,(2,nil))), path((1,nil)), path((2,(1,nil))), path((2,nil)),
            path_length((1,(2,nil)),1), path_length((1,nil),0), path_length((2,(1,nil)),1), path_length((2,nil),0)).
    __end_test__.

    % a simple path has fewer links than nodes: the bound lets grounding terminate on graphs with cycles
    __vertex(N) :- node(N).
    __vertex(N) :- link(N,_).
    __vertex(N) :- link(_,N).
    __vertices(K) :- K = #count{N : __vertex(N)}.
    path_length((N,nil),0) :- node(N).
    path_length((N',(N,P)),L+1) :- path_length((N,P),L), __vertices(K), L+1 < K, max_length(M), L < M,
        link(N,N'), not in_path(N',(N,P)).
    path_length((N',(N,P)),L+1) :- path_length((N,P),L), __vertices(K), L+1 < K, not max_length(_),
        link(N,N'), not in_path(N',(N,P)).

    in_path(N,(N,P)) :- path_length((N,P),_).
    in_path(N',(N,P)) :- path_length((N,P),_), in_path(N',P).

    path(P) :- in_path(_,P).
__end__.

__template__("@dumbo/all simple directed paths").
    __doc__(
        "Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`.",
        "The length of the paths is optionally bounded by `max_length/1`.",
        "Paths are encoded by predicates `path/1` and `in_path/2`."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __input__(max_length, 1, "bound on the number of links of a path", optional).
    __output__(path, 1, "paths, as reversed lists (Last,(...,(First,nil)))").
    __output__(in_path(Node,Path), "Node occurs in Path").

    __example__.
        stop(1). stop(2). stop(3).
        line(1,2). line(2,3).
        max_hops(1).
        __apply_template__("@dumbo/all simple directed paths", (node, stop), (link, line), (max_length, max_hops)).
        __expect_model__(path((1,nil)), path((2,nil)), path((3,nil)), path((2,(1,nil))), path((3,(2,nil))),
            in_path(1,(1,nil)), in_path(2,(2,nil)), in_path(3,(3,nil)), in_path(1,(2,(1,nil))),
            in_path(2,(2,(1,nil))), in_path(2,(3,(2,nil))), in_path(3,(3,(2,nil)))).
    __end_example__.

    __test__("all paths").
        link(1,2). link(2,3). link(2,4).
        __apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
        __apply_template__("@dumbo/all simple directed paths").
        __expect_model__(path((1,nil)), path((2,nil)), path((3,nil)), path((4,nil)), path((2,(1,nil))), path((3,(2,nil))),
            path((4,(2,nil))), path((3,(2,(1,nil)))), path((4,(2,(1,nil))))).
    __end_test__.

    __test__("paths of at most one link").
        link(1,2). link(2,3). link(2,4).
        __apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
        max_length(1).
        __apply_template__("@dumbo/all simple directed paths").
        __expect_true__(path((2,(1,nil))), path((3,(2,nil))), path((4,(2,nil)))).
        __expect_false__(path((3,(2,(1,nil)))), path((4,(2,(1,nil))))).
    __end_test__.

    __test__("cycle and self-loop").
        stop(1). stop(2).
        line(1,2). line(2,1). line(2,2).
        __apply_template__("@dumbo/all simple directed paths", (node, stop), (link, line), (max_length, max_hops)).
        __expect_model__(in_path(1,(1,(2,nil))), in_path(1,(1,nil)), in_path(1,(2,(1,nil))), in_path(2,(1,(2,nil))),
            in_path(2,(2,(1,nil))), in_path(2,(2,nil)), path((1,(2,nil))), path((1,nil)), path((2,(1,nil))), path((2,nil))).
    __end_test__.

    __apply_template__("@dumbo/all simple directed paths and their length", (path_length, __path_length)).
__end__.

__template__("@dumbo/all simple directed paths of given length").
    __doc__(
        "Compute all simple paths (no repeating nodes) of the directed graph encoded by predicates `node/1` and `link/2`.",
        "The length of the paths is fixed to `length/1`.",
        "Paths are encoded by predicates `path/1` and `in_path/2`."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __input__(length, 1, "the number of links of the paths").
    __output__(path, 1, "paths, as reversed lists (Last,(...,(First,nil)))").
    __output__(in_path(Node,Path), "Node occurs in Path").

    __example__.
        stop(1). stop(2). stop(3).
        line(1,2). line(2,3).
        hops(2).
        __apply_template__("@dumbo/all simple directed paths of given length", (node, stop), (link, line), (length, hops)).
        __expect_model__(path((3,(2,(1,nil)))), in_path(1,(3,(2,(1,nil)))), in_path(2,(3,(2,(1,nil)))),
            in_path(3,(3,(2,(1,nil))))).
    __end_example__.

    __test__("paths of two links").
        link(1,2). link(2,3). link(2,4).
        __apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
        length(2).
        __apply_template__("@dumbo/all simple directed paths of given length").
        __expect_model__(path((3,(2,(1,nil)))), path((4,(2,(1,nil))))).
    __end_test__.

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
    __doc__(
        "Detect cycles in the graph encoded by predicate `link/2`.",
        "Nodes involved in the detected cycles are stored in predicate `cycle/1`."
    ).
    __topic__("graphs").
    __input__(link(From,To), "directed edges").
    __output__(cycle, 1, "nodes on some directed cycle (including self-loops)").

    __example__.
        depends_on(a,b). depends_on(b,a). depends_on(b,c).
        __apply_template__("@dumbo/cycle detection", (link, depends_on), (cycle, in_cycle)).
        __expect_model__(in_cycle(a), in_cycle(b)).
    __end_example__.

    __test__("one cycle").
        link(1,2). link(2,3). link(2,4). link(3,1).
        __apply_template__("@dumbo/cycle detection").
        __expect_model__(cycle(1), cycle(2), cycle(3)).
    __end_test__.

    cycle(X) :- link(X,Y), __path(Y,X).
    __path(X,Y) :- link(X,Y).
    __path(X,Z) :- link(X,Y), __path(Y,Z).
__end__.

__template__("@dumbo/strongly connected components").
    __doc__(
        "Compute the strongly connected components (SCCs) of the graph encoded by predicates `node/1` and `link/2`.",
        "SCCs are encoded by predicates `scc/1` and `in_scc/2`.",
        "The ID of every SCC is its smallest node (in the natural order of terms)."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __output__(scc, 1, "SCC IDs (smallest node of the SCC)").
    __output__(in_scc(Node,SCC), "Node belongs to SCC ID").

    __example__.
        page(1). page(2). page(3).
        links_to(1,2). links_to(2,1). links_to(2,3).
        __apply_template__("@dumbo/strongly connected components", (node, page), (link, links_to)).
        __expect_model__(scc(1), scc(3), in_scc(1,1), in_scc(2,1), in_scc(3,3)).
    __end_example__.

    __test__("one cycle and a sink").
        link(1,2). link(2,3). link(2,4). link(3,1).
        __apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
        __apply_template__("@dumbo/strongly connected components").
        __expect_model__(in_scc(1,1), in_scc(2,1), in_scc(3,1), in_scc(4,4)).
    __end_test__.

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
        "The ID of every SCC is its smallest node (in the natural order of terms)."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __output__(scc, 1, "SCC IDs (smallest node of the SCC)").
    __output__(in_scc(Node,SCC), "Node belongs to SCC ID").
    __output__(scc_link(From,To), "links between different SCCs").

    __example__.
        module(1). module(2). module(3).
        imports(1,2). imports(2,1). imports(2,3).
        __apply_template__("@dumbo/condensation graph", (node, module), (link, imports)).
        __expect_model__(scc(1), scc(3), in_scc(1,1), in_scc(2,1), in_scc(3,3), scc_link(1,3)).
    __end_example__.

    __test__("one cycle and a sink").
        link(1,2). link(2,3). link(2,4). link(3,1).
        __apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
        __apply_template__("@dumbo/condensation graph").
        __expect_model__(scc_link(1,4)).
    __end_test__.

    __apply_template__("@dumbo/strongly connected components").
    scc_link(C,C') :- link(X,Y), in_scc(X,C), in_scc(Y,C'), C != C'.
__end__.

__template__("@dumbo/hamiltonian cycle").
    __doc__(
        "Guess a Hamiltonian cycle (in `cycle/2`) of the directed graph encoded by predicates `node/1` and `link/2`.",
        "Every node has exactly one successor and one predecessor in the cycle, and all nodes are reachable from the smallest node.",
        "For undirected graphs, give links in both directions."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __output__(cycle(From,To), "guessed edges of the cycle").

    __example__.
        venue(1). venue(2). venue(3).
        shuttle(1,2). shuttle(2,3). shuttle(3,1).
        __apply_template__("@dumbo/hamiltonian cycle", (node, venue), (link, shuttle), (cycle, tour)).
        __expect_model__(tour(1,2), tour(2,3), tour(3,1)).
    __end_example__.

    __test__.
        venue(1). venue(2). venue(3).
        shuttle(1,2). shuttle(2,3). shuttle(3,2).
        __apply_template__("@dumbo/hamiltonian cycle", (node, venue), (link, shuttle), (cycle, tour)).
        __expect__(unsat).
    __end_test__.

    {cycle(X,Y) : link(X,Y)} = 1 :- node(X).
    :- node(Y), #count{X : cycle(X,Y)} != 1.
    __apply_template__("@dumbo/connected graph", (link, cycle)).
__end__.

__template__("@dumbo/hamiltonian path").
    __doc__(
        "Guess a Hamiltonian path (in `path/2`) of the directed graph encoded by predicates `node/1` and `link/2`.",
        "The path visits every node exactly once; it starts from any node (to fix an endpoint, add e.g. `:- path(X,start).` to the program).",
        "For undirected graphs, give links in both directions."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __output__(path(From,To), "guessed edges of the path").

    __example__.
        exhibit(1). exhibit(2). exhibit(3).
        aisle(1,2). aisle(2,3). aisle(3,2).
        __apply_template__("@dumbo/hamiltonian path", (node, exhibit), (link, aisle), (path, visit)).
        __expect_model__(visit(1,2), visit(2,3)).
    __end_example__.

    __test__.
        exhibit(1). exhibit(2). exhibit(3).
        aisle(1,2). aisle(1,3).
        __apply_template__("@dumbo/hamiltonian path", (node, exhibit), (link, aisle), (path, visit)).
        __expect__(unsat).
    __end_test__.

    __test__.
        exhibit(1).
        __apply_template__("@dumbo/hamiltonian path", (node, exhibit), (link, aisle), (path, visit)).
        __expect__(sat).
    __end_test__.

    {path(X,Y) : link(X,Y), X != Y} <= 1 :- node(X).
    :- node(Y), #count{X : path(X,Y)} > 1.
    :- #count{X,Y : path(X,Y)} != N-1, N = #count{X : node(X)}.
    __apply_template__("@dumbo/unique start node", (next, path), (first, __first)).
    __apply_template__("@dumbo/reachable nodes", (start, __first), (link, path), (reach, __reach)).
    :- node(X), not __reach(X).
__end__.

__template__("@dumbo/graph coloring").
    __doc__(
        "Guess a coloring (`assign/2`) of the nodes in `node/1` with colors in `color/1` such that linked nodes (`link/2`) have different colors.",
        "Links are treated as undirected."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(color, 1, "the available colors").
    __output__(assign(Node,Color), "for each node").

    __example__.
        country(a). country(b).
        colour(r). colour(g).
        border(a,b).
        painted(a,r).
        __apply_template__("@dumbo/graph coloring", (node, country), (link, border), (color, colour), (assign, painted)).
        __expect_model__(painted(a,r), painted(b,g)).
    __end_example__.

    __test__.
        country(a). country(b). country(c).
        colour(r). colour(g).
        border(a,b). border(b,c). border(a,c).
        __apply_template__("@dumbo/graph coloring", (node, country), (link, border), (color, colour), (assign, painted)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/guess total function", (domain, node), (codomain, color), (function, assign)).
    :- link(X,Y), assign(X,C), assign(Y,C).
__end__.

__template__("@dumbo/independent set").
    __doc__(
        "Require the nodes in `selected/1` to form an independent set of the graph encoded by `link/2`: no two selected nodes are linked.",
        "`selected/1` is usually guessed, e.g. `{selected(X) : node(X)}.`, possibly with `#maximize`."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(selected, 1, "the selected nodes").

    __example__.
        conflict(a,b). conflict(b,c).
        invited(a). invited(c).
        __apply_template__("@dumbo/independent set", (link, conflict), (selected, invited)).
        __expect__(sat).
    __end_example__.

    __test__.
        conflict(a,b). conflict(b,c).
        invited(a). invited(b).
        __apply_template__("@dumbo/independent set", (link, conflict), (selected, invited)).
        __expect__(unsat).
    __end_test__.

    :- link(X,Y), selected(X), selected(Y).
__end__.

__template__("@dumbo/clique").
    __doc__(
        "Require the nodes in `selected/1` to form a clique of the graph encoded by `link/2`: every two distinct selected nodes are linked (in some direction).",
        "`selected/1` is usually guessed, possibly with `#maximize`."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(selected, 1, "the selected nodes").

    __example__.
        friend(a,b). friend(b,c). friend(c,a).
        group(a). group(b). group(c).
        __apply_template__("@dumbo/clique", (link, friend), (selected, group)).
        __expect__(sat).
    __end_example__.

    __test__.
        friend(a,b). friend(b,c).
        group(a). group(b). group(c).
        __apply_template__("@dumbo/clique", (link, friend), (selected, group)).
        __expect__(unsat).
    __end_test__.

    :- selected(X), selected(Y), X < Y, not link(X,Y), not link(Y,X).
__end__.

__template__("@dumbo/vertex cover").
    __doc__(
        "Require the nodes in `selected/1` to form a vertex cover of the graph encoded by `link/2`: every link has a selected endpoint.",
        "`selected/1` is usually guessed, possibly with `#minimize`."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(selected, 1, "the selected nodes").

    __example__.
        corridor(a,b). corridor(b,c).
        guard(b).
        __apply_template__("@dumbo/vertex cover", (link, corridor), (selected, guard)).
        __expect__(sat).
    __end_example__.

    __test__.
        corridor(a,b). corridor(b,c).
        guard(a).
        __apply_template__("@dumbo/vertex cover", (link, corridor), (selected, guard)).
        __expect__(unsat).
    __end_test__.

    :- link(X,Y), not selected(X), not selected(Y).
__end__.

__template__("@dumbo/dominating set").
    __doc__(
        "Require the nodes in `selected/1` to form a dominating set of the graph `node/1`, `link/2`: every node is selected or linked (in some direction) to a selected node.",
        "`selected/1` is usually guessed, possibly with `#minimize`."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(selected, 1, "the selected nodes").

    __example__.
        server(a). server(b). server(c).
        connected_to(a,b). connected_to(c,b).
        monitor(b).
        __apply_template__("@dumbo/dominating set", (node, server), (link, connected_to), (selected, monitor)).
        __expect__(sat).
    __end_example__.

    __test__.
        server(a). server(b). server(c).
        connected_to(a,b). connected_to(c,b).
        monitor(a).
        __apply_template__("@dumbo/dominating set", (node, server), (link, connected_to), (selected, monitor)).
        __expect__(unsat).
    __end_test__.

    __dominated(X) :- selected(X).
    __dominated(X) :- link(X,Y), selected(Y).
    __dominated(X) :- link(Y,X), selected(Y).
    :- node(X), not __dominated(X).
__end__.

__template__("@dumbo/perfect matching").
    __doc__(
        "Guess a perfect matching (in `matching/2`) of the undirected graph `node/1`, `link/2`: a set of links such that every node is in exactly one of them.",
        "Matched pairs are reported once, as `matching(X,Y)` with X < Y."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(X,Y), "edges, in either or both directions").
    __output__(matching(X,Y), "with X < Y for each matched pair").

    __example__.
        dancer(1..4).
        compatible(1,2). compatible(2,3). compatible(3,4).
        __apply_template__("@dumbo/perfect matching", (node, dancer), (link, compatible), (matching, couple)).
        __expect_model__(couple(1,2), couple(3,4)).
    __end_example__.

    __test__.
        dancer(1..3).
        compatible(1,2). compatible(2,3).
        __apply_template__("@dumbo/perfect matching", (node, dancer), (link, compatible), (matching, couple)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/undirected edges", (edge, __edge)).
    {matching(X,Y) : __edge(X,Y)}.
    :- node(X), #count{Y : matching(X,Y); Y : matching(Y,X)} != 1.
__end__.

__template__("@dumbo/bipartite graph").
    __doc__(
        "Require the graph encoded by `node/1` and `link/2` to be bipartite, guessing the nodes of one part in `part/1` (the other part is the remaining nodes).",
        "Links are treated as undirected; the guess of `part/1` is not unique."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(X,Y), "edges, in either or both directions").
    __output__(part, 1, "the nodes of one of the two parts").

    __example__.
        person(1..4).
        rivals(1,2). rivals(2,3). rivals(3,4). rivals(4,1).
        __apply_template__("@dumbo/bipartite graph", (node, person), (link, rivals), (part, team_a)).
        __expect__(sat).
    __end_example__.

    __test__.
        person(1..3).
        rivals(1,2). rivals(2,3). rivals(3,1).
        __apply_template__("@dumbo/bipartite graph", (node, person), (link, rivals), (part, team_a)).
        __expect__(unsat).
    __end_test__.

    __test__.
        person(1..2).
        rivals(1,2).
        team_a(1).
        __apply_template__("@dumbo/bipartite graph", (node, person), (link, rivals), (part, team_a)).
        __expect_model__(team_a(1)).
    __end_test__.

    {part(X)} :- node(X).
    :- link(X,Y), part(X), part(Y).
    :- link(X,Y), node(X), node(Y), not part(X), not part(Y).
__end__.

__template__("@dumbo/node degrees").
    __doc__(
        "Compute the in-degree (`in_degree/2`) and out-degree (`out_degree/2`) of every node in `node/1` for the directed graph `link/2`; nodes without links have degree 0.",
        "For an undirected graph given in both directions, the two degrees coincide."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __output__(in_degree(Node,Degree), "Degree is the number of incoming links").
    __output__(out_degree(Node,Degree), "Degree is the number of outgoing links").

    __example__.
        page(a). page(b). page(c).
        hyperlink(a,b). hyperlink(c,b).
        __apply_template__("@dumbo/node degrees", (node, page), (link, hyperlink), (in_degree, cited), (out_degree, cites)).
        __expect_model__(cited(a,0), cited(b,2), cited(c,0), cites(a,1), cites(b,0), cites(c,1)).
    __end_example__.

    __test__("self-loop").
        page(a).
        hyperlink(a,a).
        __apply_template__("@dumbo/node degrees", (node, page), (link, hyperlink), (in_degree, cited), (out_degree, cites)).
        __expect_model__(cited(a,1), cites(a,1)).
    __end_test__.

    in_degree(X,N) :- node(X), N = #count{Y : link(Y,X)}.
    out_degree(X,N) :- node(X), N = #count{Y : link(X,Y)}.
__end__.

__template__("@dumbo/shortest distance").
    __doc__(
        "Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following `link/2`.",
        "Unweighted: each link counts 1."
    ).
    __topic__("graphs").
    __input__(start, 1, "the source nodes").
    __input__(link(From,To), "directed edges").
    __output__(distance(Node,Length), "Length of a shortest path from some start node").

    __example__.
        hub(a).
        flight(a,b). flight(b,c). flight(a,c). flight(c,d).
        __apply_template__("@dumbo/shortest distance", (start, hub), (link, flight), (distance, hops)).
        __expect_model__(hops(a,0), hops(b,1), hops(c,1), hops(d,2)).
    __end_example__.

    __test__("two start nodes and an unreachable node").
        hub(a). hub(c).
        flight(a,b). flight(b,c). flight(c,d). flight(e,a).
        __apply_template__("@dumbo/shortest distance", (start, hub), (link, flight), (distance, hops)).
        __expect_model__(hops(a,0), hops(b,1), hops(c,0), hops(d,1)).
    __end_test__.

    __apply_template__("@dumbo/reachable nodes", (reach, __reach)).
    __bound(N) :- N = #count{Z : __reach(Z)}.
    __dist(X,0) :- start(X).
    __dist(Y,D+1) :- __dist(X,D), link(X,Y), __bound(N), D < N, not start(Y).
    distance(X,D) :- __reach(X), D = #min{D' : __dist(X,D')}.
__end__.

__template__("@dumbo/weighted shortest distance").
    __doc__(
        "Compute the length (`distance/2`) of the shortest directed path from the node(s) in `start/1` to every reachable node, following weighted links `link/3`.",
        "Weights must be positive integers. For each node, path lengths up to its number of links from a start times the heaviest weight are considered, so grounding grows with the weights: prefer `@dumbo/shortest distance` for unit weights."
    ).
    __topic__("graphs").
    __input__(start, 1, "the source nodes").
    __input__(link(From,To,Weight), "directed edges with positive integer weight").
    __output__(distance(Node,Length), "Length of a shortest path from some start node").

    __example__.
        terminal(a).
        rail(a,b,5). rail(a,c,1). rail(c,b,2). rail(b,d,1).
        __apply_template__("@dumbo/weighted shortest distance", (start, terminal), (link, rail), (distance, minutes)).
        __expect_model__(minutes(a,0), minutes(b,3), minutes(c,1), minutes(d,4)).
    __end_example__.

    __test__("cycle").
        terminal(a).
        rail(a,b,2). rail(b,a,1). rail(b,c,2). rail(a,c,5).
        __apply_template__("@dumbo/weighted shortest distance", (start, terminal), (link, rail), (distance, minutes)).
        __expect_model__(minutes(a,0), minutes(b,2), minutes(c,4)).
    __end_test__.

    % a shortest path enters each node at most once: its length is at most the sum of the heaviest link into each node
    __heaviest_in(Y,M) :- link(_,Y,_), M = #max{W : link(X,Y,W)}.
    __bound(B) :- B = #sum{M,Y : __heaviest_in(Y,M)}.
    __dist(X,0) :- start(X).
    % and a node H links away from a start is at most H times the heaviest weight away
    __link(X,Y) :- link(X,Y,_).
    __apply_template__("@dumbo/shortest distance", (link, __link), (distance, __hops)).
    __heaviest(M) :- M = #max{W : link(_,_,W)}.
    __dist(Y,D+W) :- __dist(X,D), link(X,Y,W), __bound(B), __hops(Y,H), __heaviest(M), D+W <= B, D+W <= H*M, not start(Y).
    distance(X,D) :- __dist(X,_), D = #min{D' : __dist(X,D')}.
__end__.

__template__("@dumbo/acyclic graph").
    __doc__(
        "Require the directed graph encoded by `link/2` to have no cycles; `link/2` can be guessed (e.g. to guess a DAG or a precedence order)."
    ).
    __topic__("graphs").
    __input__(link(From,To), "directed edges").

    __example__.
        before(a,b). before(b,c). before(a,c).
        __apply_template__("@dumbo/acyclic graph", (link, before)).
        __expect__(sat).
    __end_example__.

    __test__.
        before(a,b). before(b,c). before(c,a).
        __apply_template__("@dumbo/acyclic graph", (link, before)).
        __expect__(unsat).
    __end_test__.

    __test__("a self-loop is a cycle").
        before(a,b). before(b,b).
        __apply_template__("@dumbo/acyclic graph", (link, before)).
        __expect__(unsat).
    __end_test__.

    % a node is ordered if all its successors are: nodes on (or leading to) a cycle are never ordered
    __node(X) :- link(X,_).
    __node(Y) :- link(_,Y).
    __ordered(X) :- __node(X), __ordered(Y) : link(X,Y).
    :- __node(X), not __ordered(X).
__end__.

__template__("@dumbo/undirected forest").
    __doc__(
        "Require the undirected graph `edge/2` to have no cycle (a forest); `edge/2` can be guessed.",
        "Each edge is given once (in either direction); a self-loop is a cycle, and the same edge in both directions counts once. The check orients each edge with at most one parent per node and no directed cycle: the orientation is a local guess, so one forest has an answer set for each choice of roots (project on the edges to count forests). For directed graphs see `@dumbo/acyclic graph`."
    ).
    __topic__("graphs").
    __input__(edge(A,B), "an edge between A and B").

    __example__.
        shelf(1..4).
        { bracket(A,B) : shelf(A), shelf(B), A < B }.
        :- #count{A,B : bracket(A,B)} != 3.
        :- bracket(1,2), bracket(2,3), bracket(1,3).
        __apply_template__("@dumbo/undirected forest", (edge, bracket)).
        __expect__(sat).
    __end_example__.

    __test__("a triangle is a cycle").
        e(a,b). e(b,c). e(c,a).
        __apply_template__("@dumbo/undirected forest", (edge, e)).
        __expect__(unsat).
    __end_test__.

    __test__("a square with a tail is a cycle").
        e(1,2). e(2,3). e(3,4). e(4,1). e(4,5).
        __apply_template__("@dumbo/undirected forest", (edge, e)).
        __expect__(unsat).
    __end_test__.

    __test__("two trees, one edge given both ways").
        e(1,2). e(2,1). e(2,3). e(4,5).
        __apply_template__("@dumbo/undirected forest", (edge, e)).
        __expect__(sat).
    __end_test__.

    __test__("a self-loop").
        e(1,1).
        __apply_template__("@dumbo/undirected forest", (edge, e)).
        __expect__(unsat).
    __end_test__.

    :- edge(X,X).
    __e(X,Y) :- edge(X,Y), X < Y.
    __e(X,Y) :- edge(Y,X), X < Y.
    { __link(X,Y); __link(Y,X) } = 1 :- __e(X,Y).
    :- __link(_,Y), #count{X : __link(X,Y)} > 1.
    __apply_template__("@dumbo/acyclic graph", (link, __link)).
__end__.

__template__("@dumbo/tree centroids").
    __doc__(
        "Compute, for each node of the tree `node/1`, `link/2`, the size of the largest piece left when the node is removed (`largest_piece(Node,Size)`), and the centroids (`centroid/1`): the nodes whose largest piece has at most half of the nodes (2*Size <= N).",
        "`link/2` gives each edge in one direction or both; the tree must be connected, with N-1 edges. The tree is rooted at its smallest node and each subtree is counted through the descendants, so grounding grows with N times the depth (fine for thousands of nodes, not for a long path of 10^5). For another bound on the pieces use `largest_piece/2` directly."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes of the tree").
    __input__(link(X,Y), "the edges of the tree, in one direction or both").
    __output__(largest_piece(Node,Size), "the largest piece left when Node is removed has Size nodes").
    __output__(centroid, 1, "the nodes whose largest piece has at most half of the nodes").

    __example__.
        hut(a;b;c;d;e). trail(a,b). trail(b,c). trail(c,d). trail(d,e).
        __apply_template__("@dumbo/tree centroids", (node, hut), (link, trail), (centroid, hub)).
        __project__(hub).
        __expect_model__(hub(c)).
    __end_example__.

    __test__("two centroids").
        n(1..4). e(1,2). e(2,3). e(3,4).
        __apply_template__("@dumbo/tree centroids", (node, n), (link, e)).
        __project__(centroid, largest_piece).
        __expect_model__(centroid(2), centroid(3), largest_piece(1,3), largest_piece(2,2), largest_piece(3,2), largest_piece(4,3)).
    __end_test__.

    __test__("a star, edges in both directions").
        n(0..4). e(0,1..4). e(1..4,0).
        __apply_template__("@dumbo/tree centroids", (node, n), (link, e)).
        __project__(centroid).
        __expect_model__(centroid(0)).
    __end_test__.

    __test__("a single node").
        n(7).
        __apply_template__("@dumbo/tree centroids", (node, n), (link, e)).
        __project__(centroid, largest_piece).
        __expect_model__(centroid(7), largest_piece(7,0)).
    __end_test__.

    __edge(X,Y) :- link(X,Y).
    __edge(Y,X) :- link(X,Y).
    __n(N) :- N = #count{X : node(X)}.
    __root(R) :- R = #min{X : node(X)}, R != #sup.
    __parent(Y,X) :- __root(X), __edge(X,Y).
    __parent(Z,Y) :- __parent(Y,X), __edge(Y,Z), Z != X.
    __below(X,X) :- node(X).
    __below(X,Z) :- __below(X,Y), __parent(Z,Y).
    __size(X,S) :- node(X), S = #count{Y : __below(X,Y)}.
    __piece(X,Y,S) :- __parent(Y,X), __size(Y,S).
    __piece(X,up,N-S) :- __parent(X,_), __size(X,S), __n(N).
    largest_piece(X,M) :- node(X), M = #max{0; S,Y : __piece(X,Y,S)}.
    centroid(X) :- largest_piece(X,M), __n(N), 2*M <= N.
__end__.

__template__("@dumbo/topological levels").
    __doc__(
        "Compute the level (`level/2`) of every node of the directed acyclic graph `node/1`, `link/2`: the number of links of the longest path reaching the node.",
        "Nodes without incoming links have level 0, and every link goes from a lower to a higher level, so levels give a topological order.",
        "Nodes on (or after) a cycle get no meaningful level: check `@dumbo/acyclic graph` if needed."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges, without cycles").
    __output__(level(Node,Level)).

    __example__.
        course(a). course(b). course(c). course(d).
        prerequisite(a,b). prerequisite(b,c). prerequisite(a,c). prerequisite(d,c).
        __apply_template__("@dumbo/topological levels", (node, course), (link, prerequisite), (level, semester)).
        __expect_model__(semester(a,0), semester(b,1), semester(c,2), semester(d,0)).
    __end_example__.

    __test__("longest path wins").
        course(a). course(b). course(c). course(d). course(e).
        prerequisite(a,b). prerequisite(b,c). prerequisite(c,d). prerequisite(a,d).
        __apply_template__("@dumbo/topological levels", (node, course), (link, prerequisite), (level, semester)).
        __expect_model__(semester(a,0), semester(b,1), semester(c,2), semester(d,3), semester(e,0)).
    __end_test__.

    __size(N) :- N = #count{X : node(X)}.
    __level(X,0) :- node(X).
    __level(Y,L+1) :- __level(X,L), link(X,Y), node(Y), __size(N), L < N.
    level(X,L) :- node(X), L = #max{L' : __level(X,L')}.
__end__.

__template__("@dumbo/rooted spanning tree").
    __doc__(
        "Guess a spanning tree of the directed graph `node/1`, `link/2` rooted in the node in `root/1`: every other node gets one parent (`parent(Child,Parent)` with `link(Parent,Child)`) and all nodes descend from the root.",
        "For undirected graphs, give links in both directions; see also `@dumbo/spanning tree of undirected graph`."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To), "directed edges").
    __input__(root, 1, "the root of the tree").
    __output__(parent(Child,Parent)).

    __example__.
        pc(s). pc(a). pc(b).
        server(s).
        cable(s,a). cable(a,b).
        __apply_template__("@dumbo/rooted spanning tree", (node, pc), (link, cable), (root, server), (parent, uplink)).
        __expect_model__(uplink(a,s), uplink(b,a)).
    __end_example__.

    __test__.
        pc(s). pc(a). pc(b).
        server(s).
        cable(s,a). cable(b,a).
        __apply_template__("@dumbo/rooted spanning tree", (node, pc), (link, cable), (root, server), (parent, uplink)).
        __expect__(unsat).
    __end_test__.

    {parent(X,P) : link(P,X), P != X} = 1 :- node(X), not root(X).
    __child(P,X) :- parent(X,P).
    __apply_template__("@dumbo/reachable nodes", (start, root), (link, __child), (reach, __reach)).
    :- node(X), not __reach(X).
__end__.

__template__("@dumbo/guess path between two nodes").
    __doc__(
        "Guess a simple directed path (in `path/2`) from the node in `source/1` to the node in `target/1`, following `link/2`.",
        "No node is visited twice and the path has no detached cycles. For undirected graphs, give links in both directions.",
        "Typical uses: routing, Numberlink/Flow (one application per color, plus `@dumbo/at most one per group` on the cells)."
    ).
    __topic__("graphs").
    __input__(link(From,To), "directed edges").
    __input__(source, 1, "the start of the path").
    __input__(target, 1, "the end of the path").
    __output__(path(From,To), "guessed edges of the path").

    __example__.
        trail(a,b). trail(b,c). trail(a,c). trail(c,a).
        camp(a).
        summit(c).
        :- hike(a,c).
        __apply_template__("@dumbo/guess path between two nodes", (link, trail), (source, camp), (target, summit), (path, hike)).
        __expect_model__(hike(a,b), hike(b,c)).
    __end_example__.

    __test__.
        trail(a,b). trail(c,b).
        camp(a).
        summit(c).
        __apply_template__("@dumbo/guess path between two nodes", (link, trail), (source, camp), (target, summit), (path, hike)).
        __expect__(unsat).
    __end_test__.

    __test__.
        trail(a,b). trail(b,c). trail(c,d). trail(d,c).
        camp(a).
        summit(b).
        :- not hike(c,d).
        __apply_template__("@dumbo/guess path between two nodes", (link, trail), (source, camp), (target, summit), (path, hike)).
        __expect__(unsat).
    __end_test__.

    {path(X,Y) : link(X,Y), X != Y} <= 1 :- link(X,_), not target(X).
    :- path(X,Y), target(X).
    :- source(X), not target(X), not path(X,_).
    :- link(_,Y), #count{X : path(X,Y)} > 1.
    :- path(_,X), source(X).
    :- target(Y), not source(Y), not path(_,Y).
    :- path(X,Y), not target(Y), not path(Y,_).
    __apply_template__("@dumbo/reachable nodes", (start, source), (link, path), (reach, __reach)).
    :- path(X,_), not __reach(X).
__end__.

__template__("@dumbo/eulerian path").
    __doc__(
        "Require the undirected graph `link/2` to have an Eulerian path (a walk using every link exactly once): all nodes with links are connected, and 0 or 2 of them have odd degree.",
        "With `closed/0` true, require an Eulerian circuit (no node of odd degree). Links can be given in either or both directions; self-loops are allowed."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(closed, 0, "require a circuit", optional).

    __example__.
        stroke(a,b). stroke(b,c). stroke(c,a). stroke(c,d).
        __apply_template__("@dumbo/eulerian path", (link, stroke)).
        __expect__(sat).
    __end_example__.

    __test__.
        stroke(a,b). stroke(b,c). stroke(c,a). stroke(c,d).
        closed.
        __apply_template__("@dumbo/eulerian path", (link, stroke)).
        __expect__(unsat).
    __end_test__.

    __test__.
        stroke(a,b). stroke(a,c). stroke(a,d).
        __apply_template__("@dumbo/eulerian path", (link, stroke)).
        __expect__(unsat).
    __end_test__.

    __test__.
        stroke(a,b). stroke(c,d).
        __apply_template__("@dumbo/eulerian path", (link, stroke)).
        __expect__(unsat).
    __end_test__.

    __test__("a self-loop away from the other links").
        stroke(a,b). stroke(c,c).
        __apply_template__("@dumbo/eulerian path", (link, stroke)).
        __expect__(unsat).
    __end_test__.

    __test__("a self-loop keeps the degree even").
        stroke(a,b). stroke(b,c). stroke(c,a). stroke(a,a).
        closed.
        __apply_template__("@dumbo/eulerian path", (link, stroke)).
        __expect__(sat).
    __end_test__.

    __apply_template__("@dumbo/undirected edges", (edge, __edge)).
    % nodes with links, self-loops included: they must be connected too
    __node(X) :- link(X,_).
    __node(Y) :- link(_,Y).
    __odd(X) :- __node(X), D = #count{Y : __edge(X,Y); Y : __edge(Y,X)}, D \ 2 = 1.
    :- #count{X : __odd(X)} > 2.
    :- closed, __odd(_).
    __apply_template__("@dumbo/connected undirected graph", (node, __node), (link, __edge)).
__end__.

__template__("@dumbo/articulation points").
    __doc__(
        "Compute the articulation points (`articulation/1`) of the undirected graph `link/2`: the nodes whose removal disconnects their connected component.",
        "Links can be given in either or both directions. Grounding is quadratic in the size of the graph."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "edges, in either or both directions").
    __output__(articulation, 1, "the articulation points").

    __example__.
        cable(a,b). cable(b,c). cable(c,a). cable(c,d).
        __apply_template__("@dumbo/articulation points", (link, cable), (articulation, critical)).
        __expect_model__(critical(c)).
    __end_example__.

    __test__.
        cable(a,b). cable(b,c). cable(c,a).
        __apply_template__("@dumbo/articulation points", (link, cable), (articulation, critical)).
        __project__(critical).
        __expect_model__.
    __end_test__.

    __apply_template__("@dumbo/undirected edges", (edge, __edge)).
    __apply_template__("@dumbo/symmetric closure", (relation, __edge), (closure, __link)).
    % without X: reach from a neighbour S of X, avoiding X
    __avoid(X,S,S) :- __link(X,S), S = #min{S' : __link(X,S')}.
    __avoid(X,S,Z) :- __avoid(X,S,Y), __link(Y,Z), Z != X.
    articulation(X) :- __avoid(X,S,_), __link(X,Y), not __avoid(X,S,Y).
__end__.

__template__("@dumbo/bridges").
    __doc__(
        "Compute the bridges (`bridge(X,Y)` with X < Y) of the undirected graph `link/2`: the links whose removal disconnects their endpoints.",
        "Links can be given in either or both directions. Grounding is quadratic in the number of links."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "edges, in either or both directions").
    __output__(bridge(X,Y), "with X < Y for each bridge").

    __example__.
        cable(a,b). cable(b,c). cable(c,a). cable(c,d).
        __apply_template__("@dumbo/bridges", (link, cable), (bridge, critical_cable)).
        __expect_model__(critical_cable(c,d)).
    __end_example__.

    __test__("tree with links in both directions").
        cable(a,b). cable(b,a). cable(b,c).
        __apply_template__("@dumbo/bridges", (link, cable), (bridge, critical_cable)).
        __expect_model__(critical_cable(a,b), critical_cable(b,c)).
    __end_test__.

    __apply_template__("@dumbo/undirected edges", (edge, __edge)).
    __apply_template__("@dumbo/symmetric closure", (relation, __edge), (closure, __link)).
    % reach from X without using the edge X-Y
    __avoid(X,Y,X) :- __edge(X,Y).
    __avoid(X,Y,W) :- __avoid(X,Y,Z), __link(Z,W), (Z,W) != (X,Y), (Z,W) != (Y,X).
    bridge(X,Y) :- __edge(X,Y), not __avoid(X,Y,Y).
__end__.

__template__("@dumbo/path positions").
    __doc__(
        "Number the nodes along a simple path or loop (`path/2`, e.g. guessed by `@dumbo/hamiltonian path` or `@dumbo/single loop in grid`): `position(Node,I)` with the first node at position 1.",
        "The path starts at the node in `start/1` if given (required for loops), otherwise at the node without predecessor.",
        "Typical uses: Hidato and Numbrix (`:- hint(R,C,N), not position((R,C),N).`), turning a guessed path into a sequence."
    ).
    __topic__("graphs").
    __input__(path(From,To), "the edges of a simple path or loop").
    __input__(start, 1, "first node (required for loops)", optional).
    __output__(position(Node,Position), "from 1").

    __example__.
        route(b,c). route(a,b). route(c,d).
        __apply_template__("@dumbo/path positions", (path, route), (position, stop_number)).
        __expect_model__(stop_number(a,1), stop_number(b,2), stop_number(c,3), stop_number(d,4)).
    __end_example__.

    __test__.
        route(b,c). route(c,a). route(a,b).
        start(c).
        __apply_template__("@dumbo/path positions", (path, route), (position, stop_number)).
        __expect_model__(stop_number(c,1), stop_number(a,2), stop_number(b,3)).
    __end_test__.

    __node(X) :- path(X,_).
    __node(Y) :- path(_,Y).
    __first(X) :- path(X,_), not path(_,X).
    __apply_template__("@dumbo/default value", (input, start), (default, __first), (output, __start)).
    __size(N) :- N = #count{X : __node(X)}.
    position(X,1) :- __start(X).
    position(Y,I+1) :- position(X,I), path(X,Y), not __start(Y), __size(N), I < N.
__end__.

__template__("@dumbo/guess connected subset").
    __doc__(
        "Guess a connected set of nodes (`selected/1`) of the undirected graph `node/1`, `link/2`, containing all nodes in `terminal/1`.",
        "Combine with `@dumbo/minimize selected` for a Steiner tree, or with size constraints for districting; the empty set is accepted when there are no terminals.",
        "For grid cells, use `node((R,C))` and links between adjacent cells (see `@dumbo/adjacent grid cells`)."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(terminal, 1, "nodes that must be selected", optional).
    __output__(selected, 1, "the guessed connected set").

    __example__.
        parcel(a). parcel(b). parcel(c). parcel(d).
        borders(a,b). borders(b,c). borders(c,d).
        required(a). required(c).
        :- reserve(d).
        __apply_template__("@dumbo/guess connected subset", (node, parcel), (link, borders), (terminal, required), (selected, reserve)).
        __expect_model__(reserve(a), reserve(b), reserve(c)).
    __end_example__.

    __test__.
        parcel(a). parcel(b). parcel(c).
        borders(a,b).
        required(a). required(c).
        __apply_template__("@dumbo/guess connected subset", (node, parcel), (link, borders), (terminal, required), (selected, reserve)).
        __expect__(unsat).
    __end_test__.

    {selected(X)} :- node(X), not terminal(X).
    selected(X) :- terminal(X), node(X).
    :- terminal(X), not node(X).
    __link(X,Y) :- link(X,Y), selected(X), selected(Y).
    __apply_template__("@dumbo/connected undirected graph", (node, selected), (link, __link)).
__end__.

__template__("@dumbo/subgraph isomorphism").
    __doc__(
        "Guess an embedding (`map(PatternNode,Node)`, injective) of the directed pattern graph `pattern_node/1`, `pattern_link/2` into the graph `node/1`, `link/2`: every pattern link is mapped to a link.",
        "With `induced/0` true, pattern non-links must also be mapped to non-links (induced subgraph). For undirected graphs, give links in both directions; with the same number of nodes and `induced`, this is graph isomorphism."
    ).
    __topic__("graphs").
    __input__(pattern_node, 1, "the nodes of the pattern").
    __input__(pattern_link(X,Y), "the links of the pattern").
    __input__(node, 1, "the nodes of the graph").
    __input__(link(X,Y), "the links of the graph").
    __input__(induced, 0, "require an induced subgraph", optional).
    __output__(map(PatternNode,Node)).

    __example__.
        p(1). p(2).
        pl(1,2).
        v(a). v(b). v(c).
        e(b,c).
        __apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
        __expect_model__(m(1,b), m(2,c)).
    __end_example__.

    __test__.
        p(1). p(2). p(3).
        pl(1,2). pl(2,3). pl(3,1).
        v(a). v(b). v(c).
        e(a,b). e(b,c).
        __apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
        __expect__(unsat).
    __end_test__.

    __test__.
        p(1). p(2).
        pl(1,2).
        v(a). v(b).
        e(a,b). e(b,a).
        induced.
        __apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
        __expect__(unsat).
    __end_test__.

    __test__("induced: self-loops are links too").
        p(1). p(2).
        pl(1,2).
        v(a). v(b). v(c).
        e(a,b). e(b,c). e(c,c).
        induced.
        __apply_template__("@dumbo/subgraph isomorphism", (pattern_node, p), (pattern_link, pl), (node, v), (link, e), (map, m)).
        __expect_model__(m(1,a), m(2,b)).
    __end_test__.

    __apply_template__("@dumbo/cartesian product", (left, pattern_node), (right, node), (product, __pair)).
    __apply_template__("@dumbo/guess one-to-one assignment", (left, pattern_node), (right, node), (allowed, __pair), (assign, map)).
    :- pattern_link(X,Y), map(X,X'), map(Y,Y'), not link(X',Y').
    :- induced, map(X,X'), map(Y,Y'), link(X',Y'), not pattern_link(X,Y).
__end__.

__template__("@dumbo/degree-constrained subgraph").
    __doc__(
        "Guess a set of edges (`subgraph(X,Y)` with X < Y) of the undirected graph `link/2` such that every node with `degree_bounds(Node,Min,Max)` is the endpoint of Min to Max chosen edges.",
        "Nodes without bounds are not constrained, and self-loops are ignored. Typical uses: b-matchings (bounds 0..b), 2-factors (2..2), selecting exactly half of the edges of each node."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "edges, in either or both directions").
    __input__(degree_bounds(Node,Min,Max)).
    __output__(subgraph(X,Y), "with X < Y for each chosen edge").

    __example__.
        possible_link(a,b). possible_link(b,c). possible_link(c,a).
        ports(a,2,2). ports(b,2,2). ports(c,2,2).
        __apply_template__("@dumbo/degree-constrained subgraph", (link, possible_link), (degree_bounds, ports), (subgraph, wired)).
        __expect_model__(wired(a,b), wired(a,c), wired(b,c)).
    __end_example__.

    __test__.
        possible_link(a,b). possible_link(b,c).
        ports(a,1,1). ports(b,0,1). ports(c,1,1).
        __apply_template__("@dumbo/degree-constrained subgraph", (link, possible_link), (degree_bounds, ports), (subgraph, wired)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/undirected edges", (edge, __edge)).
    {subgraph(X,Y) : __edge(X,Y)}.
    __degree(N,D) :- degree_bounds(N,_,_), D = #count{Y : subgraph(N,Y); Y : subgraph(Y,N)}.
    :- __degree(N,D), degree_bounds(N,Min,_), D < Min.
    :- __degree(N,D), degree_bounds(N,_,Max), D > Max.
__end__.

__template__("@dumbo/connected per group").
    __doc__(
        "Require the nodes of each group (`in_group(Node,Group)`) to be connected using the links (`link/2`, in either direction) between nodes of the same group.",
        "Groups can be guessed. Typical uses: connected colour classes, districts, Fillomino-like regions (with grid cells as `(R,C)` nodes)."
    ).
    __topic__("graphs").
    __input__(in_group(Node,Group)).
    __input__(link(X,Y), "edges, in either or both directions").

    __example__.
        district(a,1). district(b,1). district(c,2).
        border(a,b). border(b,c).
        __apply_template__("@dumbo/connected per group", (in_group, district), (link, border)).
        __expect__(sat).
    __end_example__.

    __test__.
        district(a,1). district(b,2). district(c,1).
        border(a,b). border(b,c).
        __apply_template__("@dumbo/connected per group", (in_group, district), (link, border)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/symmetric closure", (relation, link), (closure, __link)).
    __group(G) :- in_group(_,G).
    __reach(G,X) :- __group(G), X = #min{Y : in_group(Y,G)}.
    __reach(G,Y) :- __reach(G,X), __link(X,Y), in_group(Y,G).
    :- in_group(X,G), not __reach(G,X).
__end__.

__template__("@dumbo/routing tree to targets").
    __doc__(
        "Guess links (`route/2`) forming a tree that reaches every node in `target/1` from the node(s) in `root/1`, following directed links `link/2`: every routed node other than a root has exactly one incoming route.",
        "The tree is not required to be minimal: combine with `@dumbo/minimize selected` (e.g. on the routed links) for a minimum Steiner arborescence. For undirected graphs, give links in both directions."
    ).
    __topic__("graphs").
    __input__(link(From,To), "directed edges").
    __input__(root, 1, "the source(s)").
    __input__(target, 1, "the nodes to reach").
    __output__(route(From,To), "the guessed links").

    __example__.
        cable(s,a). cable(a,b). cable(a,c). cable(s,c).
        sender(s).
        receiver(b). receiver(c).
        :- used(s,c).
        __apply_template__("@dumbo/routing tree to targets", (link, cable), (root, sender), (target, receiver), (route, used)).
        __expect_model__(used(s,a), used(a,b), used(a,c)).
    __end_example__.

    __test__.
        cable(s,a). cable(b,a).
        sender(s).
        receiver(b).
        __apply_template__("@dumbo/routing tree to targets", (link, cable), (root, sender), (target, receiver), (route, used)).
        __expect__(unsat).
    __end_test__.

    __needs(Y) :- target(Y), not root(Y).
    __needs(X) :- route(X,_), not root(X).
    {route(X,Y) : link(X,Y)} = 1 :- __needs(Y).
    __apply_template__("@dumbo/reachable nodes", (start, root), (link, route), (reach, __reach)).
    :- __needs(X), not __reach(X).
__end__.

__template__("@dumbo/reachable nodes per scenario").
    __doc__(
        "Compute, for every scenario, the nodes reached (`reach(Scenario,Node)`) from its start nodes (`start(Scenario,Node)`) following `link/2` without entering the nodes blocked in that scenario (`blocked(Scenario,Node)`).",
        "Typical uses: what still works when a component fails, reachability for each agent or commodity."
    ).
    __topic__("graphs").
    __input__(start(Scenario,Node)).
    __input__(link(From,To), "directed edges").
    __input__(blocked(Scenario,Node), "that cannot be entered, not even as a start node", optional).
    __output__(reach(Scenario,Node)).

    __example__.
        origin(s1,t). origin(s2,t).
        channel(t,a). channel(a,b).
        failed(s1,a).
        __apply_template__("@dumbo/reachable nodes per scenario", (start, origin), (link, channel), (blocked, failed), (reach, supplied)).
        __expect_model__(supplied(s1,t), supplied(s2,t), supplied(s2,a), supplied(s2,b)).
    __end_example__.

    __test__("cycle and two start nodes").
        origin(s1,a). origin(s1,c).
        channel(a,b). channel(b,a). channel(b,d).
        failed(s1,d).
        __apply_template__("@dumbo/reachable nodes per scenario", (start, origin), (link, channel), (blocked, failed), (reach, supplied)).
        __expect_model__(supplied(s1,a), supplied(s1,b), supplied(s1,c)).
    __end_test__.

    reach(S,X) :- start(S,X), not blocked(S,X).
    reach(S,Y) :- reach(S,X), link(X,Y), not blocked(S,Y).
__end__.

__template__("@dumbo/edge crossings between layers").
    __doc__(
        "Compute the crossings (`crossing(X1,Y1,X2,Y2)`) of the links `link/2` drawn between layers (`in_layer(Node,Layer)`) when nodes are placed at `position(Node,P)` in their layer: two links between the same two layers cross if their endpoints are in opposite orders.",
        "Each crossing is reported once, with X1 before X2. Typical use: layered graph drawing, minimizing crossings with `@dumbo/minimize selected` and positions from `@dumbo/guess permutation per group`."
    ).
    __topic__("graphs").
    __input__(link(X,Y), "links between nodes of two layers").
    __input__(in_layer(Node,Layer)).
    __input__(position(Node,Position), "Position in the layer of Node").
    __output__(crossing(X1,Y1,X2,Y2), "for crossing links X1-Y1 and X2-Y2").

    __example__.
        edge(a,x). edge(b,y).
        layer(a,1). layer(b,1). layer(x,2). layer(y,2).
        pos(a,1). pos(b,2). pos(x,2). pos(y,1).
        __apply_template__("@dumbo/edge crossings between layers", (link, edge), (in_layer, layer), (position, pos), (crossing, cross)).
        __expect_model__(cross(a,x,b,y)).
    __end_example__.

    __test__.
        edge(a,x). edge(b,y).
        layer(a,1). layer(b,1). layer(x,2). layer(y,2).
        pos(a,1). pos(b,2). pos(x,1). pos(y,2).
        __apply_template__("@dumbo/edge crossings between layers", (link, edge), (in_layer, layer), (position, pos), (crossing, cross)).
        __project__(cross).
        __expect_model__.
    __end_test__.

    % one comparison per pair of nodes in the same layer, one rule per pair of links
    __endpoint(X) :- link(X,_).
    __endpoint(Y) :- link(_,Y).
    __before(X,Y) :- __endpoint(X), __endpoint(Y), in_layer(X,L), in_layer(Y,L), position(X,P), position(Y,Q), P < Q.
    crossing(X1,Y1,X2,Y2) :- link(X1,Y1), link(X2,Y2), __before(X1,X2), __before(Y2,Y1).
__end__.

__template__("@dumbo/stable matching").
    __doc__(
        "Guess a stable matching (`match(Left,Right)`) between the elements ranked in `left_pref(Left,Right,Score)` and `right_pref(Right,Left,Score)` (higher score = more preferred; pairs must be ranked by both sides).",
        "Every left element is matched to a distinct right element, and no unmatched pair prefers each other to their partners. With `strong/0` true, a pair also blocks when the right element is indifferent (strong stability)."
    ).
    __topic__("graphs").
    __input__(left_pref(Left,Right,Score)).
    __input__(right_pref(Right,Left,Score)).
    __input__(strong, 0, "require strong stability", optional).
    __output__(match(Left,Right)).

    __example__.
        student_likes(ann,s1,2). student_likes(ann,s2,1). student_likes(bob,s1,2). student_likes(bob,s2,1).
        school_likes(s1,ann,1). school_likes(s1,bob,2). school_likes(s2,ann,2). school_likes(s2,bob,1).
        __apply_template__("@dumbo/stable matching", (left_pref, student_likes), (right_pref, school_likes), (match, admitted)).
        __expect_model__(admitted(bob,s1), admitted(ann,s2)).
    __end_example__.

    __test__.
        student_likes(ann,s1,2). student_likes(ann,s2,1). student_likes(bob,s1,2). student_likes(bob,s2,1).
        school_likes(s1,ann,1). school_likes(s1,bob,1). school_likes(s2,ann,1). school_likes(s2,bob,1).
        strong.
        __apply_template__("@dumbo/stable matching", (left_pref, student_likes), (right_pref, school_likes), (match, admitted)).
        __expect__(unsat).
    __end_test__.

    __test__("a free right element blocks").
        left_pref(a,x,2). left_pref(a,y,1).
        right_pref(x,a,1). right_pref(y,a,1).
        __apply_template__("@dumbo/stable matching").
        __expect_model__(match(a,x)).
    __end_test__.

    __left(L) :- left_pref(L,_,_).
    __right(R) :- right_pref(R,_,_).
    __acceptable(L,R) :- left_pref(L,R,_), right_pref(R,L,_).
    __apply_template__("@dumbo/guess one-to-one assignment", (left, __left), (right, __right), (allowed, __acceptable), (assign, match)).
    __prefers_left(L,R) :- __acceptable(L,R), match(L,R'), left_pref(L,R,S), left_pref(L,R',S'), S > S'.
    __prefers_right(R,L) :- __acceptable(L,R), match(L',R), right_pref(R,L,S), right_pref(R,L',S'), S > S'.
    __prefers_right(R,L) :- __acceptable(L,R), match(L',R), L' != L, right_pref(R,L,S), right_pref(R,L',S), strong.
    __prefers_right(R,L) :- __acceptable(L,R), not __matched_right(R).
    __matched_right(R) :- match(_,R).
    :- __prefers_left(L,R), __prefers_right(R,L).
__end__.

__template__("@dumbo/guess non-branching links").
    __doc__(
        "Guess links (`next/2`) among the directed links `link/2` between the nodes in `node/1`, with at most one link leaving and at most one entering each node: paths and cycles that never branch (self-loops excluded).",
        "Typical uses: chains of tasks, partial tours; with `@dumbo/unique start node` and `@dumbo/reachable nodes`, one path. Unlike `@dumbo/degree-constrained subgraph`, links are directed and in and out are counted apart."
    ).
    __topic__("graphs").
    __input__(node, 1, "the nodes").
    __input__(link(From,To)).
    __output__(next(From,To), "the chosen links").

    __example__.
        n(1). n(2). n(3).
        l(1,2). l(1,3).
        __apply_template__("@dumbo/guess non-branching links", (node, n), (link, l), (next, go)).
        __project__(go).
        __expect_models__(3).
        __expect_no_answer_set__(go(1,2), go(1,3)).
    __end_example__.

    __test__("a chain of three").
        n(1). n(2). n(3).
        l(1,2). l(2,3).
        __apply_template__("@dumbo/guess non-branching links", (node, n), (link, l), (next, go)).
        __project__(go).
        __expect_models__(4).
        __expect_answer_set__(go(1,2), go(2,3)).
    __end_test__.

    __test__("cycles are allowed, self-loops are not").
        n(1). n(2).
        l(1,2). l(2,1). l(1,1).
        __apply_template__("@dumbo/guess non-branching links", (node, n), (link, l), (next, go)).
        __project__(go).
        __expect_models__(4).
        __expect_answer_set__(go(1,2), go(2,1)).
        __expect_false__(go(1,1)).
    __end_test__.

    {next(X,Y) : link(X,Y), node(X), node(Y), X != Y}.
    :- node(X), #count{Y : next(X,Y)} > 1.
    :- node(Y), #count{X : next(X,Y)} > 1.
__end__.
