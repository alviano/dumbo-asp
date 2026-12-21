__template__("@dumbo/dl task times").
    __doc__(
        "Difference logic (clingo-dl): integer start and end times of the tasks in `task/1`, as the theory variables `start(Task)` and `end(Task)`, with start >= 0 and end = start + `duration(Task,D)`.",
        "Times are not grounded, so horizons can be large. The values are `__value__(start(Task),S)` and `__value__(end(Task),E)` in tests: clingo-dl gives one solution per answer set (usually the earliest times, but this is not guaranteed). See `@dumbo/guess start times` for grounded times."
    ).
    __topic__("scheduling").
    __theory__(dl).
    __input__(task, 1, "the tasks").
    __input__(duration, 2, "(Task,Duration)").
    __variable__(start, 1, "the start time of a task").
    __variable__(end, 1, "the end time of a task").

    __example__.
        job(a).
        len(a,3).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len), (start, begins), (end, ends)).
        __expect_value__(begins(a), 0).
        __expect_value__(ends(a), 3).
    __end_example__.

    __test__("a start later than 0").
        job(a).
        len(a,3).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len), (start, begins), (end, ends)).
        &diff{ 0 - begins(a) } <= -5.
        __expect_value__(begins(a), 5).
        __expect_value__(ends(a), 8).
    __end_test__.

    __test__("no negative start").
        job(a).
        len(a,3).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len), (start, begins), (end, ends)).
        &diff{ begins(a) - 0 } <= -1.
        __expect__(unsat).
    __end_test__.

    &diff{ 0 - start(T) } <= 0 :- task(T).
    &diff{ end(T) - start(T) } <= D :- duration(T,D).
    &diff{ start(T) - end(T) } <= -D :- duration(T,D).
__end__.

__template__("@dumbo/dl task precedences").
    __doc__(
        "Difference logic (clingo-dl): every task T2 with `before(T1,T2)` starts after T1 ends, `end(T1) <= start(T2)`, on the theory variables of `@dumbo/dl task times`.",
        "See `@dumbo/task precedences` for grounded times."
    ).
    __topic__("scheduling").
    __theory__(dl).
    __input__(before, 2, "(T1,T2): T1 ends before T2 starts").
    __variable__(start, 1, "the start time of a task").
    __variable__(end, 1, "the end time of a task").

    __example__.
        job(a).
        job(b).
        len(a,3).
        len(b,2).
        first(a,b).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl task precedences", (before, first)).
        __expect_value__(start(b), 3).
        __expect_value__(end(b), 5).
    __end_example__.

    __test__("a cycle of precedences").
        job(a).
        job(b).
        len(a,1).
        len(b,1).
        first(a,b).
        first(b,a).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl task precedences", (before, first)).
        __expect__(unsat).
    __end_test__.

    &diff{ end(T1) - start(T2) } <= 0 :- before(T1,T2).
__end__.

__template__("@dumbo/dl no overlapping tasks").
    __doc__(
        "Difference logic (clingo-dl): tasks using the same resource (`uses(Task,Resource)`) do not overlap, on the theory variables of `@dumbo/dl task times`; the order of each pair is guessed (`ordered(T1,T2)`: T1 ends before T2 starts).",
        "Each answer set is an order of the tasks on each resource (also with tasks of duration 0: the orders have no cycles, at a cost cubic in the tasks of a resource). See `@dumbo/no overlapping tasks` for grounded times."
    ).
    __topic__("scheduling").
    __theory__(dl).
    __input__(uses, 2, "(Task,Resource)").
    __output__(ordered, 2, "(T1,T2): T1 and T2 share a resource, and T1 ends before T2 starts").
    __variable__(start, 1, "the start time of a task").
    __variable__(end, 1, "the end time of a task").

    __example__.
        job(a).
        job(b).
        len(a,3).
        len(b,2).
        on(a,m).
        on(b,m).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl no overlapping tasks", (uses, on)).
        __project__(ordered).
        __expect_models__(2).
        __expect_answer_set__(ordered(a,b)).
        __expect_answer_set__(ordered(b,a)).
    __end_example__.

    __test__("the order fixes the times").
        job(a).
        job(b).
        len(a,3).
        len(b,2).
        on(a,m).
        on(b,m).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl no overlapping tasks", (uses, on)).
        :- not ordered(b,a).
        __expect_value__(start(b), 0).
        __expect_value__(start(a), 2).
    __end_test__.

    __test__("tasks of duration 0 are ordered too").
        job(a).
        job(b).
        job(c).
        len(a,0).
        len(b,0).
        len(c,0).
        on(a,m).
        on(b,m).
        on(c,m).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl no overlapping tasks", (uses, on)).
        __project__(ordered).
        __expect_models__(6).
    __end_test__.

    __test__("different resources").
        job(a).
        job(b).
        len(a,3).
        len(b,2).
        on(a,m1).
        on(b,m2).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl no overlapping tasks", (uses, on)).
        __expect_value__(start(a), 0).
        __expect_value__(start(b), 0).
    __end_test__.

    {ordered(T1,T2); ordered(T2,T1)} = 1 :- uses(T1,R), uses(T2,R), T1 < T2.
    :- uses(T1,R), uses(T2,R), uses(T3,R), ordered(T1,T2), ordered(T2,T3), ordered(T3,T1).
    &diff{ end(T1) - start(T2) } <= 0 :- ordered(T1,T2).
