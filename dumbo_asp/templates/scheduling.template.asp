__template__("@dumbo/guess start times").
    __doc__("Guess a start time (`start/2`) in `time/1` for every task in `task/1`.").
    __topic__("scheduling").
    __input__(task, 1, "the tasks").
    __input__(time, 1, "the possible start times").
    __output__(start(Task,Start), "the start time").

    __example__.
        job(a).
        slot(0).
        begins(a,0).
        __apply_template__("@dumbo/guess start times", (task, job), (time, slot), (start, begins)).
        __expect_model__(begins(a,0)).
    __end_example__.

    __test__.
        job(a).
        slot(0). slot(1).
        __apply_template__("@dumbo/guess start times", (task, job), (time, slot), (start, begins)).
        __project__(begins).
        __expect_models__(2).
    __end_test__.

    __apply_template__("@dumbo/guess total function", (domain, task), (codomain, time), (function, start)).
__end__.

__template__("@dumbo/no overlapping tasks").
    __doc__(
        "Require tasks using the same resource (`uses/2`) not to overlap in time: task T runs from `start(T,S)` to S + `duration(T,D)` (excluded).",
        "Typical uses: one machine, room or person at a time; `start/2` is usually guessed (see `@dumbo/guess start times`)."
    ).
    __topic__("scheduling").
    __input__(start(Task,Start), "the start time").
    __input__(duration(Task,Duration)).
    __input__(uses(Task,Resource)).

    __example__.
        begins(a,0). begins(b,2).
        lasts(a,2). lasts(b,1).
        on_machine(a,m). on_machine(b,m).
        __apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
        __expect__(sat).
    __end_example__.

    __test__.
        begins(a,0). begins(b,1).
        lasts(a,2). lasts(b,1).
        on_machine(a,m). on_machine(b,m).
        __apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
        __expect__(unsat).
    __end_test__.

    __test__.
        begins(a,0). begins(b,1).
        lasts(a,2). lasts(b,1).
        on_machine(a,m1). on_machine(b,m2).
        __apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
        __expect__(sat).
    __end_test__.

    __test__("a task of duration 0 runs at no time").
        begins(a,0). begins(b,1).
        lasts(a,2). lasts(b,0).
        on_machine(a,m). on_machine(b,m).
        __apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
        __expect__(sat).
    __end_test__.

    % one count per resource and time point, rather than a constraint per pair of tasks and pair of start times
    __busy(R,X,T) :- uses(T,R), start(T,S), duration(T,D), X = S..S+D-1.
    :- __busy(R,X,_), #count{T : __busy(R,X,T)} > 1.
__end__.

__template__("@dumbo/task precedences").
    __doc__(
        "Require every task T2 with `before(T1,T2)` to start after T1 ends: `start(T2,S2)` with S2 >= S1 + `duration(T1,D1)`.",
        "Give the possible start times in `time/1` (all of them, as for `@dumbo/guess start times`) when start times are guessed over a long horizon: grounding is then linear in the time points for each precedence instead of quadratic."
    ).
    __topic__("scheduling").
    __input__(start(Task,Start), "the start time").
    __input__(duration(Task,Duration)).
    __input__(before(T1,T2), "T1 must end before T2 starts").
    __input__(time, 1, "all the possible start times (as for `@dumbo/guess start times`): makes grounding linear in the time points for each precedence (otherwise quadratic)", optional).

    __example__.
        begins(a,0). begins(b,2).
        lasts(a,2).
        requires_done(a,b).
        __apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done)).
        __expect__(sat).
    __end_example__.

    __test__.
        begins(a,0). begins(b,1).
        lasts(a,2).
        requires_done(a,b).
        __apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done)).
        __expect__(unsat).
    __end_test__.

    __test__("with the time points, gaps among them").
        slot(0;1;3;4;7;9).
        job(a;b;c). lasts(a,2). lasts(b,1). lasts(c,3).
        requires_done(a,b). requires_done(b,c).
        __apply_template__("@dumbo/guess start times", (task, job), (time, slot), (start, begins)).
        __apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
        __project__(begins).
        __expect_models__(14).
    __end_test__.

    __test__("with the time points, an end after the last one").
        slot(0..5).
        begins(a,4). begins(b,5). lasts(a,3).
        requires_done(a,b).
        __apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
        __expect__(unsat).
    __end_test__.

    __test__("with the time points, every duration counts").
        slot(0..5).
        begins(a,0). begins(b,2). lasts(a,2). lasts(a,3).
        requires_done(a,b).
        __apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
        __expect__(unsat).
    __end_test__.

    __test__("with the time points, zero duration").
        slot(0..5).
        begins(a,2). begins(b,2). lasts(a,0).
        requires_done(a,b).
        __apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
        __expect__(sat).
    __end_test__.

    % with time/1, a task is still running at every time point before one of its ends: passed back along the time points
    __apply_template__("@dumbo/successor in natural order", (element, time), (next, __next_time), (first, __first_time), (last, __last_time)).
    __end(T,S+D) :- start(T,S), duration(T,D).
    __end_value(E) :- __end(_,E).
    __last_before(E,X) :- __end_value(E), X = #max{Y : time(Y), Y < E}, X != #inf.
    __running(T,X) :- __end(T,E), __last_before(E,X).
    __running(T,X) :- __running(T,Y), __next_time(X,Y).
    __timed :- time(_).
    :- __timed, before(T1,T2), start(T2,S2), __running(T1,S2).
    % without time/1, every pair of start times is compared
    :- not __timed, before(T1,T2), start(T1,S1), duration(T1,D1), start(T2,S2), S2 < S1 + D1.
