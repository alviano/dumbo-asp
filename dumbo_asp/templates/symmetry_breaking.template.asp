__template__("@dumbo/value precedence").
    __doc__(
        "Break the symmetry of interchangeable values: the elements (in natural order) take values (`assign(Element,Value)`) from `value/1` so that each value other than the smallest is used only after the previous value (in natural order) has been used by an earlier element.",
        "Each solution up to renaming of the values is kept once. Typical uses: colors in graph coloring, bins or teams with no identity.",
        "Give the elements in `element/1` (all those of `assign/2`) when there are many: grounding is then linear in elements x values instead of quadratic in the elements."
    ).
    __topic__("symmetry breaking").
    __input__(value, 1, "the interchangeable values").
    __input__(assign, 2, "(Element,Value), one value per element").
    __input__(element, 1, "optional, all the elements of `assign/2`: makes grounding linear in elements x values (otherwise quadratic in the elements)").

    __example__.
        color(r). color(g).
        painted(1,g). painted(2,g).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
    __end_example__.

    __test__.
        color(r). color(g).
        painted(1,r). painted(2,g).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
        __expect__(unsat).
    __end_test__.

    __test__.
        color(r). color(g).
        painted(1,g). painted(2,g).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
        __expect__(sat).
    __end_test__.

    __test__.
        color(r). color(g). color(b).
        painted(1,b). painted(2,g).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
        __expect__(sat).
    __end_test__.

    __test__.
        color(b). color(g). color(r).
        painted(1,b). painted(2,r).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted)).
        __expect__(unsat).
    __end_test__.

    __test__("with the elements, gaps in their order").
        color(r). color(g). color(b).
        room(2). room(5). room(9).
        painted(2,b). painted(5,g). painted(9,r).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted), (element, room)).
        __expect__(sat).
    __end_test__.

    __test__("with the elements, a value used too early").
        color(r). color(g). color(b).
        room(2). room(5). room(9).
        painted(2,b). painted(5,r). painted(9,g).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted), (element, room)).
        __expect__(unsat).
    __end_test__.

    __test__("with the elements, guessed values").
        color(1..3).
        room(a;b;c;d).
        {painted(E,C) : color(C)} = 1 :- room(E).
        __apply_template__("@dumbo/value precedence", (value, color), (assign, painted), (element, room)).
        __project__(painted).
        __expect_models__(14).
    __end_test__.

    __apply_template__("@dumbo/successor in natural order", (element, value), (next, __next), (first, __first), (last, __last)).
    % with element/1, whether a value was used before an element is passed along the elements in order
    __apply_template__("@dumbo/successor in natural order", (element, element), (next, __next_element), (first, __first_element), (last, __last_element)).
    __used_up_to(E,V) :- assign(E,V).
    __used_up_to(E',V) :- __used_up_to(E,V), __next_element(E,E').
    __used_before(E,V) :- __next_element(E',E), __used_up_to(E',V).
    % without element/1, every pair of elements is compared
    __ordered :- element(_).
    __used_before(E,V) :- not __ordered, assign(E,_), assign(E',V), E' < E.
    :- assign(E,V), __next(V',V), not __used_before(E,V').
__end__.

__template__("@dumbo/ordered interchangeable groups").
    __doc__(
        "Break the symmetry of interchangeable groups in `group/1`: non-empty groups come first, and they are sorted by their smallest element (`in_group(Element,Group)`), both in natural order.",
        "Each grouping up to renumbering is kept once. Typical uses: bins in bin packing, identical machines, tables of a seating plan."
    ).
    __topic__("symmetry breaking").
    __input__(group, 1, "the group numbers").
    __input__(in_group, 2, "(Element,Group)").

    __example__.
        bin(1..2).
        packed_in(a,1). packed_in(b,2).
        __apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
        __expect__(sat).
    __end_example__.

    __test__.
        bin(1..2).
        packed_in(a,2). packed_in(b,1).
        __apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
        __expect__(unsat).
    __end_test__.

    __test__.
        bin(1..2).
        packed_in(a,2).
        __apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
        __expect__(unsat).
    __end_test__.

    __test__("group numbers with gaps").
        bin(1;3).
        packed_in(a,3).
        __apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
        __expect__(unsat).
    __end_test__.

    __test__("named groups").
        bin(x;y).
        {packed_in(E,B) : bin(B)} = 1 :- E = (a;b).
        __apply_template__("@dumbo/ordered interchangeable groups", (group, bin), (in_group, packed_in)).
        __expect_models__(2).
        __expect_possible__(packed_in(a,x), packed_in(b,x)).
        __expect_false__(packed_in(a,y)).
    __end_test__.

    __apply_template__("@dumbo/successor in natural order", (element, group), (next, __next), (first, __first), (last, __last)).
    __nonempty(G) :- in_group(_,G).
    __smallest(G,M) :- __nonempty(G), M = #min{E : in_group(E,G)}.
    :- __next(G,G'), __nonempty(G'), not __nonempty(G).
    :- __next(G,G'), __smallest(G,M), __smallest(G',M'), M >= M'.
__end__.

__template__("@dumbo/guess partition").
    __doc__(
        "Guess a partition of the elements in `element/1` into at most `max_groups/1` groups, numbered from 1: `in_group(Element,Group)`.",
        "Symmetric solutions are removed: groups are numbered in order of their smallest element (in natural order), so each partition is guessed once."
    ).
    __topic__("sets and counting").
    __input__(element, 1, "the elements").
    __input__(max_groups, 1, "the maximum number of groups").
    __output__(in_group, 2, "(Element,Group), Group in 1..max_groups").

    __example__.
        guest(a). guest(b).
        tables(2).
        sits_at(b,1).
        __apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
        __expect_model__(sits_at(a,1), sits_at(b,1)).
    __end_example__.

    __test__.
        guest(a). guest(b).
        tables(2).
        sits_at(b,2).
        __apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
        __expect_model__(sits_at(a,1), sits_at(b,2)).
    __end_test__.

    __test__.
        guest(a). guest(b).
        tables(2).
        sits_at(a,2).
        __apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
        __expect__(unsat).
    __end_test__.

    __test__("each partition once").
        guest(a). guest(b). guest(c).
        tables(2).
        __apply_template__("@dumbo/guess partition", (element, guest), (max_groups, tables), (in_group, sits_at)).
        __expect_models__(4).
    __end_test__.

    __apply_template__("@dumbo/range from bound", (bound, max_groups), (value, __group)).
    __apply_template__("@dumbo/guess total function", (domain, element), (codomain, __group), (function, in_group)).
    __apply_template__("@dumbo/value precedence", (value, __group), (assign, in_group), (element, element)).
__end__.

__template__("@dumbo/lexicographically ordered rows").
    __doc__(
        "Break the symmetry of interchangeable rows: every row in `row/1` is lexicographically smaller than or equal to the next one (natural order of rows), comparing `value(Row,Pos,V)` position by position (natural order of `position/1`).",
        "Every row must have one value per position. Typical uses: identical machines or vehicles with guessed schedules, interchangeable rows of a matrix."
    ).
    __topic__("symmetry breaking").
    __input__(row, 1, "the interchangeable rows").
    __input__(position, 1, "the positions compared, in natural order").
    __input__(value, 3, "(Row,Pos,Value), one per row and position").

    __example__.
        machine(1..2).
        slot(1..2).
        job_at(1,1,a). job_at(1,2,c). job_at(2,1,a). job_at(2,2,d).
        __apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
        __expect__(sat).
    __end_example__.

    __test__.
        machine(1..2).
        slot(1..2).
        job_at(1,1,b). job_at(1,2,c). job_at(2,1,a). job_at(2,2,d).
        __apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
        __expect__(unsat).
    __end_test__.

    __test__.
        machine(1..2).
        slot(1..2).
        job_at(1,1,a). job_at(1,2,c). job_at(2,1,a). job_at(2,2,c).
        __apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
        __expect__(sat).
    __end_test__.

    __test__("equal prefix, then larger").
        machine(1..2).
        slot(1..2).
        job_at(1,1,a). job_at(1,2,d). job_at(2,1,a). job_at(2,2,c).
        __apply_template__("@dumbo/lexicographically ordered rows", (row, machine), (position, slot), (value, job_at)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/successor in natural order", (element, row), (next, __next_row), (first, __first_row), (last, __last_row)).
    __apply_template__("@dumbo/successor in natural order", (element, position), (next, __next_pos), (first, __first_pos), (last, __last_pos)).
    % rows R and R' (next) are equal before position P
    __equal_before(R,P) :- __next_row(R,_), __first_pos(P).
    __equal_before(R,P') :- __equal_before(R,P), __next_pos(P,P'), __next_row(R,R'), value(R,P,V), value(R',P,V).
    :- __equal_before(R,P), __next_row(R,R'), value(R,P,V), value(R',P,V'), V > V'.
__end__.
