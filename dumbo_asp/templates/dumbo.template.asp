__template__("@dumbo/init").
    __doc__("Define `__debug_off__` (false unless `@dumbo/debug off` is applied), to avoid clingo warnings about it being undefined in the bodies of rules with `__debug__/*` heads.").
    __topic__("debugging").

    __example__.
        __apply_template__("@dumbo/init").
        __expect__(sat).
    __end_example__.

    __debug_off__ :- #false.
__end__.

__template__("@dumbo/debug off").
    __doc__("Disable debug messages (e.g. in production): bodies of rules with atomic `__debug__/*` heads are extended with `not __debug_off__`, so that they derive nothing when this template is applied.").
    __topic__("debugging").

    __example__.
        __apply_template__("@dumbo/debug off").
    __end_example__.

    __test__.
        __debug__("oops").
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug off").
        __expect__(sat).
    __end_test__.

    __test__("messages of guaranteed templates are not derived").
        foo(1).
        bar(2).
        __apply_template__("@dumbo/exact copy (arity 1)", (input, foo), (output, bar)).
        __apply_template__("@dumbo/debug off").
        __expect_false__(__debug__("@dumbo/exact copy (arity 1): unexpected ", bar(2), " without ", foo(2))).
    __end_test__.

    __debug_off__.
__end__.

__template__("@dumbo/debug relation is a function").
    __doc__("Derive `__debug__` atoms for every element of `domain/1` that is not mapped to exactly one value by `relation/2`.").
    __topic__("debugging").
    __input__(domain, 1, "the domain").
    __input__(relation, 2, "(Element,Value)").

    __example__.
        __apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
    __end_example__.

    __test__.
        person(a).
        born_in(a,rome).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
        __expect__(sat).
    __end_test__.

    __test__.
        person(a).
        born_in(a,rome). born_in(a,paris).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
        __expect__(unsat).
    __end_test__.

    __test__.
        person(a).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug relation is a function", (domain, person), (relation, born_in)).
        __expect__(unsat).
    __end_test__.

    __debug__("Expecting exactly one value of ", relation(2), " for ", X, ", found ", N) :-
        domain(X), N = #count{Y : relation(X,Y)}, N != 1.
__end__.

__template__("@dumbo/debug values in domain").
    __doc__(
        "Derive `__debug__` atoms for every value of `predicate/1` that is not in `domain/1`.",
        "To check one argument of a larger predicate, collect it first (see `@dumbo/collect argument I of N`)."
    ).
    __topic__("debugging").
    __input__(predicate, 1, "the values to check").
    __input__(domain, 1, "the allowed values").

    __example__.
        __apply_template__("@dumbo/debug values in domain", (predicate, assigned_color), (domain, color)).
    __end_example__.

    __test__.
        color(red).
        assigned_color(red).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug values in domain", (predicate, assigned_color), (domain, color)).
        __expect__(sat).
    __end_test__.

    __test__.
        color(red).
        assigned_color(blu).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug values in domain", (predicate, assigned_color), (domain, color)).
        __expect__(unsat).
    __end_test__.

    __debug__("Unexpected value ", X, " of ", predicate(1), ": not in ", domain(1)) :- predicate(X), not domain(X).
__end__.

__template__("@dumbo/debug relation within domains").
    __doc__("Derive `__debug__` atoms for every pair of `relation/2` whose first argument is not in `domain/1` or whose second argument is not in `codomain/1`.").
    __topic__("debugging").
    __input__(relation, 2, "the relation to check").
    __input__(domain, 1, "allowed first arguments").
    __input__(codomain, 1, "allowed second arguments").

    __example__.
        __apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
    __end_example__.

    __test__.
        person(a). person(b).
        parent(a,b).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
        __expect__(sat).
    __end_test__.

    __test__.
        person(a). person(b).
        parent(a,c).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
        __expect__(unsat).
    __end_test__.

    __test__.
        person(a). person(b).
        parent(c,a).
        __apply_template__("@dumbo/fail if debug messages").
        __apply_template__("@dumbo/debug relation within domains", (relation, parent), (domain, person), (codomain, person)).
        __expect__(unsat).
    __end_test__.

    __debug__("Unexpected ", relation(2), " instance (", X, ",", Y, "): ", X, " not in ", domain(1)) :- relation(X,Y), not domain(X).
    __debug__("Unexpected ", relation(2), " instance (", X, ",", Y, "): ", Y, " not in ", codomain(1)) :- relation(X,Y), not codomain(Y).
__end__.

__template__("@dumbo/cartesian product").
    __doc__("Compute the cartesian product (`product/2`) of the elements in `left/1` and `right/1`.").
    __topic__("utilities").
    __input__(left, 1, "the first components").
    __input__(right, 1, "the second components").
    __output__(product, 2, "(Left,Right) for every pair").

    __example__.
        nurse(ann). nurse(bob).
        day(mon).
        __apply_template__("@dumbo/cartesian product", (left, nurse), (right, day), (product, slot)).
        __expect_model__(slot(ann,mon), slot(bob,mon)).
    __end_example__.

    __test__("empty right side").
        nurse(ann). nurse(bob).
        __apply_template__("@dumbo/cartesian product", (left, nurse), (right, day), (product, slot)).
        __project__(slot).
        __expect_model__.
    __end_test__.

    product(X,Y) :- left(X), right(Y).
__end__.

