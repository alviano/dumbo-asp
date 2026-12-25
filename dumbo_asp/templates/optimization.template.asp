__template__("@dumbo/minimize selected").
    __doc__(
        "Minimize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` costs W, any other costs 1.",
        "The cost is paid at priority `level/1` (default 0): use different levels to rank objectives."
    ).
    __topic__("optimization").
    __input__(selected, 1, "the selected elements, usually guessed").
    __input__(weight, 2, "optional (Element,Weight); elements without weight cost 1").
    __input__(level, 1, "optional priority of the cost (default 0)").

    __example__.
        {hire(a); hire(b)} >= 1.
        opening_cost(a,5). opening_cost(b,3).
        __apply_template__("@dumbo/minimize selected", (selected, hire), (weight, opening_cost)).
        __expect_model__(hire(b)).
    __end_example__.

    __test__.
        {hire(a); hire(b); hire(c)} >= 2.
        opening_cost(a,5).
        __apply_template__("@dumbo/minimize selected", (selected, hire), (weight, opening_cost)).
        __expect_model__(hire(b), hire(c)).
    __end_test__.

    __test__("levels rank objectives").
        {hire(a); hire(b)} = 1.
        opening_cost(a,1). opening_cost(b,5).
        risk(a,9). risk(b,1).
        high(1).
        __apply_template__("@dumbo/minimize selected", (selected, hire), (weight, opening_cost)).
        __apply_template__("@dumbo/minimize selected", (selected, hire), (weight, risk), (level, high)).
        __expect_model__(hire(b)).
        __expect_cost__(1, 5).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __weighted(X) :- weight(X,_).
    :~ selected(X), weight(X,W), __level(L). [W@L,X]
    :~ selected(X), not __weighted(X), __level(L). [1@L,X]
__end__.

__template__("@dumbo/maximize selected").
    __doc__(
        "Maximize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` is worth W, any other is worth 1.",
        "The objective has priority `level/1` (default 0): use different levels to rank objectives."
    ).
    __topic__("optimization").
    __input__(selected, 1, "the selected elements, usually guessed").
    __input__(weight, 2, "optional (Element,Weight); elements without weight are worth 1").
    __input__(level, 1, "optional priority of the objective (default 0)").

    __example__.
        {invited(a); invited(b)} <= 1.
        friendship(a,2). friendship(b,7).
        __apply_template__("@dumbo/maximize selected", (selected, invited), (weight, friendship)).
        __expect_model__(invited(b)).
    __end_example__.

    __test__("default weight 1").
        {invited(a); invited(b); invited(c)} <= 2.
        friendship(a,3).
        __apply_template__("@dumbo/maximize selected", (selected, invited), (weight, friendship)).
        __project__(invited).
        __expect_models__(2).
        __expect_true__(invited(a)).
        __expect_cost__(-4).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __weighted(X) :- weight(X,_).
    :~ selected(X), weight(X,W), __level(L). [-W@L,X]
    :~ selected(X), not __weighted(X), __level(L). [-1@L,X]
__end__.

__template__("@dumbo/minimize the maximum").
    __doc__(
        "Minimize the largest value in `value(Element,V)`, reported in `maximum/1`: e.g. the makespan of a schedule (the latest end time) or the bottleneck load.",
        "The cost is paid at priority `level/1` (default 0). Values must be integers."
    ).
    __topic__("optimization").
    __input__(value, 2, "(Element,Value), usually depending on a guess").
    __input__(level, 1, "optional priority of the cost (default 0)").
    __output__(maximum, 1, "the largest value").

    __example__.
        {end_time(a,3); end_time(a,5)} = 1.
        {end_time(b,4); end_time(b,6)} = 1.
        __apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
        __expect_model__(makespan(4)).
    __end_example__.

    __test__("a fixed value").
        {end_time(a,1); end_time(a,7)} = 1.
        end_time(b,3).
        __apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
        __expect_model__(makespan(3)).
        __expect_cost__(3).
    __end_test__.

    __test__("no value").
        __apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
        __expect_model__.
        __expect_cost__(0).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __has_value :- value(_,_).
    maximum(M) :- __has_value, M = #max{V : value(_,V)}.
    :~ maximum(M), __level(L). [M@L]
