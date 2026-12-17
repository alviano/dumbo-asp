__template__("@dumbo/successor in natural order").
    __doc__(
        "Compute the successor relation (`next/2`) of the elements in `element/1` according to natural order, together with `first/1` and `last/1`.",
        "Elements can be any term; useful to iterate over non-contiguous numbers or symbols."
    ).
    __topic__("ordering").
    __input__("element", 1, "the elements").
    __output__("next", 2, "(X,Y) if Y is the smallest element greater than X").
    __output__("first", 1, "the smallest element").
    __output__("last", 1, "the largest element").
    __example__("__apply_template__(\"@dumbo/successor in natural order\", (element, day), (next, after), (first, monday), (last, sunday)).").
    __test__("day(3). day(7). day(a). day(1).", "after(1,3). after(3,7). after(7,a). monday(1). sunday(a).").

    next(X,Y) :- element(X), Y = #min{Z : element(Z), Z > X}, element(Y).
    first(X) :- X = #min{Y : element(Y)}, element(X).
    last(X) :- X = #max{Y : element(Y)}, element(X).
__end__.

__template__("@dumbo/rank in natural order").
    __doc__(
        "Compute the position (`rank/2`, from 1) of each element in `element/1` according to natural order."
    ).
    __topic__("ordering").
    __input__("element", 1, "the elements").
    __output__("rank", 2, "(Element,Position)").
    __example__("__apply_template__(\"@dumbo/rank in natural order\", (element, runner), (rank, place)).").
    __test__("runner(c). runner(a). runner(b).", "place(a,1). place(b,2). place(c,3).").

    rank(X,R) :- element(X), R = #count{Y : element(Y), Y <= X}.
__end__.

__template__("@dumbo/guess permutation").
    __doc__(
        "Guess a bijection (`position/2`) between the elements in `element/1` and the positions 1..N, where N is the number of elements."
    ).
    __topic__("ordering").
    __input__("element", 1, "the elements to order").
    __output__("position", 2, "(Element,Position)").
    __example__("__apply_template__(\"@dumbo/guess permutation\", (element, task), (position, slot)).").
    __test__("task(a). task(b). slot(a,2).", "slot(a,2). slot(b,1).").
    __test__("task(a). task(b). slot(a,3).", "UNSAT").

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
    __input__("on", 2, "(Sequence,Pos)").
    __input__("window", 1, "the length of the window").
    __input__("max_in_window", 1, "the maximum number of on positions in a window").
    __example__("__apply_template__(\"@dumbo/at most k in sliding window\", (on, works), (window, week), (max_in_window, max_days)).").
    __test__("week(3). max_days(2). works(ann,1). works(ann,2). works(ann,4). works(ann,5).", "SAT").
    __test__("week(3). max_days(2). works(ann,1). works(ann,2). works(ann,3).", "UNSAT").

    :- on(L,P), window(W), max_in_window(K), #count{P' : on(L,P'), P <= P', P' < P+W} > K.
__end__.

__template__("@dumbo/value changes along sequence").
    __doc__(
        "Compute the positions where the value of a sequence differs from the previous position (`change(Sequence,Pos)`), and their number (`changes(Sequence,N)`).",
        "`value(Sequence,Pos,V)` gives one value per position; the previous position is the largest smaller one. Typical uses: minimize shift changes, count colour changes."
    ).
    __topic__("ordering").
    __input__("value", 3, "(Sequence,Pos,Value)").
    __output__("change", 2, "(Sequence,Pos) where the value changes").
    __output__("changes", 2, "(Sequence,Number of changes)").
    __example__("__apply_template__(\"@dumbo/value changes along sequence\", (value, shift), (change, switch), (changes, switches)).").
    __test__("shift(ann,1,day). shift(ann,2,day). shift(ann,3,night). shift(ann,5,day).",
             "switch(ann,3). switch(ann,5). switches(ann,2).").

    __pos(L,P) :- value(L,P,_).
    __previous(L,P',P) :- __pos(L,P), P' = #max{Q : __pos(L,Q), Q < P}, __pos(L,P').
    change(L,P) :- __previous(L,P',P), value(L,P,V), value(L,P',V'), V != V'.
    changes(L,N) :- value(L,_,_), N = #count{P : change(L,P)}.
__end__.
