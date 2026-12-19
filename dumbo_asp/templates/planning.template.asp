__template__("@dumbo/inertia").
    __doc__(
        "Frame axiom for planning: a fluent holding at time T keeps holding at T+1 unless it is terminated at T+1.",
        "Fluents initially true are in `init/1`, effects of actions in `initiated/2` and `terminated/2` (both at the time step they take effect), time steps in `time/1`."
    ).
    __topic__("planning").
    __input__("time", 1, "the time steps, consecutive integers starting from 0").
    __input__("init", 1, "fluents true at time 0").
    __input__("initiated", 2, "(Fluent,T): Fluent becomes true at T").
    __input__("terminated", 2, "(Fluent,T): Fluent becomes false at T").
    __output__("holds", 2, "(Fluent,T): Fluent is true at T").

    __example__.
        step(0..3). initially(lamp). turned_off(lamp,2). turned_on(lamp,3).
        __apply_template__("@dumbo/inertia", (time, step), (init, initially), (initiated, turned_on), (terminated, turned_off), (holds, lit)).
        __expect_model__(lit(lamp,0), lit(lamp,1), lit(lamp,3)).
    __end_example__.

    __test__("initiated later, and never terminated").
        step(0..2). turned_on(lamp,1). initially(door).
        __apply_template__("@dumbo/inertia", (time, step), (init, initially), (initiated, turned_on), (terminated, turned_off), (holds, lit)).
        __expect_model__(lit(door,0), lit(door,1), lit(door,2), lit(lamp,1), lit(lamp,2)).
    __end_test__.

    holds(F,0) :- init(F), time(0).
    holds(F,T) :- initiated(F,T), time(T).
    holds(F,T+1) :- holds(F,T), time(T+1), not terminated(F,T+1).
__end__.

__template__("@dumbo/one action per step").
    __doc__(
        "Guess exactly one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`.",
        "Add a `noop` action if steps may be idle. Actions occurring at T take effect at T (see `@dumbo/inertia`)."
    ).
    __topic__("planning").
    __input__("time", 1, "the time steps, starting from 0").
    __input__("action", 1, "the actions").
    __output__("occurs", 2, "(Action,T)").

    __example__.
        step(0..1). move(left). do(left,1).
        __apply_template__("@dumbo/one action per step", (time, step), (action, move), (occurs, do)).
        __expect_model__(do(left,1)).
    __end_example__.

    __test__.
        step(0..2). move(left). move(right).
        __apply_template__("@dumbo/one action per step", (time, step), (action, move), (occurs, do)).
        __expect__(sat).
    __end_test__.

    {occurs(A,T) : action(A)} = 1 :- time(T), T > 0.
__end__.

__template__("@dumbo/action preconditions").
    __doc__(
        "Require that an action occurring at T (`occurs(Action,T)`) has all its preconditions (`precondition(Action,Fluent)`) true at T-1 (`holds(Fluent,T-1)`)."
    ).
    __topic__("planning").
    __input__("occurs", 2, "(Action,T)").
    __input__("precondition", 2, "(Action,Fluent)").
    __input__("holds", 2, "(Fluent,T)").

    __example__.
        do(open,1). requires(open,unlocked). true_at(unlocked,0).
        __apply_template__("@dumbo/action preconditions", (occurs, do), (precondition, requires), (holds, true_at)).
        __expect__(sat).
    __end_example__.

    __test__.
        do(open,1). requires(open,unlocked). true_at(unlocked,1).
        __apply_template__("@dumbo/action preconditions", (occurs, do), (precondition, requires), (holds, true_at)).
        __expect__(unsat).
    __end_test__.

    :- occurs(A,T), precondition(A,F), not holds(F,T-1).
__end__.

__template__("@dumbo/goal at horizon").
    __doc__("Require every fluent in `goal/1` to hold (`holds(Fluent,T)`) at the last time step of `time/1`.").
    __topic__("planning").
    __input__("time", 1, "the time steps").
    __input__("goal", 1, "the fluents to achieve").
    __input__("holds", 2, "(Fluent,T)").

    __example__.
        step(0..2). wanted(door_open). true_at(door_open,2).
        __apply_template__("@dumbo/goal at horizon", (time, step), (goal, wanted), (holds, true_at)).
        __expect__(sat).
    __end_example__.

    __test__.
        step(0..2). wanted(door_open). true_at(door_open,1).
        __apply_template__("@dumbo/goal at horizon", (time, step), (goal, wanted), (holds, true_at)).
        __expect__(unsat).
    __end_test__.

    __horizon(H) :- H = #max{T : time(T)}, time(H).
    :- goal(F), __horizon(H), not holds(F,H).