__end__.

__template__("@dumbo/minimum spanning tree").
    __doc__(
        "Guess a spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight.",
        "Links can be given in either or both directions (if both, the smaller weight is used); tree edges are reported as `tree(X,Y)` with X < Y. The cost is paid at priority `level/1` (default 0). If the graph is given and one tree is enough, `@dumbo/computed minimum spanning tree` is much faster."
    ).
    __topic__("optimization").
    __clingo_option__("--opt-strategy", "usc,oll,stratify").
    __input__(node, 1, "the nodes").
    __input__(link, 3, "(X,Y,Weight) undirected edges").
    __input__(level, 1, "optional priority of the cost (default 0)").
    __output__(tree, 2, "edges X-Y (X < Y) of a minimum spanning tree").

    __example__.
        site(a). site(b). site(c).
        trench(a,b,1). trench(b,c,2). trench(a,c,5).
        __apply_template__("@dumbo/minimum spanning tree", (node, site), (link, trench), (tree, laid)).
        __expect_model__(laid(a,b), laid(b,c)).
    __end_example__.

    __test__("ties and links in both directions").
        site(a). site(b). site(c).
        trench(a,b,1). trench(b,a,9). trench(b,c,2). trench(c,b,2). trench(a,c,2).
        __apply_template__("@dumbo/minimum spanning tree", (node, site), (link, trench), (tree, laid)).
        __project__(laid).
        __expect_models__(2).
        __expect_true__(laid(a,b)).
        __expect_cost__(3).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __pair(X,Y) :- link(X,Y,_).
    __apply_template__("@dumbo/undirected edges", (link, __pair), (edge, __link)).
    __weight(X,Y,W) :- __link(X,Y), W = #min{W' : link(X,Y,W'); W' : link(Y,X,W')}.
    __apply_template__("@dumbo/spanning tree of undirected graph", (link, __link)).
    :~ tree(X,Y), __weight(X,Y,W), __level(L). [W@L,X,Y]
__end__.

