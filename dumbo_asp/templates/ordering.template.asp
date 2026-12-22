__template__("@dumbo/successor in natural order").
    __doc__(
        "Compute the successor relation (`next/2`) of the elements in `element/1` according to natural order, together with `first/1` and `last/1`.",
        "Elements can be any term; useful to iterate over non-contiguous numbers or symbols."
    ).
    __topic__("ordering").
    __input__(element, 1, "the elements").
    __output__(next, 2, "(X,Y) if Y is the smallest element greater than X").
    __output__(first, 1, "the smallest element").
    __output__(last, 1, "the largest element").

    __example__.
        day(3). day(7). day(a). day(1).
        __apply_template__("@dumbo/successor in natural order", (element, day), (next, after), (first, monday), (last, sunday)).
        __expect_model__(after(1,3), after(3,7), after(7,a), monday(1), sunday(a)).
    __end_example__.

    __test__("one element").
        day(5).
        __apply_template__("@dumbo/successor in natural order", (element, day), (next, after), (first, monday), (last, sunday)).
        __project__(after).
        __expect_model__(monday(5), sunday(5)).
    __end_test__.

    % `!= #sup` rather than `element(Y)`: a literal on the result of the aggregate makes grounding cubic
    next(X,Y) :- element(X), Y = #min{Z : element(Z), Z > X}, Y != #sup.
    first(X) :- X = #min{Y : element(Y)}, X != #sup.
    last(X) :- X = #max{Y : element(Y)}, X != #inf.
__end__.

__template__("@dumbo/rank in natural order").
    __doc__(
        "Compute the position (`rank/2`, from 1) of each element in `element/1` according to natural order."
    ).
    __topic__("ordering").
    __input__(element, 1, "the elements").
    __output__(rank, 2, "(Element,Position)").

    __example__.
        runner(c). runner(a). runner(b).
        __apply_template__("@dumbo/rank in natural order", (element, runner), (rank, place)).
        __expect_model__(place(a,1), place(b,2), place(c,3)).
    __end_example__.

    __test__("numbers before symbols").
        runner(b). runner(-1). runner(10).
        __apply_template__("@dumbo/rank in natural order", (element, runner), (rank, place)).
        __expect_model__(place(-1,1), place(10,2), place(b,3)).
    __end_test__.

    rank(X,R) :- element(X), R = #count{Y : element(Y), Y <= X}.
__end__.

__template__("@dumbo/guess permutation").
    __doc__(
        "Guess a bijection (`position/2`) between the elements in `element/1` and the positions 1..N, where N is the number of elements."
    ).
    __topic__("ordering").
    __input__(element, 1, "the elements to order").
    __output__(position, 2, "(Element,Position)").

    __example__.
        task(a). task(b).
        slot(a,2).
        __apply_template__("@dumbo/guess permutation", (element, task), (position, slot)).
        __expect_model__(slot(a,2), slot(b,1)).
    __end_example__.

    __test__.
        task(a). task(b).
        slot(a,3).
        __apply_template__("@dumbo/guess permutation", (element, task), (position, slot)).
        __expect__(unsat).
    __end_test__.

    __size(N) :- N = #count{X : element(X)}.
    {position(X,P) : P = 1..N} = 1 :- element(X), __size(N).
    :- __size(N), P = 1..N, #count{X : position(X,P)} != 1.
    :- position(X,P), __size(N), P > N.
    :- position(X,P), P < 1.
__end__.