__end__.

__template__("@dumbo/fluent always holds").
    __doc__("Require every fluent in `always/1` to hold (`holds(Fluent,T)`) at every time step of `time/1` (an invariant or safety condition).").
    __topic__("planning").
    __input__("time", 1, "the time steps").
    __input__("always", 1, "the fluents that must always hold").
    __input__("holds", 2, "(Fluent,T)").

    __example__.
        step(0..1). invariant(safe). true_at(safe,0). true_at(safe,1).
        __apply_template__("@dumbo/fluent always holds", (time, step), (always, invariant), (holds, true_at)).
        __expect__(sat).
    __end_example__.

    __test__.
        step(0..1). invariant(safe). true_at(safe,0).
        __apply_template__("@dumbo/fluent always holds", (time, step), (always, invariant), (holds, true_at)).
        __expect__(unsat).
    __end_test__.

    :- always(F), time(T), not holds(F,T).
__end__.

__template__("@dumbo/fluent eventually holds").
    __doc__("Require every fluent in `eventually/1` to hold (`holds(Fluent,T)`) at some time step of `time/1`.").
    __topic__("planning").
    __input__("time", 1, "the time steps").
    __input__("eventually", 1, "the fluents that must hold at some time").
    __input__("holds", 2, "(Fluent,T)").

    __example__.
        step(0..2). visit(at_shop). true_at(at_shop,1).
        __apply_template__("@dumbo/fluent eventually holds", (time, step), (eventually, visit), (holds, true_at)).
        __expect__(sat).
    __end_example__.

    __test__.
        step(0..2). visit(at_shop). true_at(at_shop,5).
        __apply_template__("@dumbo/fluent eventually holds", (time, step), (eventually, visit), (holds, true_at)).
        __expect__(unsat).
    __end_test__.

    __reached(F) :- eventually(F), holds(F,T), time(T).
    :- eventually(F), not __reached(F).
__end__.

__template__("@dumbo/fluent never holds").
    __doc__("Require every fluent in `never/1` to be false (no `holds(Fluent,T)`) at every time step of `time/1`.").
    __topic__("planning").
    __input__("time", 1, "the time steps").
    __input__("never", 1, "the fluents that must never hold").
    __input__("holds", 2, "(Fluent,T)").

    __example__.
        step(0..1). forbidden(collision). true_at(collision,3).
        __apply_template__("@dumbo/fluent never holds", (time, step), (never, forbidden), (holds, true_at)).
        __expect__(sat).
    __end_example__.

    __test__.
        step(0..1). forbidden(collision). true_at(collision,1).
        __apply_template__("@dumbo/fluent never holds", (time, step), (never, forbidden), (holds, true_at)).
        __expect__(unsat).
    __end_test__.

    :- never(F), holds(F,T), time(T).
__end__.

__template__("@dumbo/actions without gaps").
    __doc__(
        "Guess at most one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`, with no idle step before an action: plans of any length up to the horizon, padded with idle steps at the end.",
        "See `@dumbo/one action per step` for exactly one action per step."
    ).
    __topic__("planning").
    __input__("time", 1, "the time steps, starting from 0").
    __input__("action", 1, "the actions").
    __output__("occurs", 2, "(Action,T)").

    __example__.
        step(0..2). move(left). do(left,1).
        :- do(left,2).
        __apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
    __end_example__.

    __test__.
        step(0..2). move(left).
        :- not do(left,2).
        :- do(left,1).
        __apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
        __expect__(unsat).
    __end_test__.

    __test__.
        step(0..2). move(left). do(left,1).
        :- do(left,2).
        __apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
        __expect_model__(do(left,1)).
    __end_test__.

    __test__.
        step(0..2). move(left).
        :- do(_,_).
        __apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
        __expect__(sat).
    __end_test__.

    {occurs(A,T) : action(A)} <= 1 :- time(T), T > 0.
    __busy(T) :- occurs(_,T).
    :- __busy(T), T > 1, time(T-1), not __busy(T-1).
__end__.