__end__.

__template__("@dumbo/resource usage over time").
    __doc__(
        "Compute, for every resource and time in `time/1`, the total demand (`usage(Resource,Time,Amount)`) of the tasks running at that time: task T uses `demand(T,Resource,Amount)` from `start(T,S)` to S + `duration(T,D)` (excluded).",
        "Times without running tasks have usage 0. For a capacity: `:- usage(R,T,U), capacity(R,C), U > C.`."
    ).
    __topic__("scheduling").
    __input__(time, 1, "the time points to report").
    __input__(start(Task,Start), "the start time").
    __input__(duration(Task,Duration)).
    __input__(demand(Task,Resource,Amount)).
    __output__(usage(Resource,Time,Amount), "the total amount in use").

    __example__.
        hour(0..2).
        begins(a,0). begins(b,1).
        lasts(a,2). lasts(b,2).
        needs(a,crew,2). needs(b,crew,3).
        __apply_template__("@dumbo/resource usage over time", (time, hour), (start, begins), (duration, lasts), (demand, needs), (usage, in_use)).
        __expect_model__(in_use(crew,0,2), in_use(crew,1,5), in_use(crew,2,3)).
    __end_example__.

    __test__("two resources and idle times").
        hour(0..3).
        begins(a,0).
        lasts(a,1).
        needs(a,crew,1). needs(a,crane,2).
        __apply_template__("@dumbo/resource usage over time", (time, hour), (start, begins), (duration, lasts), (demand, needs), (usage, in_use)).
        __expect_model__(in_use(crane,0,2), in_use(crane,1,0), in_use(crane,2,0), in_use(crane,3,0), in_use(crew,0,1),
            in_use(crew,1,0), in_use(crew,2,0), in_use(crew,3,0)).
    __end_test__.

    __resource(R) :- demand(_,R,_).
    usage(R,T,U) :- __resource(R), time(T),
                    U = #sum{A,Task : demand(Task,R,A), start(Task,S), duration(Task,D), S <= T, T < S + D}.
__end__.

__template__("@dumbo/task end times").
    __doc__("Compute the end time (`end(Task,S+D)`) of every task from `start(Task,S)` and `duration(Task,D)`; combine with `@dumbo/minimize the maximum` to minimize the makespan.").
    __topic__("scheduling").
    __input__(start(Task,Start), "the start time").
    __input__(duration(Task,Duration)).
    __output__(end(Task,End), "the end time").

    __example__.
        begins(a,2).
        lasts(a,3).
        __apply_template__("@dumbo/task end times", (start, begins), (duration, lasts), (end, finishes)).
        __expect_model__(finishes(a,5)).
    __end_example__.

    __test__("several tasks").
        begins(a,0). begins(b,4).
        lasts(a,4). lasts(b,1).
        __apply_template__("@dumbo/task end times", (start, begins), (duration, lasts), (end, finishes)).
        __expect_model__(finishes(a,4), finishes(b,5)).
    __end_test__.

    end(T,S+D) :- start(T,S), duration(T,D).
__end__.