__end__.

__template__("@dumbo/dl makespan within bound").
    __doc__(
        "Difference logic (clingo-dl): every task in `task/1` ends by the bound in `bound/1`, `end(Task) <= Bound`, on the theory variables of `@dumbo/dl task times`.",
        "Typical uses: with `@dumbo/dl no overlapping tasks`, the orders that meet a deadline."
    ).
    __topic__("scheduling").
    __theory__(dl).
    __input__(task, 1, "the tasks").
    __input__(bound, 1, "the largest end time").
    __variable__(end, 1, "the end time of a task").

    __example__.
        job(a).
        job(b).
        len(a,3).
        len(b,2).
        deadline(5).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl makespan within bound", (task, job), (bound, deadline)).
        __expect__(sat).
    __end_example__.

    __test__("one machine, a deadline too early").
        job(a).
        job(b).
        len(a,3).
        len(b,2).
        on(a,m).
        on(b,m).
        deadline(4).
        __apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
        __apply_template__("@dumbo/dl no overlapping tasks", (uses, on)).
        __apply_template__("@dumbo/dl makespan within bound", (task, job), (bound, deadline)).
        __expect__(unsat).
    __end_test__.

    &diff{ end(T) - 0 } <= B :- task(T), bound(B).
__end__.

__template__("@dumbo/csp variable domain").
    __doc__(
        "Constraint programming (clingcon): the integer variables in `domain(Variable,Min,Max)` take a value between Min and Max (both included).",
        "Variables are terms given by the facts; their values are `__value__(Variable,Value)` in tests, and every assignment is a different answer set. An empty domain (Min > Max) has no value."
    ).
    __topic__("logic and constraints").
    __theory__(clingcon).
    __input__(domain, 3, "(Variable,Min,Max)").

    __example__.
        range(x,1,3).
        __apply_template__("@dumbo/csp variable domain", (domain, range)).
        __project__(__value__).
        __expect_models__(3).
        __expect_possible__(__value__(x,1), __value__(x,3)).
    __end_example__.

    __test__("an empty domain").
        range(x,3,1).
        __apply_template__("@dumbo/csp variable domain", (domain, range)).
        __expect__(unsat).
    __end_test__.

    &dom{ Min..Max } = V :- domain(V,Min,Max).
    :- domain(V,Min,Max), Min > Max.
__end__.

__template__("@dumbo/csp all different").
    __doc__(
        "Constraint programming (clingcon): the integer variables of each group (`in_group(Variable,Group)`) take pairwise different values.",
        "Typical uses: with `@dumbo/csp variable domain`, permutations and puzzles without grounding the values."
    ).
    __topic__("logic and constraints").
    __theory__(clingcon).
    __input__(in_group, 2, "(Variable,Group)").

    __example__.
        range(x,1,2).
        range(y,1,2).
        row(x,r).
        row(y,r).
        __apply_template__("@dumbo/csp variable domain", (domain, range)).
        __apply_template__("@dumbo/csp all different", (in_group, row)).
        __project__(__value__).
        __expect_models__(2).
        __expect_answer_set__(__value__(x,1), __value__(y,2)).
    __end_example__.

    __test__("more variables than values").
        range(x,1,2).
        range(y,1,2).
        range(z,1,2).
        row(x,r).
        row(y,r).
        row(z,r).
        __apply_template__("@dumbo/csp variable domain", (domain, range)).
        __apply_template__("@dumbo/csp all different", (in_group, row)).
        __expect__(unsat).
    __end_test__.

    &distinct{ V : in_group(V,G) } :- in_group(_,G).