__template__("@dumbo/range from bound").
    __doc__("Compute the integers from 1 to N (`value/1`) for every N in `bound/1`, e.g. the values of a grid from its size.").
    __topic__("utilities").
    __input__(bound, 1, "the upper bound(s)").
    __output__(value, 1, "the integers 1..N").

    __example__.
        size(3).
        __apply_template__("@dumbo/range from bound", (bound, size), (value, digit)).
        __expect_model__(digit(1), digit(2), digit(3)).
    __end_example__.

    __test__("several bounds, and 0").
        size(0). size(2).
        __apply_template__("@dumbo/range from bound", (bound, size), (value, digit)).
        __expect_model__(digit(1), digit(2)).
    __end_test__.

    value(1..N) :- bound(N).
__end__.

__template__("@dumbo/default value").
    __doc__(
        "Copy `input/1` into `output/1`, or use the values in `default/1` if `input/1` is empty.",
        "Handy for optional parameters of templates, e.g. a priority level that defaults to 0."
    ).
    __topic__("utilities").
    __input__(input, 1, "optional given values").
    __input__(default, 1, "the values to use if `input/1` is empty").
    __output__(output, 1, "`input/1` if not empty, `default/1` otherwise").

    __example__.
        standard_size(9).
        __apply_template__("@dumbo/default value", (input, given_size), (default, standard_size), (output, size)).
        __expect_model__(size(9)).
    __end_example__.

    __test__.
        standard_size(9).
        given_size(4).
        __apply_template__("@dumbo/default value", (input, given_size), (default, standard_size), (output, size)).
        __expect_model__(size(4)).
    __end_test__.

    __given :- input(_).
    output(X) :- input(X).
    output(X) :- default(X), not __given.
__end__.

__template__("@dumbo/order-encoded integer guess").
    __doc__(
        "Guess an integer `value(X,V)` in Min..Max for every variable with `range(X,Min,Max)` (none if Min > Max), using the order encoding: `geq(X,V)` holds iff the value of X is at least V.",
        "Comparisons become single atoms (`geq(X,V)`, `not geq(X,V+1)`), which usually grounds and propagates better than comparing values: e.g. `:- geq(X,5), not geq(Y,3).`.",
        "Typical uses: start times, positions in an order, unit numbers."
    ).
    __topic__("utilities").
    __input__(range, 3, "(Variable,Min,Max)").
    __output__(geq, 2, "(Variable,V) if the value of Variable is at least V, for V in Min..Max").
    __output__(value, 2, "(Variable,Value)").

    __example__.
        start_range(a,1,3).
        :- starts_from(a,3).
        :- not starts_from(a,2).
        __apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
        __expect_model__(start(a,2), starts_from(a,1), starts_from(a,2)).
    __end_example__.

    __test__.
        start_range(a,1,3).
        :- not start(a,3).
        __apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
        __expect_model__(start(a,3), starts_from(a,1), starts_from(a,2), starts_from(a,3)).
    __end_test__.

    __test__.
        start_range(a,4,4).
        __apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
        __expect_model__(start(a,4), starts_from(a,4)).
    __end_test__.

    __test__("empty range").
        start_range(a,3,1).
        __apply_template__("@dumbo/order-encoded integer guess", (range, start_range), (geq, starts_from), (value, start)).
        __project__(start, starts_from).
        __expect_model__.
    __end_test__.

    geq(X,Min) :- range(X,Min,Max), Min <= Max.
    {geq(X,V)} :- range(X,Min,Max), V = Min+1..Max.
    :- geq(X,V), range(X,Min,_), V > Min, not geq(X,V-1).
    value(X,V) :- geq(X,V), not geq(X,V+1).
__end__.

%*
*** TEMPLATES PRODUCED PROGRAMMATICALLY : BEGIN ***

__template__("@dumbo/fail if debug messages").
    :- __debug__.
    :- __debug__(X1).
    :- __debug__(X1,X2).
    :- __debug__(X1,X2,X3).
    ...
    __debug__ :- #false.
    __debug__(0) :- #false.
    ...
__end__.

__template__("@dumbo/debug expected exactly one instance (arity {arity})").
    __doc__("Derive __debug__/* atoms if `predicate/{arity}` does not contain exactly one instance.").
    __debug__("Expecting 1 instance of ", predicate({arity}), ", found ", Count) :- Count = #count{{terms} : predicate({terms})}, Count != 1.
__end__.

__template__("@dumbo/debug expected some instances (arity {arity})").
    __doc__("Derive __debug__/* atoms if `predicate/{arity}` does not contain some instances.").
    __debug__("Expecting some instance of ", predicate({arity}), ", found none") :- #count{{terms} : predicate({terms})} = 0.
__end__.

__template__("@dumbo/exact copy (arity {arity})").
    __doc__("Copy `input/{arity}` into `output/{arity}`, and generates `__debug__` atoms if `output/{arity}` is altered outside the template.").
    output({terms}) :- input({terms}).
    __debug__("@dumbo/exact copy (arity {arity}): unexpected ", output({terms}), " without ", input({terms})) :- output({terms}), not input({terms}).
__end__.

__template__("@dumbo/collect arguments (arity {arity})").
    output(X{index}) :- input({terms}).
    ...
__end__.

__template__("@dumbo/collect argument {index} of {arity}").
    output(X{index}) :- input({terms}).
__end__.

__template__("@dumbo/key on first argument (arity {arity})").
    :- predicate(K,X1,...), predicate(K,Y1,...), (X1,...,) != (Y1,...,).
__end__.

(These templates and their metadata -- topic, interface, example, test -- are generated in dumbo_asp/primitives/core_template_families.py.)

*** TEMPLATES PRODUCED PROGRAMMATICALLY : END ***
*%
