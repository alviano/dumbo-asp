__template__("@my/double").
    __doc__("Double the numbers.").
    __topic__("utilities").
    __input__("number", 1).
    __output__("double", 1).

    __example__.
        n(1).
        __apply_template__("@my/double", (number, n), (double, d)).
        __expect_model__(d(2)).
    __end_example__.

    double(2*X) :- number(X).
__end__.

__template__("@my/quadruple").
    __doc__("Quadruple the numbers, applying @my/double twice.").
    __topic__("utilities").
    __input__("number", 1).
    __output__("quadruple", 1).

    __example__.
        n(3).
        __apply_template__("@my/quadruple", (number, n), (quadruple, q)).
        __expect_model__(q(12)).
    __end_example__.

    __test__("wrong on purpose").
        n(1).
        __apply_template__("@my/quadruple", (number, n), (quadruple, q)).
        __expect_model__(q(5)).
    __end_test__.

    __apply_template__("@my/double", (number, number), (double, __twice)).
    __apply_template__("@my/double", (number, __twice), (double, quadruple)).
__end__.

% the program: sizes of the items, quadrupled
size(a,1). size(b,2).
item_size(X) :- size(_,X).
__apply_template__("@my/quadruple", (number, item_size), (quadruple, big)).

__test__("sizes are quadrupled").
    __expect_model__(big(4), big(8)).
__end_test__.

__test__.
    size(c,5).
    __expect_true__(big(20)).
    __expect_false__(big(5)).
__end_test__.