__end__.

__template__("@dumbo/csp linear inequalities").
    __doc__(
        "Constraint programming (clingcon): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on integer variables.",
        "A lower bound is an upper bound with negated coefficients. Typical uses: with `@dumbo/csp variable domain`, capacities and spending limits."
    ).
    __topic__("logic and constraints").
    __theory__(clingcon).
    __input__(coefficient, 3, "(Constraint,Variable,Coefficient): integers").
    __input__(bound, 2, "(Constraint,Bound): an integer").

    __example__.
        range(x,0,3).
        range(y,0,3).
        coef(c,x,2).
        coef(c,y,3).
        cap(c,6).
        __apply_template__("@dumbo/csp variable domain", (domain, range)).
        __apply_template__("@dumbo/csp linear inequalities", (coefficient, coef), (bound, cap)).
        __project__(__value__).
        __expect_models__(7).
        __expect_no_answer_set__(__value__(x,2), __value__(y,1)).
    __end_example__.

    __test__("a lower bound").
        range(x,0,3).
        coef(c,x,-1).
        cap(c,-3).
        __apply_template__("@dumbo/csp variable domain", (domain, range)).
        __apply_template__("@dumbo/csp linear inequalities", (coefficient, coef), (bound, cap)).
        __expect_value__(x, 3).
    __end_test__.

    &sum{ K*V : coefficient(C,V,K) } <= B :- bound(C,B).
__end__.

__template__("@dumbo/lpx linear inequalities").
    __doc__(
        "Linear programming (clingo-lpx): for each constraint C with `bound(C,B)`, the sum of K*V over `coefficient(C,V,K)` is at most B, on rational variables.",
        "The values are `__value__(Variable,Value)` in tests: integers as numbers, other rationals as strings (as \"1/3\"); clingo-lpx gives one solution per answer set. A lower bound is an upper bound with negated coefficients."
    ).
    __topic__("logic and constraints").
    __theory__(lpx).
    __input__(coefficient, 3, "(Constraint,Variable,Coefficient): integers").
    __input__(bound, 2, "(Constraint,Bound): an integer").

    __example__.
        coef(c,x,3).
        cap(c,1).
        coef(d,x,-3).
        cap(d,-1).
        __apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
        __expect_value__(x, "1/3").
    __end_example__.

    __test__("infeasible").
        coef(c,x,1).
        cap(c,0).
        coef(d,x,-1).
        cap(d,-1).
        __apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
        __expect__(unsat).
    __end_test__.

    &sum{ K*V : coefficient(C,V,K) } <= B :- bound(C,B).
__end__.

__template__("@dumbo/lpx maximize").
    __doc__(
        "Linear programming (clingo-lpx): maximize the sum of K*V over `objective(Variable,K)`, on rational variables.",
        "The objective is optimized by clingo-lpx, not by weak constraints: tests see the optimal values, and no cost. Typical uses: with `@dumbo/lpx linear inequalities`."
    ).
    __topic__("optimization").
    __theory__(lpx).
    __input__(objective, 2, "(Variable,Coefficient): an integer").

    __example__.
        coef(c,x,1).
        coef(c,y,1).
        cap(c,4).
        coef(d,x,1).
        cap(d,1).
        coef(e,x,-1).
        cap(e,0).
        coef(f,y,-1).
        cap(f,0).
        gain(x,1).
        gain(y,2).
        __apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
        __apply_template__("@dumbo/lpx maximize", (objective, gain)).
        __expect_value__(x, 0).
        __expect_value__(y, 4).
    __end_example__.

    __test__("unbounded variables, a bounded objective").
        coef(c,x,1).
        coef(c,y,1).
        cap(c,2).
        gain(x,1).
        gain(y,1).
        __apply_template__("@dumbo/lpx linear inequalities", (coefficient, coef), (bound, cap)).
        __apply_template__("@dumbo/lpx maximize", (objective, gain)).
        __expect__(sat).
    __end_test__.

    &maximize{ K*V : objective(V,K) }.
__end__.
