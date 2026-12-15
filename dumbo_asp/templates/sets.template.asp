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
