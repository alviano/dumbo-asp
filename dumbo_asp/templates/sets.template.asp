__template__("@dumbo/subsets").
    __doc__("Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in subset relationship.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set), "Element belongs to Set").
    __output__(subset(S,S'), "S-S' if S != S' (as IDs) and every element of S is in S'; sets with equal elements are subsets of each other").

    __example__.
        team(t1). team(t2). team(t3).
        member(1,t1). member(1,t2). member(2,t2). member(3,t3).
        __apply_template__("@dumbo/subsets", (set, team), (in_set, member), (subset, included_in)).
        __expect_model__(included_in(t1,t2)).
    __end_example__.

    __test__("subsets").
        in_set(1,s1). in_set(1,s2). in_set(2,s2). in_set(1,s3). in_set(2,s3).
        __apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
        __apply_template__("@dumbo/subsets").
        __expect_model__(subset(s1,s2), subset(s1,s3), subset(s2,s3), subset(s3,s2)).
    __end_test__.

    __test__("empty sets").
        set(s0). set(s1). set(s2).
        in_set(1,s2).
        __apply_template__("@dumbo/subsets").
        __expect_model__(subset(s0,s1), subset(s1,s0), subset(s0,s2), subset(s1,s2)).
    __end_test__.

    subset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S') : in_set(X,S).
__end__.

__template__("@dumbo/supersets").
    __doc__("Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in superset relationship.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set), "Element belongs to Set").
    __output__(superset(S,S'), "S-S' if S != S' (as IDs) and every element of S' is in S; sets with equal elements are supersets of each other").

    __example__.
        team(t1). team(t2). team(t3).
        member(1,t1). member(1,t2). member(2,t2). member(3,t3).
        __apply_template__("@dumbo/supersets", (set, team), (in_set, member), (superset, includes)).
        __expect_model__(includes(t2,t1)).
    __end_example__.

    __test__("supersets").
        in_set(1,s1). in_set(1,s2). in_set(2,s2). in_set(1,s3). in_set(2,s3).
        __apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
        __apply_template__("@dumbo/supersets").
        __expect_model__(superset(s2,s1), superset(s2,s3), superset(s3,s1), superset(s3,s2)).
    __end_test__.

    superset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S) : in_set(X,S').
__end__.

__template__("@dumbo/strict subsets").
    __doc__("Add to `subset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict subset relationship.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set), "Element belongs to Set").
    __output__(subset(S,S'), "S-S' if every element of S is in S', and S' has some element not in S").

    __example__.
        team(t1). team(t2). team(t3). team(t4).
        member(1,t1). member(1,t2). member(2,t2). member(3,t3). member(1,t4).
        __apply_template__("@dumbo/strict subsets", (set, team), (in_set, member), (subset, strictly_included_in)).
        __expect_model__(strictly_included_in(t1,t2), strictly_included_in(t4,t2)).
    __end_example__.

    __test__("strict subsets").
        in_set(1,s1). in_set(1,s2). in_set(2,s2). in_set(1,s3). in_set(2,s3).
        __apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
        __apply_template__("@dumbo/strict subsets").
        __expect_model__(subset(s1,s2), subset(s1,s3)).
    __end_test__.

    __test__("disjoint sets").
        in_set(2,s4). in_set(1,s5). in_set(3,s5).
        __apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
        __apply_template__("@dumbo/strict subsets").
        __expect_model__.
        __project__(subset).
    __end_test__.

    subset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S') : in_set(X,S);
        in_set(Y,S'), not in_set(Y,S).
__end__.

__template__("@dumbo/strict supersets").
    __doc__("Add to `superset/2` the pairs of sets (encoded by `set/1` and `in_set/2`) in strict superset relationship.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set), "Element belongs to Set").
    __output__(superset(S,S'), "S-S' if every element of S' is in S, and S has some element not in S'").

    __example__.
        team(t1). team(t2). team(t3). team(t4).
        member(1,t1). member(1,t2). member(2,t2). member(3,t3). member(1,t4).
        __apply_template__("@dumbo/strict supersets", (set, team), (in_set, member), (superset, strictly_includes)).
        __expect_model__(strictly_includes(t2,t1), strictly_includes(t2,t4)).
    __end_example__.

    __test__("strict supersets").
        in_set(1,s1). in_set(1,s2). in_set(2,s2). in_set(1,s3). in_set(2,s3).
        __apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
        __apply_template__("@dumbo/strict supersets").
        __expect_model__(superset(s2,s1), superset(s3,s1)).
    __end_test__.

    __test__("disjoint sets").
        in_set(2,s4). in_set(1,s5). in_set(3,s5).
        __apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
        __apply_template__("@dumbo/strict supersets").
        __expect_model__.
        __project__(superset).
    __end_test__.

    superset(S,S') :- set(S), set(S'), S != S';
        in_set(X,S) : in_set(X,S');
        in_set(Y,S), not in_set(Y,S').
__end__.

__template__("@dumbo/equal sets").
    __doc__("Add to `equals/2` the pairs of sets (encoded by `set/1` and `in_set/2`) with the same elements.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set), "Element belongs to Set").
    __output__(equals(S,S'), "S-S' if S < S' (as IDs) and they have the same elements").

    __example__.
        team(t1). team(t2). team(t3).
        member(1,t1). member(1,t2). member(2,t3).
        __apply_template__("@dumbo/equal sets", (set, team), (in_set, member), (equals, same_members)).
        __expect_model__(same_members(t1,t2)).
    __end_example__.

    __test__("empty sets").
        team(t1). team(t2). team(t3).
        member(1,t3).
        __apply_template__("@dumbo/equal sets", (set, team), (in_set, member), (equals, same_members)).
        __expect_model__(same_members(t1,t2)).
    __end_test__.

    equals(S,S') :- set(S), set(S'), S < S';
        in_set(X,S) : in_set(X,S');
        in_set(X,S') : in_set(X,S).
__end__.

__template__("@dumbo/discard duplicate sets").
    __doc__("Add to `unique/1` one set (encoded by `set/1` and `in_set/2`) for each group of sets with the same elements, namely the one with the largest ID (according to the natural order of IDs).").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set), "Element belongs to Set").
    __output__(unique, 1, "the largest set ID of each group of sets with the same elements").

    __example__.
        team(t1). team(t2). team(t3).
        member(1,t1). member(1,t2). member(2,t3).
        __apply_template__("@dumbo/discard duplicate sets", (set, team), (in_set, member), (unique, distinct_team)).
        __expect_model__(distinct_team(t2), distinct_team(t3)).
    __end_example__.

    __test__("one set per content").
        in_set(1,s1). in_set(2,s1). in_set(3,s1). in_set(1,s2). in_set(2,s2). in_set(3,s2). in_set(1,s3). in_set(2,s3).
        __apply_template__("@dumbo/collect argument 2 of 2", (input, in_set), (output, set)).
        __apply_template__("@dumbo/discard duplicate sets").
        __expect_model__(unique(s2), unique(s3)).
    __end_test__.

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
    __input__(group, 1, "the groups").
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(selected, 1, "the selected elements, usually guessed").

    __example__.
        row(1).
        cell_in_row((1,1),1). cell_in_row((1,2),1).
        queen((1,2)).
        __apply_template__("@dumbo/exactly one per group", (group, row), (in_group, cell_in_row), (selected, queen)).
        __expect__(sat).
    __end_example__.

    __test__.
        row(1).
        cell_in_row((1,1),1). cell_in_row((1,2),1).
        queen((1,1)). queen((1,2)).
        __apply_template__("@dumbo/exactly one per group", (group, row), (in_group, cell_in_row), (selected, queen)).
        __expect__(unsat).
    __end_test__.

    __test__.
        row(1).
        cell_in_row((1,1),1). cell_in_row((1,2),1).
        __apply_template__("@dumbo/exactly one per group", (group, row), (in_group, cell_in_row), (selected, queen)).
        __expect__(unsat).
    __end_test__.

    __test__("4 queens, with at most one per group").
        cell((R,C)) :- R = 1..4, C = 1..4.
        {queen(X) : cell(X)}.
        row(R) :- R = 1..4.
        col(C) :- C = 1..4.
        in_row((R,C),R) :- cell((R,C)).
        in_col((R,C),C) :- cell((R,C)).
        in_diagonal((R,C),(d,R-C)) :- cell((R,C)).
        in_diagonal((R,C),(a,R+C)) :- cell((R,C)).
        __apply_template__("@dumbo/exactly one per group", (group, row), (in_group, in_row), (selected, queen)).
        __apply_template__("@dumbo/exactly one per group", (group, col), (in_group, in_col), (selected, queen)).
        __apply_template__("@dumbo/at most one per group", (in_group, in_diagonal), (selected, queen)).
        __project__(queen).
        __expect_models__(2).
        __expect_possible__(queen((1,2)), queen((2,4)), queen((3,1)), queen((4,3))).
        __expect_possible__(queen((1,3)), queen((2,1)), queen((3,4)), queen((4,2))).
    __end_test__.

    :- group(G), #count{E : in_group(E,G), selected(E)} != 1.
__end__.

__template__("@dumbo/at most one per group").
    __doc__(
        "Require that every group (given by `in_group/2`) contains at most one selected element (`selected/1`).",
        "Elements and groups can be tuples, e.g. `in_group((R,C),R-C)` for the cells of a diagonal.",
        "Typical uses: at most one queen per diagonal, no two equal values in a line."
    ).
    __topic__("sets and counting").
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(selected, 1, "the selected elements, usually guessed").

    __example__.
        cell_in_diagonal((1,1),0). cell_in_diagonal((2,2),0).
        queen((1,1)).
        __apply_template__("@dumbo/at most one per group", (in_group, cell_in_diagonal), (selected, queen)).
        __expect__(sat).
    __end_example__.

    __test__.
        cell_in_diagonal((1,1),0). cell_in_diagonal((2,2),0).
        queen((1,1)). queen((2,2)).
        __apply_template__("@dumbo/at most one per group", (in_group, cell_in_diagonal), (selected, queen)).
        __expect__(unsat).
    __end_test__.

    __group(G) :- in_group(_,G).
    :- __group(G), #count{E : in_group(E,G), selected(E)} > 1.
__end__.

__template__("@dumbo/set union").
    __doc__("Compute the union (`in_union/3`) of every pair of sets encoded by `set/1` and `in_set/2`.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set)).
    __output__(in_union(Set1,Set2,Element), "for each element of Set1 or Set2").

    __example__.
        team(t1). team(t2).
        member(a,t1). member(b,t2).
        __apply_template__("@dumbo/set union", (set, team), (in_set, member), (in_union, member_of_either)).
        __expect_model__(member_of_either(t1,t1,a), member_of_either(t2,t2,b), member_of_either(t1,t2,a),
            member_of_either(t1,t2,b), member_of_either(t2,t1,a), member_of_either(t2,t1,b)).
    __end_example__.

    __test__("an empty set").
        team(t1). team(t2).
        member(a,t1).
        __apply_template__("@dumbo/set union", (set, team), (in_set, member), (in_union, member_of_either)).
        __expect_model__(member_of_either(t1,t1,a), member_of_either(t1,t2,a), member_of_either(t2,t1,a)).
    __end_test__.

    in_union(S1,S2,E) :- in_set(E,S1), set(S1), set(S2).
    in_union(S1,S2,E) :- in_set(E,S2), set(S1), set(S2).
__end__.

__template__("@dumbo/set intersection").
    __doc__("Compute the intersection (`in_intersection/3`) of every pair of sets encoded by `set/1` and `in_set/2`.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set)).
    __output__(in_intersection(Set1,Set2,Element), "for each element of both Set1 and Set2").

    __example__.
        team(t1). team(t2).
        member(a,t1). member(b,t1). member(b,t2).
        __apply_template__("@dumbo/set intersection", (set, team), (in_set, member), (in_intersection, member_of_both)).
        __expect_model__(member_of_both(t1,t1,a), member_of_both(t1,t1,b), member_of_both(t2,t2,b),
            member_of_both(t1,t2,b), member_of_both(t2,t1,b)).
    __end_example__.

    __test__("disjoint sets").
        team(t1). team(t2).
        member(a,t1). member(b,t2).
        __apply_template__("@dumbo/set intersection", (set, team), (in_set, member), (in_intersection, member_of_both)).
        __expect_model__(member_of_both(t1,t1,a), member_of_both(t2,t2,b)).
    __end_test__.

    in_intersection(S1,S2,E) :- in_set(E,S1), in_set(E,S2), set(S1), set(S2).
__end__.

__template__("@dumbo/set difference").
    __doc__("Compute the difference (`in_difference/3`) of every pair of sets encoded by `set/1` and `in_set/2`.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set)).
    __output__(in_difference(Set1,Set2,Element), "for each element of Set1 not in Set2").

    __example__.
        team(t1). team(t2).
        member(a,t1). member(b,t1). member(b,t2).
        __apply_template__("@dumbo/set difference", (set, team), (in_set, member), (in_difference, only_in_first)).
        __expect_model__(only_in_first(t1,t2,a)).
    __end_example__.

    __test__("equal sets and an empty set").
        team(t1). team(t2). team(t3).
        member(a,t1). member(a,t2).
        __apply_template__("@dumbo/set difference", (set, team), (in_set, member), (in_difference, only_in_first)).
        __expect_model__(only_in_first(t1,t3,a), only_in_first(t2,t3,a)).
    __end_test__.

    in_difference(S1,S2,E) :- in_set(E,S1), set(S1), set(S2), not in_set(E,S2).
__end__.

__template__("@dumbo/set cardinality").
    __doc__("Compute the number of elements (`cardinality/2`) of every set encoded by `set/1` and `in_set/2`; empty sets have cardinality 0.").
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set)).
    __output__(cardinality(Set,Count), "Count is the number of elements").

    __example__.
        team(t1). team(t2).
        member(a,t1). member(b,t1).
        __apply_template__("@dumbo/set cardinality", (set, team), (in_set, member), (cardinality, team_size)).
        __expect_model__(team_size(t1,2), team_size(t2,0)).
    __end_example__.

    __test__("shared elements").
        team(t1). team(t2). team(t3).
        member(a,t1). member(a,t2).
        __apply_template__("@dumbo/set cardinality", (set, team), (in_set, member), (cardinality, team_size)).
        __expect_model__(team_size(t1,1), team_size(t2,1), team_size(t3,0)).
    __end_test__.

    cardinality(S,N) :- set(S), N = #count{E : in_set(E,S)}.
__end__.

__template__("@dumbo/disjoint sets").
    __doc__(
        "Add to `disjoint/2` the pairs of distinct sets (encoded by `set/1` and `in_set/2`) without common elements.",
        "To require pairwise disjoint sets: `:- set(S1), set(S2), S1 < S2, not disjoint(S1,S2).`."
    ).
    __topic__("sets and counting").
    __input__(set, 1, "the set IDs").
    __input__(in_set(Element,Set)).
    __output__(disjoint(Set1,Set2), "in both orders, if Set1 and Set2 share no element").

    __example__.
        team(t1). team(t2). team(t3).
        member(a,t1). member(a,t2). member(b,t3).
        __apply_template__("@dumbo/disjoint sets", (set, team), (in_set, member), (disjoint, no_shared_member)).
        __expect_model__(no_shared_member(t1,t3), no_shared_member(t3,t1), no_shared_member(t2,t3),
            no_shared_member(t3,t2)).
    __end_example__.

    __test__("an empty set").
        team(t1). team(t2). team(t3).
        member(a,t1). member(a,t2).
        __apply_template__("@dumbo/disjoint sets", (set, team), (in_set, member), (disjoint, no_shared_member)).
        __expect_model__(no_shared_member(t1,t3), no_shared_member(t2,t3), no_shared_member(t3,t1),
            no_shared_member(t3,t2)).
    __end_test__.

    __overlap(S1,S2) :- in_set(E,S1), in_set(E,S2), S1 != S2.
    disjoint(S1,S2) :- set(S1), set(S2), S1 != S2, not __overlap(S1,S2).
__end__.

__template__("@dumbo/exact cover").
    __doc__(
        "Require the sets in `selected/1` to form an exact cover of `element/1`: every element belongs to exactly one selected set (`in_set/2`).",
        "`selected/1` is usually guessed, e.g. `{selected(S) : set(S)}.`."
    ).
    __topic__("sets and counting").
    __input__(element, 1, "the elements to cover").
    __input__(in_set(Element,Set)).
    __input__(selected, 1, "the selected sets").

    __example__.
        cell(1..3).
        covers(1,a). covers(2,a). covers(2,b). covers(3,c).
        placed(a). placed(c).
        __apply_template__("@dumbo/exact cover", (element, cell), (in_set, covers), (selected, placed)).
        __expect__(sat).
    __end_example__.

    __test__.
        cell(1..3).
        covers(1,a). covers(2,a). covers(2,b). covers(3,c).
        placed(a). placed(b). placed(c).
        __apply_template__("@dumbo/exact cover", (element, cell), (in_set, covers), (selected, placed)).
        __expect__(unsat).
    __end_test__.

    __contains(S,E) :- in_set(E,S).
    __apply_template__("@dumbo/exactly one per group", (group, element), (in_group, __contains)).
__end__.

__template__("@dumbo/set cover").
    __doc__(
        "Require the sets in `selected/1` to cover `element/1`: every element belongs to at least one selected set (`in_set/2`).",
        "`selected/1` is usually guessed, possibly with `#minimize`."
    ).
    __topic__("sets and counting").
    __input__(element, 1, "the elements to cover").
    __input__(in_set(Element,Set)).
    __input__(selected, 1, "the selected sets").

    __example__.
        skill(java). skill(sql).
        has_skill(java,ann). has_skill(sql,bob).
        hired(ann). hired(bob).
        __apply_template__("@dumbo/set cover", (element, skill), (in_set, has_skill), (selected, hired)).
        __expect__(sat).
    __end_example__.

    __test__.
        skill(java). skill(sql).
        has_skill(java,ann). has_skill(sql,bob).
        hired(ann).
        __apply_template__("@dumbo/set cover", (element, skill), (in_set, has_skill), (selected, hired)).
        __expect__(unsat).
    __end_test__.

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
    __input__(quota(Group,K)).
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(selected, 1, "the selected elements, usually guessed").

    __example__.
        stars(1,2).
        cell_in_row((1,1..3),1).
        star((1,1)). star((1,3)).
        __apply_template__("@dumbo/exactly k per group", (quota, stars), (in_group, cell_in_row), (selected, star)).
        __expect__(sat).
    __end_example__.

    __test__.
        stars(1,2).
        cell_in_row((1,1..3),1).
        star((1,1)).
        __apply_template__("@dumbo/exactly k per group", (quota, stars), (in_group, cell_in_row), (selected, star)).
        __expect__(unsat).
    __end_test__.

    :- quota(G,K), #count{E : in_group(E,G), selected(E)} != K.
__end__.

__template__("@dumbo/at least k per group").
    __doc__(
        "Require that every group with a quota (`quota(Group,K)`) contains at least K selected elements (`selected/1`), where `in_group/2` gives the elements of each group.",
        "Groups without a quota are not constrained."
    ).
    __topic__("sets and counting").
    __input__(quota(Group,K)).
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(selected, 1, "the selected elements, usually guessed").

    __example__.
        min_staff(day,2).
        works_in(ann,day). works_in(bob,day). works_in(cid,day).
        on_duty(ann). on_duty(bob). on_duty(cid).
        __apply_template__("@dumbo/at least k per group", (quota, min_staff), (in_group, works_in), (selected, on_duty)).
        __expect__(sat).
    __end_example__.

    __test__.
        min_staff(day,2).
        works_in(ann,day). works_in(bob,day).
        on_duty(ann).
        __apply_template__("@dumbo/at least k per group", (quota, min_staff), (in_group, works_in), (selected, on_duty)).
        __expect__(unsat).
    __end_test__.

    :- quota(G,K), #count{E : in_group(E,G), selected(E)} < K.
__end__.

__template__("@dumbo/at most k per group").
    __doc__(
        "Require that every group with a quota (`quota(Group,K)`) contains at most K selected elements (`selected/1`), where `in_group/2` gives the elements of each group.",
        "Groups without a quota are not constrained."
    ).
    __topic__("sets and counting").
    __input__(quota(Group,K)).
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(selected, 1, "the selected elements, usually guessed").

    __example__.
        seats(c1,1).
        wants(ann,c1). wants(bob,c1).
        admitted(ann).
        __apply_template__("@dumbo/at most k per group", (quota, seats), (in_group, wants), (selected, admitted)).
        __expect__(sat).
    __end_example__.

    __test__.
        seats(c1,1).
        wants(ann,c1). wants(bob,c1).
        admitted(ann). admitted(bob).
        __apply_template__("@dumbo/at most k per group", (quota, seats), (in_group, wants), (selected, admitted)).
        __expect__(unsat).
    __end_test__.

    :- quota(G,K), #count{E : in_group(E,G), selected(E)} > K.
__end__.

__template__("@dumbo/count per group").
    __doc__(
        "Count (`count/2`) the elements of each group, where `in_group/2` gives the elements of each group.",
        "Groups without elements are not reported."
    ).
    __topic__("sets and counting").
    __input__(in_group(Element,Group), "Element belongs to Group").
    __output__(count(Group,Count), "Count is the number of elements").

    __example__.
        enrolled(ann,math). enrolled(bob,math). enrolled(ann,art).
        __apply_template__("@dumbo/count per group", (in_group, enrolled), (count, class_size)).
        __expect_model__(class_size(math,2), class_size(art,1)).
    __end_example__.

    __test__("an element in several groups").
        enrolled(ann,math). enrolled(ann,art). enrolled(bob,art). enrolled(cid,art).
        __apply_template__("@dumbo/count per group", (in_group, enrolled), (count, class_size)).
        __expect_model__(class_size(art,3), class_size(math,1)).
    __end_test__.

    __group(G) :- in_group(_,G).
    count(G,N) :- __group(G), N = #count{E : in_group(E,G)}.
__end__.

__template__("@dumbo/sum per group").
    __doc__(
        "Sum (`sum/2`) the weights (`weight/2`) of the elements of each group, where `in_group/2` gives the elements of each group.",
        "Elements without a weight count 0; groups without elements are not reported."
    ).
    __topic__("sets and counting").
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(weight(Element,Weight), "integer weights").
    __output__(sum(Group,Sum), "Sum of the weights of the elements").

    __example__.
        packed_in(a,box1). packed_in(b,box1). packed_in(c,box2).
        kg(a,3). kg(b,4). kg(c,1).
        __apply_template__("@dumbo/sum per group", (in_group, packed_in), (weight, kg), (sum, load)).
        __expect_model__(load(box1,7), load(box2,1)).
    __end_example__.

    __test__("equal and negative weights, and no weight").
        packed_in(a,box1). packed_in(b,box1). packed_in(c,box2). packed_in(d,box3).
        kg(a,3). kg(b,3). kg(d,-2).
        __apply_template__("@dumbo/sum per group", (in_group, packed_in), (weight, kg), (sum, load)).
        __expect_model__(load(box1,6), load(box2,0), load(box3,-2)).
    __end_test__.

    __group(G) :- in_group(_,G).
    sum(G,S) :- __group(G), S = #sum{W,E : in_group(E,G), weight(E,W)}.
__end__.

__template__("@dumbo/min and max per group").
    __doc__(
        "Compute the minimum (`min/2`) and maximum (`max/2`) value (`value/2`) of the elements of each group, where `in_group/2` gives the elements of each group.",
        "Groups whose elements have no value are not reported."
    ).
    __topic__("sets and counting").
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(value(Element,Value)).
    __output__(min(Group,Value), "the smallest value").
    __output__(max(Group,Value), "the largest value").

    __example__.
        in_class(ann,a). in_class(bob,a). in_class(cid,b).
        stature(ann,160). stature(bob,180). stature(cid,170).
        __apply_template__("@dumbo/min and max per group", (in_group, in_class), (value, stature), (min, shortest), (max, tallest)).
        __expect_model__(shortest(a,160), tallest(a,180), shortest(b,170), tallest(b,170)).
    __end_example__.

    __test__("one value, and no value").
        in_class(ann,a). in_class(bob,a). in_class(cid,b).
        stature(ann,160).
        __apply_template__("@dumbo/min and max per group", (in_group, in_class), (value, stature), (min, shortest), (max, tallest)).
        __expect_model__(shortest(a,160), tallest(a,160)).
    __end_test__.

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
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(value(Element,Value)).
    __output__(argmax(Group,Element), "for the elements with the largest value in Group").

    __example__.
        in_class(ann,a). in_class(bob,a). in_class(cid,a).
        score(ann,7). score(bob,9). score(cid,9).
        __apply_template__("@dumbo/argmax per group", (in_group, in_class), (value, score), (argmax, best)).
        __expect_model__(best(a,bob), best(a,cid)).
    __end_example__.

    __test__("negative values").
        in_class(ann,a). in_class(bob,b). in_class(cid,b).
        score(ann,-3). score(bob,1). score(cid,2).
        __apply_template__("@dumbo/argmax per group", (in_group, in_class), (value, score), (argmax, best)).
        __expect_model__(best(a,ann), best(b,cid)).
    __end_test__.

    __apply_template__("@dumbo/min and max per group", (max, __max), (min, __min)).
    argmax(G,E) :- in_group(E,G), value(E,V), __max(G,V).
__end__.

__template__("@dumbo/capacity per group").
    __doc__(
        "Require that the weights (`weight/2`) of the elements of each group with a capacity (`capacity(Group,C)`) sum to at most C, where `in_group/2` gives the elements of each group.",
        "Typical uses: bin packing and knapsack, with `in_group/2` guessed."
    ).
    __topic__("sets and counting").
    __input__(capacity(Group,Capacity)).
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(weight(Element,Weight), "integer weights").

    __example__.
        max_kg(box,10).
        packed_in(a,box). packed_in(b,box).
        kg(a,4). kg(b,6).
        __apply_template__("@dumbo/capacity per group", (capacity, max_kg), (in_group, packed_in), (weight, kg)).
        __expect__(sat).
    __end_example__.

    __test__.
        max_kg(box,10).
        packed_in(a,box). packed_in(b,box).
        kg(a,4). kg(b,7).
        __apply_template__("@dumbo/capacity per group", (capacity, max_kg), (in_group, packed_in), (weight, kg)).
        __expect__(unsat).
    __end_test__.

    :- capacity(G,C), #sum{W,E : in_group(E,G), weight(E,W)} > C.
__end__.

__template__("@dumbo/guess subset").
    __doc__(
        "Guess a subset (`selected/1`) of the elements in `element/1`, optionally with at least `min_size/1` and at most `max_size/1` elements."
    ).
    __topic__("sets and counting").
    __input__(element, 1, "the elements").
    __input__(min_size, 1, "lower bound on the number of selected elements", optional).
    __input__(max_size, 1, "upper bound on the number of selected elements", optional).
    __output__(selected, 1, "the guessed subset").

    __example__.
        nominee(a). nominee(b).
        seats(1).
        elected(a).
        __apply_template__("@dumbo/guess subset", (element, nominee), (max_size, seats), (selected, elected)).
        __expect_model__(elected(a)).
    __end_example__.

    __test__.
        nominee(a). nominee(b).
        seats(1).
        elected(a). elected(b).
        __apply_template__("@dumbo/guess subset", (element, nominee), (max_size, seats), (selected, elected)).
        __expect__(unsat).
    __end_test__.

    __test__("lower bound").
        nominee(a). nominee(b).
        quorum(2).
        __apply_template__("@dumbo/guess subset", (element, nominee), (min_size, quorum), (selected, elected)).
        __expect_model__(elected(a), elected(b)).
    __end_test__.

    __test__("no bounds").
        nominee(a). nominee(b).
        __apply_template__("@dumbo/guess subset", (element, nominee), (selected, elected)).
        __project__(elected).
        __expect_models__(4).
    __end_test__.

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
    __input__(value(Element,Value)).
    __input__(target, 1, "the required sum").
    __output__(selected, 1, "the guessed subset").

    __example__.
        coin(c1,5). coin(c2,2). coin(c3,1).
        price(6).
        __apply_template__("@dumbo/subset sum", (value, coin), (target, price), (selected, paid)).
        __expect_model__(paid(c1), paid(c3)).
    __end_example__.

    __test__.
        coin(c1,5). coin(c2,2).
        price(4).
        __apply_template__("@dumbo/subset sum", (value, coin), (target, price), (selected, paid)).
        __expect__(unsat).
    __end_test__.

    {selected(X) : value(X,_)}.
    :- target(T), #sum{V,X : selected(X), value(X,V)} != T.
__end__.

__template__("@dumbo/all different per group").
    __doc__(
        "Require the elements of each group (`in_group/2`) to have pairwise different values (`assign(Element,Value)`).",
        "Typical uses: Kakuro runs and KenKen cages, irregular regions of a puzzle grid. Unlike `@dumbo/at most one per group`, it compares values, not selections."
    ).
    __topic__("sets and counting").
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(assign(Element,Value)).

    __example__.
        in_cage(c1,k). in_cage(c2,k).
        digit(c1,3). digit(c2,4).
        __apply_template__("@dumbo/all different per group", (in_group, in_cage), (assign, digit)).
        __expect__(sat).
    __end_example__.

    __test__.
        in_cage(c1,k). in_cage(c2,k).
        digit(c1,3). digit(c2,3).
        __apply_template__("@dumbo/all different per group", (in_group, in_cage), (assign, digit)).
        __expect__(unsat).
    __end_test__.

    % one count per group and value, rather than a constraint per pair of elements
    __assigned(G,V) :- in_group(E,G), assign(E,V).
    :- __assigned(G,V), #count{E : in_group(E,G), assign(E,V)} > 1.
__end__.

__template__("@dumbo/sum per group equals target").
    __doc__(
        "Require the values (`assign(Element,Value)`) of the elements of each group with a target (`target(Group,Sum)`) to sum to Sum, where `in_group/2` gives the elements of each group.",
        "Values must be integers. Typical uses: Kakuro runs and KenKen-like sum cages (with `@dumbo/all different per group`)."
    ).
    __topic__("sets and counting").
    __input__(target(Group,Sum)).
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(assign(Element,Value)).

    __example__.
        cage_sum(k,7).
        in_cage(c1,k). in_cage(c2,k).
        digit(c1,3). digit(c2,4).
        __apply_template__("@dumbo/sum per group equals target", (target, cage_sum), (in_group, in_cage), (assign, digit)).
        __expect__(sat).
    __end_example__.

    __test__.
        cage_sum(k,8).
        in_cage(c1,k). in_cage(c2,k).
        digit(c1,3). digit(c2,4).
        __apply_template__("@dumbo/sum per group equals target", (target, cage_sum), (in_group, in_cage), (assign, digit)).
        __expect__(unsat).
    __end_test__.

    :- target(G,S), #sum{V,E : in_group(E,G), assign(E,V)} != S.
__end__.

__template__("@dumbo/all equal per group").
    __doc__(
        "Require the elements of each group (`in_group/2`) to have the same value (`assign(Element,Value)`).",
        "Typical uses: all border elements of an area share a colour, all tasks of a batch on the same machine. See `@dumbo/all different per group` for the opposite."
    ).
    __topic__("sets and counting").
    __input__(in_group(Element,Group), "Element belongs to Group").
    __input__(assign(Element,Value)).

    __example__.
        in_batch(j1,b). in_batch(j2,b).
        machine(j1,m1). machine(j2,m1).
        __apply_template__("@dumbo/all equal per group", (in_group, in_batch), (assign, machine)).
        __expect__(sat).
    __end_example__.

    __test__.
        in_batch(j1,b). in_batch(j2,b).
        machine(j1,m1). machine(j2,m2).
        __apply_template__("@dumbo/all equal per group", (in_group, in_batch), (assign, machine)).
        __expect__(unsat).
    __end_test__.

    __value(G,V) :- in_group(E,G), assign(E,V).
    :- __value(G,V1), __value(G,V2), V1 < V2.
__end__.

__template__("@dumbo/hitting set").
    __doc__(
        "Require the elements in `selected/1` to hit every set of `in_set(Element,Set)`: each set has at least one selected element. `selected/1` is usually guessed, possibly minimized (see `@dumbo/minimize selected`).",
        "It is the dual of `@dumbo/set cover`. Typical uses: a minimal set of tests covering all faults, of guards watching all gates."
    ).
    __topic__("sets and counting").
    __input__(in_set(Element,Set)).
    __input__(selected, 1, "the selected elements").

    __example__.
        watches(g1,gate_a). watches(g1,gate_b). watches(g2,gate_b). watches(g2,gate_c). watches(g3,gate_c).
        {on_duty(G) : watches(G,_)}.
        __apply_template__("@dumbo/hitting set", (in_set, watches), (selected, on_duty)).
        __apply_template__("@dumbo/minimize selected", (selected, on_duty)).
        __expect_cost__(2).
    __end_example__.

    __test__.
        in_set(a,s1). in_set(b,s2).
        selected(a).
        __apply_template__("@dumbo/hitting set").
        __expect__(unsat).
    __end_test__.

    __test__("every set is hit").
        in_set(a,s1). in_set(b,s1). in_set(b,s2).
        {selected(a); selected(b)}.
        __apply_template__("@dumbo/hitting set").
        __expect_models__(2).
        __expect_true__(selected(b)).
    __end_test__.

    __hit(S) :- in_set(E,S), selected(E).
    :- in_set(_,S), not __hit(S).
__end__.

__template__("@dumbo/set packing").
    __doc__(
        "Require the sets in `selected/1` to be pairwise disjoint: no element (`in_set(Element,Set)`) belongs to two selected sets. `selected/1` is usually guessed, possibly maximized (see `@dumbo/maximize selected`).",
        "Typical uses: non-overlapping bookings, independent sets of tasks sharing resources."
    ).
    __topic__("sets and counting").
    __input__(in_set(Element,Set)).
    __input__(selected, 1, "the selected sets").

    __example__.
        uses(projector,talk1). uses(room1,talk1). uses(room1,talk2). uses(projector,talk3). uses(room2,talk3).
        {scheduled(T) : uses(_,T)}.
        __apply_template__("@dumbo/set packing", (in_set, uses), (selected, scheduled)).
        __apply_template__("@dumbo/maximize selected", (selected, scheduled)).
        __expect_model__(scheduled(talk2), scheduled(talk3)).
    __end_example__.

    __test__.
        in_set(a,s1). in_set(a,s2).
        selected(s1). selected(s2).
        __apply_template__("@dumbo/set packing").
        __expect__(unsat).
    __end_test__.

    __sets_of(S,E) :- in_set(E,S).
    __apply_template__("@dumbo/at most one per group", (in_group, __sets_of)).
__end__.