__template__("@dumbo/at most k in sliding window").
    __doc__(
        "Require every window of `window/1` consecutive positions of each sequence to contain at most `max_in_window/1` positions in `on(Sequence,Pos)`.",
        "Positions must be integers; `on/2` is usually guessed. Typical uses: at most 5 work days in any 7, at most 2 night shifts in any 3."
    ).
    __topic__("ordering").
    __input__(on, 2, "(Sequence,Pos)").
    __input__(window, 1, "the length of the window").
    __input__(max_in_window, 1, "the maximum number of on positions in a window").

    __example__.
        week(3).
        max_days(2).
        works(ann,1). works(ann,2). works(ann,4). works(ann,5).
        __apply_template__("@dumbo/at most k in sliding window", (on, works), (window, week), (max_in_window, max_days)).
        __expect__(sat).
    __end_example__.

    __test__.
        week(3).
        max_days(2).
        works(ann,1). works(ann,2). works(ann,3).
        __apply_template__("@dumbo/at most k in sliding window", (on, works), (window, week), (max_in_window, max_days)).
        __expect__(unsat).
    __end_test__.

    :- on(L,P), window(W), max_in_window(K), #count{P' : on(L,P'), P <= P', P' < P+W} > K.
__end__.

__template__("@dumbo/value changes along sequence").
    __doc__(
        "Compute the positions where the value of a sequence differs from the previous position (`change(Sequence,Pos)`), and their number (`changes(Sequence,N)`).",
        "`value(Sequence,Pos,V)` gives one value per position; the previous position is the largest smaller one. Typical uses: minimize shift changes, count colour changes."
    ).
    __topic__("ordering").
    __input__(value, 3, "(Sequence,Pos,Value)").
    __output__(change, 2, "(Sequence,Pos) where the value changes").
    __output__(changes, 2, "(Sequence,Number of changes)").

    __example__.
        shift(ann,1,day). shift(ann,2,day). shift(ann,3,night). shift(ann,5,day).
        __apply_template__("@dumbo/value changes along sequence", (value, shift), (change, switch), (changes, switches)).
        __expect_model__(switch(ann,3), switch(ann,5), switches(ann,2)).
    __end_example__.

    __test__("constant sequence").
        shift(bob,1,day). shift(bob,4,day).
        __apply_template__("@dumbo/value changes along sequence", (value, shift), (change, switch), (changes, switches)).
        __project__(switch).
        __expect_model__(switches(bob,0)).
    __end_test__.

    __pos(L,P) :- value(L,P,_).
    __previous(L,P',P) :- __pos(L,P), P' = #max{Q : __pos(L,Q), Q < P}, P' != #inf.
    change(L,P) :- __previous(L,P',P), value(L,P,V), value(L,P',V'), V != V'.
    changes(L,N) :- value(L,_,_), N = #count{P : change(L,P)}.
__end__.

__template__("@dumbo/running total along sequence").
    __doc__(
        "Compute the running total of each sequence: `total(Sequence,Stage,Sum)` is the sum of the values (`value(Sequence,Stage,V)`) at the stages up to Stage.",
        "There is a total at every stage of `stage/1` (0 before the first value). Grounding grows with the square of the number of stages."
    ).
    __topic__("ordering").
    __input__(stage, 1, "the stages, integers in order").
    __input__(value, 3, "(Sequence,Stage,Value), integer values").
    __output__(total, 3, "(Sequence,Stage,Sum of the values at stages up to Stage)").

    __example__.
        month(1..3).
        rain(north,1,5). rain(north,3,2). rain(south,2,4).
        __apply_template__("@dumbo/running total along sequence", (stage, month), (value, rain), (total, so_far)).
        __project__(so_far).
        __expect_model__(so_far(north,1,5), so_far(north,2,5), so_far(north,3,7), so_far(south,1,0), so_far(south,2,4), so_far(south,3,4)).
    __end_example__.

    __test__("negative values").
        p(1..2). v(s,1,3). v(s,2,-5).
        __apply_template__("@dumbo/running total along sequence", (stage, p), (value, v)).
        __project__(total).
        __expect_model__(total(s,1,3), total(s,2,-2)).
    __end_test__.

    __sequence(S) :- value(S,_,_).
    total(S,P,T) :- __sequence(S), stage(P), T = #sum{V,Q : value(S,Q,V), Q <= P}.
__end__.

__template__("@dumbo/successor in natural order per group").
    __doc__(
        "Compute, within each group, the successor relation (`next(Group,X,Y)`) of its elements (`in_group(Element,Group)`) according to natural order, together with `first(Group,X)` and `last(Group,X)`.",
        "See `@dumbo/successor in natural order` for a single set of elements."
    ).
    __topic__("ordering").
    __input__(in_group, 2, "Element belongs to Group").
    __output__(next, 3, "(Group,X,Y) if Y is the smallest element of Group greater than X").
    __output__(first, 2, "(Group,Smallest element)").
    __output__(last, 2, "(Group,Largest element)").

    __example__.
        scheduled_on(9,mon). scheduled_on(14,mon). scheduled_on(10,tue).
        __apply_template__("@dumbo/successor in natural order per group", (in_group, scheduled_on), (next, then), (first, starts), (last, ends)).
        __expect_model__(then(mon,9,14), starts(mon,9), ends(mon,14), starts(tue,10), ends(tue,10)).
    __end_example__.

    __test__("numbers and symbols").
        scheduled_on(b,g). scheduled_on(1,g). scheduled_on(a,g).
        __apply_template__("@dumbo/successor in natural order per group", (in_group, scheduled_on), (next, then), (first, starts), (last, ends)).
        __expect_model__(ends(g,b), starts(g,1), then(g,1,a), then(g,a,b)).
    __end_test__.

    __group(G) :- in_group(_,G).
    next(G,X,Y) :- in_group(X,G), Y = #min{Z : in_group(Z,G), Z > X}, Y != #sup.
    first(G,X) :- __group(G), X = #min{Y : in_group(Y,G)}.
    last(G,X) :- __group(G), X = #max{Y : in_group(Y,G)}.
__end__.

__template__("@dumbo/guess increasing mapping").
    __doc__(
        "Guess an order-preserving injective mapping (`map(S,T)`) of the elements of `source/1` into `target/1`: if S1 < S2 then their images satisfy T1 < T2 (natural order).",
        "In other words, choose a subsequence of the targets of the same length as the sources. Typical uses: permutation pattern matching, sequence alignment."
    ).
    __topic__("ordering").
    __input__(source, 1, "the elements to map").
    __input__(target, 1, "the possible images").
    __output__(map, 2, "(Source,Target)").

    __example__.
        pattern_pos(1..2).
        text_pos(1..2).
        __apply_template__("@dumbo/guess increasing mapping", (source, pattern_pos), (target, text_pos), (map, matched_at)).
        __expect_model__(matched_at(1,1), matched_at(2,2)).
    __end_example__.

    __test__.
        pattern_pos(1..3).
        text_pos(1..2).
        __apply_template__("@dumbo/guess increasing mapping", (source, pattern_pos), (target, text_pos), (map, matched_at)).
        __expect__(unsat).
    __end_test__.

    __test__("no targets").
        pattern_pos(1).
        __apply_template__("@dumbo/guess increasing mapping", (source, pattern_pos), (target, text_pos), (map, matched_at)).
        __expect__(unsat).
    __end_test__.

    % order encoding on the ranks of the targets: linear in sources x targets
    __apply_template__("@dumbo/rank in natural order", (element, target), (rank, __rank)).
    __range(S,1,N) :- source(S), N = #count{T : target(T)}.
    __apply_template__("@dumbo/order-encoded integer guess", (range, __range), (geq, __geq), (value, __value)).
    map(S,T) :- __value(S,I), __rank(T,I).
    __apply_template__("@dumbo/successor in natural order", (element, source), (next, __next), (first, __first), (last, __last)).
    :- __next(S1,S2), __geq(S1,I), not __geq(S2,I+1).
    :- source(S), not __geq(S,1).
__end__.

__template__("@dumbo/guess permutation per group").
    __doc__(
        "Guess, for each group, a bijection (`position(Element,P)`) between its elements (`in_group(Element,Group)`) and the positions 1..N, where N is the size of the group.",
        "Every element must belong to a single group: an element in two groups makes the program unsatisfiable. Typical uses: orders of nodes within layers, of jobs on each machine. See `@dumbo/guess permutation` for a single set."
    ).
    __topic__("ordering").
    __input__(in_group, 2, "(Element,Group)").
    __output__(position, 2, "(Element,Position within its group)").

    __example__.
        in_layer(a,1). in_layer(b,1). in_layer(c,2).
        slot(a,2).
        __apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
        __expect_model__(slot(a,2), slot(b,1), slot(c,1)).
    __end_example__.

    __test__.
        in_layer(a,1). in_layer(b,1).
        :- slot(a,P), slot(b,P).
        __apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
        __expect__(sat).
    __end_test__.

    __test__.
        in_layer(a,1). in_layer(b,1).
        :- not slot(a,1).
        :- not slot(b,1).
        __apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
        __expect__(unsat).
    __end_test__.

    __test__("an element in two groups").
        in_layer(a,1). in_layer(b,1). in_layer(a,2).
        __apply_template__("@dumbo/guess permutation per group", (in_group, in_layer), (position, slot)).
        __expect__(unsat).
    __end_test__.

    :- in_group(E,G), in_group(E,G'), G < G'.
    __size(G,N) :- in_group(_,G), N = #count{E : in_group(E,G)}.
    {position(E,P) : P = 1..N} = 1 :- in_group(E,G), __size(G,N).
    :- __size(G,N), P = 1..N, #count{E : in_group(E,G), position(E,P)} != 1.
__end__.

__template__("@dumbo/precedences in positions").
    __doc__(
        "Require every `before(X,Y)` to put X at an earlier position than Y, given the positions `position(Element,P)`.",
        "Typical uses: an order with precedences, with `position/2` guessed by `@dumbo/guess permutation`. See `@dumbo/task precedences` for start times and durations."
    ).
    __topic__("ordering").
    __input__(before, 2, "(X,Y): X comes before Y").
    __input__(position, 2, "(Element,Position)").

    __example__.
        first(a,b).
        at(a,1). at(b,2).
        __apply_template__("@dumbo/precedences in positions", (before, first), (position, at)).
        __expect__(sat).
    __end_example__.

    __test__("the order is the wrong way").
        first(b,a).
        at(a,1). at(b,2).
        __apply_template__("@dumbo/precedences in positions", (before, first), (position, at)).
        __expect__(unsat).
    __end_test__.

    :- before(X,Y), position(X,PX), position(Y,PY), PX >= PY.
__end__.

__template__("@dumbo/guess permutation respecting precedences").
    __doc__(
        "Guess an order of the elements in `element/1` as positions 1..N (`position/2`) such that X comes before Y for every `before(X,Y)` (a linear extension); unsatisfiable when the precedences form a cycle.",
        "Typical uses: sequencing jobs with precedences, topological orders."
    ).
    __topic__("ordering").
    __input__(element, 1, "the elements to order").
    __input__(before, 2, "(X,Y): X comes before Y").
    __output__(position, 2, "(Element,Position)").

    __example__.
        job(a). job(b). job(c).
        needs(a,b).
        __apply_template__("@dumbo/guess permutation respecting precedences", (element, job), (before, needs), (position, slot)).
        __project__(slot).
        __expect_models__(3).
        __expect_answer_set__(slot(a,1), slot(b,2), slot(c,3)).
        __expect_answer_set__(slot(a,1), slot(c,2), slot(b,3)).
        __expect_answer_set__(slot(c,1), slot(a,2), slot(b,3)).
    __end_example__.

    __test__("a cycle of precedences").
        job(a). job(b).
        needs(a,b). needs(b,a).
        __apply_template__("@dumbo/guess permutation respecting precedences", (element, job), (before, needs), (position, slot)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/guess permutation", (element, element), (position, position)).
    __apply_template__("@dumbo/precedences in positions", (before, before), (position, position)).
__end__.
