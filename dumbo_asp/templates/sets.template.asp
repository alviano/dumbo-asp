__template__("@dumbo/subsets").
    __doc__("Add to subset/2 the sets (encoded by set/1 and in_set/2) that are in subset relationship.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "Element belongs to Set").
    __output__("subset", 2, "S-S' if S != S' (as IDs) and every element of S is in S'; sets with equal elements are subsets of each other").
    __example__("__apply_template__(\"@dumbo/subsets\", (set, team), (in_set, member), (subset, included_in)).").
    __test__("team(t1). team(t2). team(t3). member(1,t1). member(1,t2). member(2,t2). member(3,t3).",
             "included_in(t1,t2).").

    subset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S') : in_set(X,S).
__end__.

__template__("@dumbo/supersets").
    __doc__("Add to superset/2 the sets (encoded by set/1 and in_set/2) that are in superset relationship.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "Element belongs to Set").
    __output__("superset", 2, "S-S' if S != S' (as IDs) and every element of S' is in S; sets with equal elements are supersets of each other").
    __example__("__apply_template__(\"@dumbo/supersets\", (set, team), (in_set, member), (superset, includes)).").
    __test__("team(t1). team(t2). team(t3). member(1,t1). member(1,t2). member(2,t2). member(3,t3).",
             "includes(t2,t1).").

    superset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S) : in_set(X,S').
__end__.

__template__("@dumbo/strict subsets").
    __doc__("Add to subset/2 the sets (encoded by set/1 and in_set/2) that are in strict subset relationship.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "Element belongs to Set").
    __output__("subset", 2, "S-S' if every element of S is in S', and S' has some element not in S").
    __example__("__apply_template__(\"@dumbo/strict subsets\", (set, team), (in_set, member), (subset, strictly_included_in)).").
    __test__("team(t1). team(t2). team(t3). team(t4). member(1,t1). member(1,t2). member(2,t2). member(3,t3). member(1,t4).",
             "strictly_included_in(t1,t2). strictly_included_in(t4,t2).").

    subset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S') : in_set(X,S);
        in_set(Y,S'), not in_set(Y,S).
__end__.

__template__("@dumbo/strict supersets").
    __doc__("Add to superset/2 the sets (encoded by set/1 and in_set/2) that are in strict superset relationship.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "Element belongs to Set").
    __output__("superset", 2, "S-S' if every element of S' is in S, and S has some element not in S'").
    __example__("__apply_template__(\"@dumbo/strict supersets\", (set, team), (in_set, member), (superset, strictly_includes)).").
    __test__("team(t1). team(t2). team(t3). team(t4). member(1,t1). member(1,t2). member(2,t2). member(3,t3). member(1,t4).",
             "strictly_includes(t2,t1). strictly_includes(t2,t4).").

    superset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S) : in_set(X,S');
        in_set(Y,S), not in_set(Y,S').
__end__.

__template__("@dumbo/equal sets").
    __doc__("Add to equals/2 the sets (encoded by set/1 and in_set/2) with the same elements.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "Element belongs to Set").
    __output__("equals", 2, "S-S' if S < S' (as IDs) and they have the same elements").
    __example__("__apply_template__(\"@dumbo/equal sets\", (set, team), (in_set, member), (equals, same_members)).").
    __test__("team(t1). team(t2). team(t3). member(1,t1). member(1,t2). member(2,t3).", "same_members(t1,t2).").

    equals(S,S') :- set(S), set(S'), S < S';
        in_set(X,S) : in_set(X,S');
        in_set(X,S') : in_set(X,S).
__end__.

__template__("@dumbo/discard duplicate sets").
    __doc__("Add to unique/1 one set (encoded by set/1 and in_set/2) for each group of sets with the same elements, namely the one with the largest ID (according to natural order of IDs).").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "Element belongs to Set").
    __output__("unique", 1, "the largest set ID of each group of sets with the same elements").
    __example__("__apply_template__(\"@dumbo/discard duplicate sets\", (set, team), (in_set, member), (unique, distinct_team)).").
    __test__("team(t1). team(t2). team(t3). member(1,t1). member(1,t2). member(2,t3).", "distinct_team(t2). distinct_team(t3).").

    __apply_template__("@dumbo/equal sets", (equals, __equals)).
    unique(S) :- set(S), not __equals(S,_).
__end__.

__template__("@dumbo/exactly one per group").
    __doc__(
        "Require that every group in `group/1` contains exactly one selected element (`selected/1`), where `in_group/2` gives the elements of each group.",
        "Elements and groups can be tuples, e.g. `in_group((R,C),R)` for the cells of row R; a group without selected elements makes the program inconsistent.",
        "Typical uses: one queen per row, one value per cell, one entry per row/value of a Latin square."
    ).
    __topic__("sets and counting").
    __input__("group", 1, "the groups").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("selected", 1, "the selected elements, usually guessed").
    __example__("__apply_template__(\"@dumbo/exactly one per group\", (group, row), (in_group, cell_in_row), (selected, queen)).").
    __test__("row(1). cell_in_row((1,1),1). cell_in_row((1,2),1). queen((1,2)).", "SAT").
    __test__("row(1). cell_in_row((1,1),1). cell_in_row((1,2),1). queen((1,1)). queen((1,2)).", "UNSAT").
    __test__("row(1). cell_in_row((1,1),1). cell_in_row((1,2),1).", "UNSAT").

    :- group(G), #count{E : in_group(E,G), selected(E)} != 1.
__end__.

__template__("@dumbo/at most one per group").
    __doc__(
        "Require that every group (given by `in_group/2`) contains at most one selected element (`selected/1`).",
        "Elements and groups can be tuples, e.g. `in_group((R,C),R-C)` for the cells of a diagonal.",
        "Typical uses: at most one queen per diagonal, no two equal values in a line."
    ).
    __topic__("sets and counting").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("selected", 1, "the selected elements, usually guessed").
    __example__("__apply_template__(\"@dumbo/at most one per group\", (in_group, cell_in_diagonal), (selected, queen)).").
    __test__("cell_in_diagonal((1,1),0). cell_in_diagonal((2,2),0). queen((1,1)).", "SAT").
    __test__("cell_in_diagonal((1,1),0). cell_in_diagonal((2,2),0). queen((1,1)). queen((2,2)).", "UNSAT").

    __group(G) :- in_group(_,G).
    :- __group(G), #count{E : in_group(E,G), selected(E)} > 1.
__end__.

__template__("@dumbo/set union").
    __doc__("Compute the union (`in_union/3`) of every pair of sets encoded by `set/1` and `in_set/2`.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "(Element,Set)").
    __output__("in_union", 3, "(Set1,Set2,Element) for each element of Set1 or Set2").
    __example__("__apply_template__(\"@dumbo/set union\", (set, team), (in_set, member), (in_union, member_of_either)).").
    __test__("team(t1). team(t2). member(a,t1). member(b,t2).",
             "member_of_either(t1,t1,a). member_of_either(t2,t2,b). member_of_either(t1,t2,a). member_of_either(t1,t2,b). member_of_either(t2,t1,a). member_of_either(t2,t1,b).").

    in_union(S1,S2,E) :- in_set(E,S1), set(S1), set(S2).
    in_union(S1,S2,E) :- in_set(E,S2), set(S1), set(S2).
__end__.

__template__("@dumbo/set intersection").
    __doc__("Compute the intersection (`in_intersection/3`) of every pair of sets encoded by `set/1` and `in_set/2`.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "(Element,Set)").
    __output__("in_intersection", 3, "(Set1,Set2,Element) for each element of both Set1 and Set2").
    __example__("__apply_template__(\"@dumbo/set intersection\", (set, team), (in_set, member), (in_intersection, member_of_both)).").
    __test__("team(t1). team(t2). member(a,t1). member(b,t1). member(b,t2).",
             "member_of_both(t1,t1,a). member_of_both(t1,t1,b). member_of_both(t2,t2,b). member_of_both(t1,t2,b). member_of_both(t2,t1,b).").

    in_intersection(S1,S2,E) :- in_set(E,S1), in_set(E,S2), set(S1), set(S2).
__end__.

__template__("@dumbo/set difference").
    __doc__("Compute the difference (`in_difference/3`) of every pair of sets encoded by `set/1` and `in_set/2`.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "(Element,Set)").
    __output__("in_difference", 3, "(Set1,Set2,Element) for each element of Set1 not in Set2").
    __example__("__apply_template__(\"@dumbo/set difference\", (set, team), (in_set, member), (in_difference, only_in_first)).").
    __test__("team(t1). team(t2). member(a,t1). member(b,t1). member(b,t2).", "only_in_first(t1,t2,a).").

    in_difference(S1,S2,E) :- in_set(E,S1), set(S1), set(S2), not in_set(E,S2).
__end__.

__template__("@dumbo/set cardinality").
    __doc__("Compute the number of elements (`cardinality/2`) of every set encoded by `set/1` and `in_set/2`; empty sets have cardinality 0.").
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "(Element,Set)").
    __output__("cardinality", 2, "(Set,Number of elements)").
    __example__("__apply_template__(\"@dumbo/set cardinality\", (set, team), (in_set, member), (cardinality, team_size)).").
    __test__("team(t1). team(t2). member(a,t1). member(b,t1).", "team_size(t1,2). team_size(t2,0).").

    cardinality(S,N) :- set(S), N = #count{E : in_set(E,S)}.
__end__.

__template__("@dumbo/disjoint sets").
    __doc__(
        "Add to `disjoint/2` the pairs of distinct sets (encoded by `set/1` and `in_set/2`) without common elements.",
        "To require pairwise disjoint sets: `:- set(S1), set(S2), S1 < S2, not disjoint(S1,S2).`."
    ).
    __topic__("sets and counting").
    __input__("set", 1, "the set IDs").
    __input__("in_set", 2, "(Element,Set)").
    __output__("disjoint", 2, "(Set1,Set2), in both orders, if Set1 and Set2 share no element").
    __example__("__apply_template__(\"@dumbo/disjoint sets\", (set, team), (in_set, member), (disjoint, no_shared_member)).").
    __test__("team(t1). team(t2). team(t3). member(a,t1). member(a,t2). member(b,t3).",
             "no_shared_member(t1,t3). no_shared_member(t3,t1). no_shared_member(t2,t3). no_shared_member(t3,t2).").

    __overlap(S1,S2) :- in_set(E,S1), in_set(E,S2), S1 != S2.
    disjoint(S1,S2) :- set(S1), set(S2), S1 != S2, not __overlap(S1,S2).
__end__.

__template__("@dumbo/exact cover").
    __doc__(
        "Require the sets in `selected/1` to form an exact cover of `element/1`: every element belongs to exactly one selected set (`in_set/2`).",
        "`selected/1` is usually guessed, e.g. `{selected(S) : set(S)}.`."
    ).
    __topic__("sets and counting").
    __input__("element", 1, "the elements to cover").
    __input__("in_set", 2, "(Element,Set)").
    __input__("selected", 1, "the selected sets").
    __example__("__apply_template__(\"@dumbo/exact cover\", (element, cell), (in_set, covers), (selected, placed)).").
    __test__("cell(1..3). covers(1,a). covers(2,a). covers(2,b). covers(3,c). placed(a). placed(c).", "SAT").
    __test__("cell(1..3). covers(1,a). covers(2,a). covers(2,b). covers(3,c). placed(a). placed(b). placed(c).", "UNSAT").

    __contains(S,E) :- in_set(E,S).
    __apply_template__("@dumbo/exactly one per group", (group, element), (in_group, __contains)).
__end__.

__template__("@dumbo/set cover").
    __doc__(
        "Require the sets in `selected/1` to cover `element/1`: every element belongs to at least one selected set (`in_set/2`).",
        "`selected/1` is usually guessed, possibly with `#minimize`."
    ).
    __topic__("sets and counting").
    __input__("element", 1, "the elements to cover").
    __input__("in_set", 2, "(Element,Set)").
    __input__("selected", 1, "the selected sets").
    __example__("__apply_template__(\"@dumbo/set cover\", (element, skill), (in_set, has_skill), (selected, hired)).").
    __test__("skill(java). skill(sql). has_skill(java,ann). has_skill(sql,bob). hired(ann). hired(bob).", "SAT").
    __test__("skill(java). skill(sql). has_skill(java,ann). has_skill(sql,bob). hired(ann).", "UNSAT").

    __covered(E) :- in_set(E,S), selected(S).
    :- element(E), not __covered(E).
__end__.

__template__("@dumbo/exactly k per group").
    __doc__(
        "Require that every group with a quota (`quota(Group,K)`) contains exactly K selected elements (`selected/1`), where `in_group/2` gives the elements of each group.",
        "Groups without a quota are not constrained; for the same K everywhere write e.g. `quota(R,2) :- row(R).`.",
        "Typical uses: Star Battle (two stars per row, column and region), clue counts."
    ).
    __topic__("sets and counting").
    __input__("quota", 2, "(Group,K)").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("selected", 1, "the selected elements, usually guessed").
    __example__("__apply_template__(\"@dumbo/exactly k per group\", (quota, stars), (in_group, cell_in_row), (selected, star)).").
    __test__("stars(1,2). cell_in_row((1,1..3),1). star((1,1)). star((1,3)).", "SAT").
    __test__("stars(1,2). cell_in_row((1,1..3),1). star((1,1)).", "UNSAT").

    :- quota(G,K), #count{E : in_group(E,G), selected(E)} != K.
__end__.

__template__("@dumbo/at least k per group").
    __doc__(
        "Require that every group with a quota (`quota(Group,K)`) contains at least K selected elements (`selected/1`), where `in_group/2` gives the elements of each group.",
        "Groups without a quota are not constrained."
    ).
    __topic__("sets and counting").
    __input__("quota", 2, "(Group,K)").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("selected", 1, "the selected elements, usually guessed").
    __example__("__apply_template__(\"@dumbo/at least k per group\", (quota, min_staff), (in_group, works_in), (selected, on_duty)).").
    __test__("min_staff(day,2). works_in(ann,day). works_in(bob,day). works_in(cid,day). on_duty(ann). on_duty(bob). on_duty(cid).", "SAT").
    __test__("min_staff(day,2). works_in(ann,day). works_in(bob,day). on_duty(ann).", "UNSAT").

    :- quota(G,K), #count{E : in_group(E,G), selected(E)} < K.
__end__.

__template__("@dumbo/at most k per group").
    __doc__(
        "Require that every group with a quota (`quota(Group,K)`) contains at most K selected elements (`selected/1`), where `in_group/2` gives the elements of each group.",
        "Groups without a quota are not constrained."
    ).
    __topic__("sets and counting").
    __input__("quota", 2, "(Group,K)").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("selected", 1, "the selected elements, usually guessed").
    __example__("__apply_template__(\"@dumbo/at most k per group\", (quota, seats), (in_group, wants), (selected, admitted)).").
    __test__("seats(c1,1). wants(ann,c1). wants(bob,c1). admitted(ann).", "SAT").
    __test__("seats(c1,1). wants(ann,c1). wants(bob,c1). admitted(ann). admitted(bob).", "UNSAT").

    :- quota(G,K), #count{E : in_group(E,G), selected(E)} > K.
__end__.

__template__("@dumbo/count per group").
    __doc__(
        "Count (`count/2`) the elements of each group, where `in_group/2` gives the elements of each group.",
        "Groups without elements are not reported."
    ).
    __topic__("sets and counting").
    __input__("in_group", 2, "Element belongs to Group").
    __output__("count", 2, "(Group,Number of elements)").
    __example__("__apply_template__(\"@dumbo/count per group\", (in_group, enrolled), (count, class_size)).").
    __test__("enrolled(ann,math). enrolled(bob,math). enrolled(ann,art).", "class_size(math,2). class_size(art,1).").

    __group(G) :- in_group(_,G).
    count(G,N) :- __group(G), N = #count{E : in_group(E,G)}.
__end__.

__template__("@dumbo/sum per group").
    __doc__(
        "Sum (`sum/2`) the weights (`weight/2`) of the elements of each group, where `in_group/2` gives the elements of each group.",
        "Elements without a weight count 0; groups without elements are not reported."
    ).
    __topic__("sets and counting").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("weight", 2, "(Element,Weight), integer weights").
    __output__("sum", 2, "(Group,Sum of the weights of its elements)").
    __example__("__apply_template__(\"@dumbo/sum per group\", (in_group, packed_in), (weight, kg), (sum, load)).").
    __test__("packed_in(a,box1). packed_in(b,box1). packed_in(c,box2). kg(a,3). kg(b,4). kg(c,1).", "load(box1,7). load(box2,1).").

    __group(G) :- in_group(_,G).
    sum(G,S) :- __group(G), S = #sum{W,E : in_group(E,G), weight(E,W)}.
__end__.

__template__("@dumbo/min and max per group").
    __doc__(
        "Compute the minimum (`min/2`) and maximum (`max/2`) value (`value/2`) of the elements of each group, where `in_group/2` gives the elements of each group.",
        "Groups whose elements have no value are not reported."
    ).
    __topic__("sets and counting").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("value", 2, "(Element,Value)").
    __output__("min", 2, "(Group,Smallest value)").
    __output__("max", 2, "(Group,Largest value)").
    __example__("__apply_template__(\"@dumbo/min and max per group\", (in_group, in_class), (value, height), (min, shortest), (max, tallest)).").
    __test__("in_class(ann,a). in_class(bob,a). in_class(cid,b). height(ann,160). height(bob,180). height(cid,170).",
             "shortest(a,160). tallest(a,180). shortest(b,170). tallest(b,170).").

    __valued(G) :- in_group(E,G), value(E,_).
    min(G,M) :- __valued(G), M = #min{V : in_group(E,G), value(E,V)}.
    max(G,M) :- __valued(G), M = #max{V : in_group(E,G), value(E,V)}.
__end__.

__template__("@dumbo/argmax per group").
    __doc__(
        "Add to `argmax/2` the elements with the largest value (`value/2`) in each group, where `in_group/2` gives the elements of each group.",
        "Ties are all reported; for the smallest value, negate it, e.g. `neg(E,-V) :- cost(E,V).`."
    ).
    __topic__("sets and counting").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("value", 2, "(Element,Value)").
    __output__("argmax", 2, "(Group,Element) for the elements with the largest value in Group").
    __example__("__apply_template__(\"@dumbo/argmax per group\", (in_group, in_class), (value, score), (argmax, best)).").
    __test__("in_class(ann,a). in_class(bob,a). in_class(cid,a). score(ann,7). score(bob,9). score(cid,9).", "best(a,bob). best(a,cid).").

    __apply_template__("@dumbo/min and max per group", (max, __max), (min, __min)).
    argmax(G,E) :- in_group(E,G), value(E,V), __max(G,V).
__end__.

__template__("@dumbo/capacity per group").
    __doc__(
        "Require that the weights (`weight/2`) of the elements of each group with a capacity (`capacity(Group,C)`) sum to at most C, where `in_group/2` gives the elements of each group.",
        "Typical uses: bin packing and knapsack, with `in_group/2` guessed."
    ).
    __topic__("sets and counting").
    __input__("capacity", 2, "(Group,Capacity)").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("weight", 2, "(Element,Weight), integer weights").
    __example__("__apply_template__(\"@dumbo/capacity per group\", (capacity, max_kg), (in_group, packed_in), (weight, kg)).").
    __test__("max_kg(box,10). packed_in(a,box). packed_in(b,box). kg(a,4). kg(b,6).", "SAT").
    __test__("max_kg(box,10). packed_in(a,box). packed_in(b,box). kg(a,4). kg(b,7).", "UNSAT").

    :- capacity(G,C), #sum{W,E : in_group(E,G), weight(E,W)} > C.
__end__.

__template__("@dumbo/guess subset").
    __doc__(
        "Guess a subset (`selected/1`) of the elements in `element/1`, optionally with at least `min_size/1` and at most `max_size/1` elements."
    ).
    __topic__("sets and counting").
    __input__("element", 1, "the elements").
    __input__("min_size", 1, "optional lower bound on the number of selected elements").
    __input__("max_size", 1, "optional upper bound on the number of selected elements").
    __output__("selected", 1, "the guessed subset").
    __example__("__apply_template__(\"@dumbo/guess subset\", (element, candidate), (max_size, seats), (selected, elected)).").
    __test__("candidate(a). candidate(b). seats(1). elected(a).", "elected(a).").
    __test__("candidate(a). candidate(b). seats(1). elected(a). elected(b).", "UNSAT").
    __test__("candidate(a). candidate(b). min_size(2).", "elected(a). elected(b).").

    {selected(X) : element(X)}.
    :- min_size(N), #count{X : selected(X)} < N.
    :- max_size(N), #count{X : selected(X)} > N.
__end__.

__template__("@dumbo/subset sum").
    __doc__(
        "Guess a subset (`selected/1`) of the elements with a value (`value(Element,V)`) whose values sum to `target/1`.",
        "Values must be integers."
    ).
    __topic__("sets and counting").
    __input__("value", 2, "(Element,Value)").
    __input__("target", 1, "the required sum").
    __output__("selected", 1, "the guessed subset").
    __example__("__apply_template__(\"@dumbo/subset sum\", (value, coin), (target, price), (selected, paid)).").
    __test__("coin(c1,5). coin(c2,2). coin(c3,1). price(6).", "paid(c1). paid(c3).").
    __test__("coin(c1,5). coin(c2,2). price(4).", "UNSAT").

    {selected(X) : value(X,_)}.
    :- target(T), #sum{V,X : selected(X), value(X,V)} != T.
__end__.

__template__("@dumbo/all different per group").
    __doc__(
        "Require the elements of each group (`in_group/2`) to have pairwise different values (`assign(Element,Value)`).",
        "Typical uses: Kakuro and Killer Sudoku cages, irregular Sudoku regions. Unlike `@dumbo/at most one per group`, it compares values, not selections."
    ).
    __topic__("sets and counting").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("assign", 2, "(Element,Value)").
    __example__("__apply_template__(\"@dumbo/all different per group\", (in_group, in_cage), (assign, digit)).").
    __test__("in_cage(c1,k). in_cage(c2,k). digit(c1,3). digit(c2,4).", "SAT").
    __test__("in_cage(c1,k). in_cage(c2,k). digit(c1,3). digit(c2,3).", "UNSAT").

    :- in_group(E1,G), in_group(E2,G), E1 < E2, assign(E1,V), assign(E2,V).
__end__.

__template__("@dumbo/sum per group equals target").
    __doc__(
        "Require the values (`assign(Element,Value)`) of the elements of each group with a target (`target(Group,Sum)`) to sum to Sum, where `in_group/2` gives the elements of each group.",
        "Values must be integers. Typical uses: Kakuro runs and Killer Sudoku cages (with `@dumbo/all different per group`)."
    ).
    __topic__("sets and counting").
    __input__("target", 2, "(Group,Sum)").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("assign", 2, "(Element,Value)").
    __example__("__apply_template__(\"@dumbo/sum per group equals target\", (target, cage_sum), (in_group, in_cage), (assign, digit)).").
    __test__("cage_sum(k,7). in_cage(c1,k). in_cage(c2,k). digit(c1,3). digit(c2,4).", "SAT").
    __test__("cage_sum(k,8). in_cage(c1,k). in_cage(c2,k). digit(c1,3). digit(c2,4).", "UNSAT").

    :- target(G,S), #sum{V,E : in_group(E,G), assign(E,V)} != S.
__end__.

__template__("@dumbo/all equal per group").
    __doc__(
        "Require the elements of each group (`in_group/2`) to have the same value (`assign(Element,Value)`).",
        "Typical uses: all border elements of an area share a colour, all tasks of a batch on the same machine. See `@dumbo/all different per group` for the opposite."
    ).
    __topic__("sets and counting").
    __input__("in_group", 2, "Element belongs to Group").
    __input__("assign", 2, "(Element,Value)").
    __example__("__apply_template__(\"@dumbo/all equal per group\", (in_group, in_batch), (assign, machine)).").
    __test__("in_batch(j1,b). in_batch(j2,b). machine(j1,m1). machine(j2,m1).", "SAT").
    __test__("in_batch(j1,b). in_batch(j2,b). machine(j1,m1). machine(j2,m2).", "UNSAT").

    __value(G,V) :- in_group(E,G), assign(E,V).
    :- __value(G,V1), __value(G,V2), V1 < V2.
__end__.