__template__("@dumbo/computed minimum spanning tree").
    __doc__(
        "Compute one spanning tree (in `tree/2`) of the undirected weighted graph `node/1`, `link/3` with minimum total weight: no guess and no optimization, so it is much faster than `@dumbo/minimum spanning tree` when the graph is given.",
        "Links can be given in either or both directions (if both, the smaller weight is used); tree edges are reported as `tree(X,Y)` with X < Y. Among links of the same weight, those smaller in natural order are taken first: the total weight is the minimum, but other minimum trees are not reported (use `@dumbo/minimum spanning tree` to have them all). There is no answer set if the graph is not connected."
    ).
    __topic__("optimization").
    __input__(node, 1, "the nodes").
    __input__(link, 3, "(X,Y,Weight) undirected edges").
    __output__(tree, 2, "edges X-Y (X < Y) of the minimum spanning tree").

    __example__.
        site(a). site(b). site(c).
        trench(a,b,1). trench(b,c,2). trench(a,c,5).
        __apply_template__("@dumbo/computed minimum spanning tree", (node, site), (link, trench), (tree, laid)).
        __expect_model__(laid(a,b), laid(b,c)).
    __end_example__.

    __test__("ties and links in both directions").
        site(a). site(b). site(c).
        trench(a,b,1). trench(b,a,9). trench(b,c,2). trench(c,b,2). trench(a,c,2).
        __apply_template__("@dumbo/computed minimum spanning tree", (node, site), (link, trench), (tree, laid)).
        __project__(laid).
        __expect_model__(laid(a,b), laid(a,c)).
    __end_test__.

    __test__("a graph that is not connected").
        node(1..4). link(1,2,1). link(3,4,1).
        __apply_template__("@dumbo/computed minimum spanning tree").
        __expect__(unsat).
    __end_test__.

    __test__("a single node, and a loop").
        node(1). link(1,1,3).
        __apply_template__("@dumbo/computed minimum spanning tree").
        __project__(tree).
        __expect_model__.
    __end_test__.

    __pair(X,Y) :- link(X,Y,_).
    __apply_template__("@dumbo/undirected edges", (link, __pair), (edge, __link)).
    __weight(X,Y,W) :- __link(X,Y), W = #min{W' : link(X,Y,W'); W' : link(Y,X,W')}.
    __side(X,Y,(W,X,Y)) :- __weight(X,Y,W).
    __side(Y,X,(W,X,Y)) :- __weight(X,Y,W).
    % an edge is in the tree unless the edges before it (by weight, then by nodes) already connect its ends
    __joined(E,X) :- __weight(X,Y,W), E = (W,X,Y).
    __joined(E,Z') :- __joined(E,Z), __side(Z,Z',E'), E' < E.
    tree(X,Y) :- __weight(X,Y,W), not __joined((W,X,Y),Y).
    __tree_side(X,Y) :- tree(X,Y).
    __tree_side(Y,X) :- tree(X,Y).
    __apply_template__("@dumbo/connected graph", (link, __tree_side)).
__end__.

__template__("@dumbo/soft exactly k per group").
    __doc__(
        "Prefer every group with a quota (`quota(Group,K)`) to contain exactly K selected elements (`selected/1`): each unit of difference costs 1, where `in_group/2` gives the elements of each group.",
        "The soft version of `@dumbo/exactly k per group`, for preferences such as rostering wishes. The cost is paid at priority `level/1` (default 0)."
    ).
    __topic__("optimization").
    __input__(quota, 2, "(Group,K)").
    __input__(in_group, 2, "Element belongs to Group").
    __input__(selected, 1, "the selected elements, usually guessed").
    __input__(level, 1, "optional priority of the cost (default 0)").

    __example__.
        wished_shifts(ann,2).
        shift_of((ann,1..3),ann).
        {assigned((ann,1..3))} >= 3.
        __apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
        __expect_model__(assigned((ann,1)), assigned((ann,2)), assigned((ann,3))).
    __end_example__.

    __test__.
        wished_shifts(ann,2).
        shift_of((ann,1..3),ann).
        {assigned((ann,1..3))} <= 2.
        :- assigned((ann,2)).
        :- assigned((ann,3)).
        __apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
        __expect_model__(assigned((ann,1))).
    __end_test__.

    __test__("quotas met when possible").
        wished_shifts(ann,2). wished_shifts(bob,0).
        shift_of((ann,1..3),ann). shift_of((bob,1..2),bob).
        {assigned((ann,1..3)); assigned((bob,1..2))}.
        __apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
        __expect_models__(3).
        __expect_false__(assigned((bob,1)), assigned((bob,2))).
        __expect_cost__(0).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __count(G,N) :- quota(G,_), N = #count{E : in_group(E,G), selected(E)}.
    :~ quota(G,K), __count(G,N), __level(L). [|N-K|@L,G]
__end__.

__template__("@dumbo/minimize chosen option cost").
    __doc__(
        "Choose exactly one option (`chosen(Group,Option)`) for every group with options (`option(Group,Option,Cost)`), minimizing the sum of the costs of the chosen options.",
        "Costs are paid incrementally along the sorted costs of each group (the smallest cost, plus one difference per more expensive cost reached), which usually helps the solver more than one weight per option. The cost is paid at priority `level/1` (default 0). Typical uses: choosing parent sets or configurations with scores, as in structure learning."
    ).
    __topic__("optimization").
    __input__(option, 3, "(Group,Option,Cost), integer costs").
    __input__(level, 1, "optional priority of the cost (default 0)").
    __output__(chosen, 2, "(Group,Option)").

    __example__.
        plan_for(a,p1,5). plan_for(a,p2,3). plan_for(a,p3,9). plan_for(b,q1,2).
        __apply_template__("@dumbo/minimize chosen option cost", (option, plan_for), (chosen, adopted)).
        __expect_model__(adopted(a,p2), adopted(b,q1)).
    __end_example__.

    __test__.
        plan_for(a,p1,5). plan_for(a,p2,3). plan_for(a,p3,9). plan_for(b,q1,4). plan_for(b,q2,1).
        :- adopted(a,p2).
        __apply_template__("@dumbo/minimize chosen option cost", (option, plan_for), (chosen, adopted)).
        __expect_model__(adopted(a,p1), adopted(b,q2)).
    __end_test__.

    __test__("negative costs and ties").
        plan_for(a,p1,-2). plan_for(a,p2,-2). plan_for(a,p3,4). plan_for(b,q1,-5). plan_for(b,q2,3).
        :- adopted(b,q1).
        __apply_template__("@dumbo/minimize chosen option cost", (option, plan_for), (chosen, adopted)).
        __expect_models__(2).
        __expect_true__(adopted(b,q2)).
        __expect_false__(adopted(a,p3)).
        __expect_cost__(1).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __group(G) :- option(G,_,_).
    {chosen(G,O) : option(G,O,_)} = 1 :- __group(G).
    __cost(C,G) :- option(G,_,C).
    __apply_template__("@dumbo/successor in natural order per group", (in_group, __cost), (next, __next), (first, __cheapest), (last, __dearest)).
    __reached(G,C) :- chosen(G,O), option(G,O,C).
    __reached(G,C) :- __reached(G,C'), __next(G,C,C').
    :~ __cheapest(G,C), __level(L). [C@L,G]
    :~ __reached(G,C'), __next(G,C,C'), __level(L). [C'-C@L,G,C']
__end__.

__template__("@dumbo/knapsack").
    __doc__(
        "Select items (`selected/1`) among those with a `weight(Item,W)`, so that their total weight is at most `capacity/1` and their total `value(Item,V)` is maximal.",
        "Every item needs a value; weights and values are integers. The objective has priority `level/1` (default 0)."
    ).
    __topic__("optimization").
    __clingo_option__("--configuration", "crafty").
    __clingo_option__("--opt-strategy", "bb").
    __input__(weight, 2, "(Item,Weight)").
    __input__(value, 2, "(Item,Value)").
    __input__(capacity, 1, "the largest total weight").
    __input__(level, 1, "optional priority of the objective (default 0)").
    __output__(selected, 1, "the selected items").

    __example__.
        kg(tent,5). kg(stove,3). kg(camera,2).
        worth(tent,10). worth(stove,6). worth(camera,5).
        max_kg(7).
        __apply_template__("@dumbo/knapsack", (weight, kg), (value, worth), (capacity, max_kg), (selected, packed)).
        __expect_model__(packed(tent), packed(camera)).
    __end_example__.

    __test__("ties").
        weight(a,4). weight(b,4). weight(c,4).
        value(a,1). value(b,1). value(c,1).
        capacity(8).
        __apply_template__("@dumbo/knapsack").
        __expect_models__(3).
        __expect_cost__(-2).
    __end_test__.

    __test__("nothing fits").
        weight(a,4).
        value(a,9).
        capacity(3).
        __apply_template__("@dumbo/knapsack").
        __project__(selected).
        __expect_model__.
    __end_test__.

    {selected(I) : weight(I,_)}.
    __in_knapsack(I,knapsack) :- selected(I).
    __capacity(knapsack,C) :- capacity(C).
    __apply_template__("@dumbo/capacity per group", (capacity, __capacity), (in_group, __in_knapsack)).
    __apply_template__("@dumbo/maximize selected", (weight, value)).
__end__.

__template__("@dumbo/bin packing").
    __doc__(
        "Assign every item with a `size(Item,S)` to one of the bins in `bin/1` (`packed(Item,Bin)`), so that the sizes in each bin sum to at most `capacity/1`, using as few bins (`used/1`) as possible.",
        "Bins are numbered by integers and interchangeable: used bins come first, sorted by their smallest item (see `@dumbo/ordered interchangeable groups`). The cost has priority `level/1` (default 0)."
    ).
    __topic__("optimization").
    __clingo_option__("--opt-strategy", "bb").
    __input__(size, 2, "(Item,Size), integer sizes").
    __input__(bin, 1, "the bins, numbered by integers").
    __input__(capacity, 1, "the capacity of every bin").
    __input__(level, 1, "optional priority of the cost (default 0)").
    __output__(packed, 2, "(Item,Bin)").
    __output__(used, 1, "the bins with some item").

    __example__.
        file(photos,4). file(music,4). file(notes,2).
        disk(1..3).
        disk_size(6).
        __apply_template__("@dumbo/bin packing", (size, file), (bin, disk), (capacity, disk_size), (packed, stored), (used, needed)).
        __project__(needed).
        __expect_model__(needed(1), needed(2)).
    __end_example__.

    __test__("symmetries are broken").
        size(a,4). size(b,4). size(c,2).
        bin(1..3).
        capacity(6).
        __apply_template__("@dumbo/bin packing").
        __expect_models__(2).
        __expect_true__(packed(a,1), packed(b,2)).
        __expect_cost__(2).
    __end_test__.

    __test__("an item too large").
        size(a,7).
        bin(1..2).
        capacity(6).
        __apply_template__("@dumbo/bin packing").
        __expect__(unsat).
    __end_test__.

    __item(I) :- size(I,_).
    __apply_template__("@dumbo/guess total function", (domain, __item), (codomain, bin), (function, packed)).
    used(B) :- packed(_,B).
    __capacity(B,C) :- bin(B), capacity(C).
    __apply_template__("@dumbo/capacity per group", (capacity, __capacity), (in_group, packed), (weight, size)).
    __apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed)).
    __apply_template__("@dumbo/minimize selected", (selected, used), (weight, __no_weight)).