__template__("@dumbo/time windows").
    __doc__("Require every task to start no earlier than its release time (`release(Task,R)`) and to end no later than its deadline (`deadline(Task,D)`); tasks without one of them are not constrained by it.").
    __topic__("scheduling").
    __input__(start(Task,Start), "the start time").
    __input__(duration(Task,Duration)).
    __input__(release(Task,Earliest), "the earliest start", optional).
    __input__(deadline(Task,Latest), "the latest end", optional).

    __example__.
        begins(a,2).
        lasts(a,3).
        available_from(a,1).
        due_by(a,5).
        __apply_template__("@dumbo/time windows", (start, begins), (duration, lasts), (release, available_from), (deadline, due_by)).
        __expect__(sat).
    __end_example__.

    __test__.
        begins(a,0).
        lasts(a,3).
        available_from(a,1).
        __apply_template__("@dumbo/time windows", (start, begins), (duration, lasts), (release, available_from), (deadline, due_by)).
        __expect__(unsat).
    __end_test__.

    __test__.
        begins(a,2).
        lasts(a,3).
        due_by(a,4).
        __apply_template__("@dumbo/time windows", (start, begins), (duration, lasts), (release, available_from), (deadline, due_by)).
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/task end times", (end, __end)).
    :- start(T,S), release(T,R), S < R.
    :- __end(T,E), deadline(T,D), E > D.
__end__.

__template__("@dumbo/task lateness").
    __doc__(
        "Compute the lateness (`lateness(Task,L)`, 0 if on time) of every task with a due date (`due(Task,D)`), and the late tasks (`late/1`).",
        "Combine with `@dumbo/minimize the maximum` (maximum lateness) or `@dumbo/minimize selected` on `late/1` (number of late tasks)."
    ).
    __topic__("scheduling").
    __input__(start(Task,Start), "the start time").
    __input__(duration(Task,Duration)).
    __input__(due(Task,Due), "the due date").
    __output__(lateness(Task,Lateness), "time units after the due date, or 0").
    __output__(late, 1, "the tasks ending after their due date").

    __example__.
        begins(a,2). begins(b,0).
        lasts(a,3). lasts(b,1).
        due_by(a,4). due_by(b,4).
        __apply_template__("@dumbo/task lateness", (start, begins), (duration, lasts), (due, due_by), (lateness, delay), (late, overdue)).
        __expect_model__(delay(a,1), delay(b,0), overdue(a)).
    __end_example__.

    __test__("on time, and no due date").
        begins(a,1). begins(b,0).
        lasts(a,3). lasts(b,1).
        due_by(a,4).
        __apply_template__("@dumbo/task lateness", (start, begins), (duration, lasts), (due, due_by), (lateness, delay), (late, overdue)).
        __project__(overdue).
        __expect_model__(delay(a,0)).
    __end_test__.

    __apply_template__("@dumbo/task end times", (end, __end)).
    lateness(T,E-D) :- __end(T,E), due(T,D), E > D.
    lateness(T,0) :- __end(T,E), due(T,D), E <= D.
    late(T) :- lateness(T,L), L > 0.
__end__.

__template__("@dumbo/tasks end by the horizon").
    __doc__(
        "Require every task to end by the horizon: a task T with `start(T,S)` and `duration(T,D)` occupies the time steps S..S+D-1, and the last of them must be at most H, the largest time step of `time/1` (S + D - 1 <= H).",
        "Typical uses: with `@dumbo/guess start times`, so that guessed start times leave room for the whole task."
    ).
    __topic__("scheduling").
    __input__(start(Task,Start), "the start time").
    __input__(duration(Task,Duration)).
    __input__(time, 1, "the time steps").

    __example__.
        slot(0..3).
        job(a).
        len(a,2).
        __apply_template__("@dumbo/guess start times", (task, job), (time, slot), (start, at)).
        __apply_template__("@dumbo/tasks end by the horizon", (start, at), (duration, len), (time, slot)).
        __project__(at).
        __expect_models__(3).
        __expect_answer_set__(at(a,0)).
        __expect_answer_set__(at(a,1)).
        __expect_answer_set__(at(a,2)).
    __end_example__.

    __test__("the last time step is used").
        slot(0..3).
        at(a,2).
        len(a,2).
        __apply_template__("@dumbo/tasks end by the horizon", (start, at), (duration, len), (time, slot)).
        __expect__(sat).
    __end_test__.

    __test__("one step past the horizon").
        slot(0..3).
        at(a,3).
        len(a,2).
        __apply_template__("@dumbo/tasks end by the horizon", (start, at), (duration, len), (time, slot)).
        __expect__(unsat).
    __end_test__.

    __horizon(H) :- H = #max{T : time(T)}, H != #inf.
    :- start(T,S), duration(T,D), __horizon(H), S + D - 1 > H.
__end__.
