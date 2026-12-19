__template__("@dumbo/minimize selected").
    __doc__(
        "Minimize the number (or total weight) of the elements in `selected/1`: an element with `weight(Element,W)` costs W, any other costs 1.",
        "The cost is paid at priority `level/1` (default 0): use different levels to rank objectives."
    ).
    __topic__("optimization").
    __input__("selected", 1, "the selected elements, usually guessed").
    __input__("weight", 2, "optional (Element,Weight); elements without weight cost 1").
    __input__("level", 1, "optional priority of the cost (default 0)").

    __example__.
        {open_depot(a); open_depot(b)} >= 1.
        opening_cost(a,5). opening_cost(b,3).
        __apply_template__("@dumbo/minimize selected", (selected, open_depot), (weight, opening_cost)).
        __expect_model__(open_depot(b)).
    __end_example__.

    __test__.
        {open_depot(a); open_depot(b); open_depot(c)} >= 2.
        opening_cost(a,5).
        __apply_template__("@dumbo/minimize selected", (selected, open_depot), (weight, opening_cost)).
        __expect_model__(open_depot(b), open_depot(c)).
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
    __input__("selected", 1, "the selected elements, usually guessed").
    __input__("weight", 2, "optional (Element,Weight); elements without weight are worth 1").
    __input__("level", 1, "optional priority of the objective (default 0)").

    __example__.
        {invited(a); invited(b)} <= 1.
        friendship(a,2). friendship(b,7).
        __apply_template__("@dumbo/maximize selected", (selected, invited), (weight, friendship)).
        __expect_model__(invited(b)).
    __end_example__.

    __test__("default weight 1").
        {invited(a); invited(b); invited(c)} <= 2. friendship(a,3).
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
    __input__("value", 2, "(Element,Value), usually depending on a guess").
    __input__("level", 1, "optional priority of the cost (default 0)").
    __output__("maximum", 1, "the largest value").

    __example__.
        {end_time(a,3); end_time(a,5)} = 1.
        {end_time(b,4); end_time(b,6)} = 1.
        __apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
        __expect_model__(makespan(4)).
    __end_example__.

    __test__("a fixed value").
        {end_time(a,1); end_time(a,7)} = 1. end_time(b,3).
        __apply_template__("@dumbo/minimize the maximum", (value, end_time), (maximum, makespan)).
        __expect_model__(makespan(3)).
        __expect_cost__(3).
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
        "Links can be given in either or both directions (if both, the smaller weight is used); tree edges are reported as `tree(X,Y)` with X < Y.",
        "The cost is paid at priority `level/1` (default 0)."
    ).
    __topic__("optimization").
    __input__("node", 1, "the nodes").
    __input__("link", 3, "(X,Y,Weight) undirected edges").
    __input__("level", 1, "optional priority of the cost (default 0)").
    __output__("tree", 2, "edges X-Y (X < Y) of a minimum spanning tree").

    __example__.
        city(a). city(b). city(c). road(a,b,1). road(b,c,2). road(a,c,5).
        __apply_template__("@dumbo/minimum spanning tree", (node, city), (link, road), (tree, built)).
        __expect_model__(built(a,b), built(b,c)).
    __end_example__.

    __test__("ties and links in both directions").
        city(a). city(b). city(c). road(a,b,1). road(b,a,9). road(b,c,2). road(c,b,2). road(a,c,2).
        __apply_template__("@dumbo/minimum spanning tree", (node, city), (link, road), (tree, built)).
        __project__(built).
        __expect_models__(2).
        __expect_true__(built(a,b)).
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

__template__("@dumbo/soft exactly k per group").
    __doc__(
        "Prefer every group with a quota (`quota(Group,K)`) to contain exactly K selected elements (`selected/1`): each unit of difference costs 1, where `in_group/2` gives the elements of each group.",
        "The soft version of `@dumbo/exactly k per group`, for preferences such as rostering wishes. The cost is paid at priority `level/1` (default 0)."
    ).
    __topic__("optimization").
    __input__("quota", 2, "(Group,K)").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("selected", 1, "the selected elements, usually guessed").
    __input__("level", 1, "optional priority of the cost (default 0)").

    __example__.
        wished_shifts(ann,2). shift_of((ann,1..3),ann).
        {assigned((ann,1..3))} >= 3.
        __apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
        __expect_model__(assigned((ann,1)), assigned((ann,2)), assigned((ann,3))).
    __end_example__.

    __test__.
        wished_shifts(ann,2). shift_of((ann,1..3),ann).
        {assigned((ann,1..3))} <= 2.
        :- assigned((ann,2)).
        :- assigned((ann,3)).
        __apply_template__("@dumbo/soft exactly k per group", (quota, wished_shifts), (in_group, shift_of), (selected, assigned)).
        __expect_model__(assigned((ann,1))).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __count(G,N) :- quota(G,_), N = #count{E : in_group(E,G), selected(E)}.
    :~ quota(G,K), __count(G,N), __level(L). [|N-K|@L,G]
__end__.

__template__("@dumbo/minimize chosen option cost").
    __doc__(
        "Choose exactly one option (`chosen(Group,Option)`) for every group with options (`option(Group,Option,Cost)`), minimizing the sum of the costs of the chosen options.",
        "Costs are paid incrementally along the sorted costs of each group (the smallest cost, plus one difference per more expensive cost reached), which usually helps the solver more than one weight per option. The cost is paid at priority `level/1` (default 0).",
        "Typical uses: choosing parent sets or configurations with scores, as in structure learning."
    ).
    __topic__("optimization").
    __input__("option", 3, "(Group,Option,Cost), integer costs").
    __input__("level", 1, "optional priority of the cost (default 0)").
    __output__("chosen", 2, "(Group,Option)").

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