__end__.

__template__("@dumbo/traveling salesperson").
    __doc__(
        "Guess a Hamiltonian cycle (`cycle/2`) of minimal total cost in the directed graph given by `node/1` and `link(From,To,Cost)` (one integer cost per link).",
        "For undirected graphs, give links in both directions. The cost has priority `level/1` (default 0). See `@dumbo/hamiltonian cycle`."
    ).
    __topic__("optimization").
    __clingo_option__("--opt-strategy", "usc,oll,stratify").
    __input__(node, 1, "the nodes").
    __input__(link, 3, "(From,To,Cost)").
    __input__(level, 1, "optional priority of the cost (default 0)").
    __output__(cycle, 2, "the edges of the tour").

    __example__.
        city(rome). city(milan). city(naples).
        flight(rome,milan,6). flight(milan,naples,8). flight(naples,rome,2).
        flight(milan,rome,6). flight(naples,milan,9). flight(rome,naples,3).
        __apply_template__("@dumbo/traveling salesperson", (node, city), (link, flight), (cycle, tour)).
        __expect_model__(tour(rome,milan), tour(milan,naples), tour(naples,rome)).
        __expect_cost__(16).
    __end_example__.

    __test__("no tour").
        node(1..3).
        link(1,2,1). link(2,1,1). link(2,3,1).
        __apply_template__("@dumbo/traveling salesperson").
        __expect__(unsat).
    __end_test__.

    __link(X,Y) :- link(X,Y,_).
    __apply_template__("@dumbo/hamiltonian cycle", (link, __link)).
    __on_tour((X,Y)) :- cycle(X,Y).
    __cost((X,Y),C) :- cycle(X,Y), link(X,Y,C).
    __apply_template__("@dumbo/minimize selected", (selected, __on_tour), (weight, __cost)).
__end__.
