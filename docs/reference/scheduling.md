<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Scheduling

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/guess start times`](#dumboguess-start-times) | Guess a start time (`start/2`) in `time/1` for every task in `task/1`. |
| [`@dumbo/no overlapping tasks`](#dumbono-overlapping-tasks) | Require tasks using the same resource (`uses/2`) not to overlap in time: task T runs from `start(T,S)` to S + `duration(T,D)` (excluded). |
| [`@dumbo/task precedences`](#dumbotask-precedences) | Require every task T2 with `before(T1,T2)` to start after T1 ends: `start(T2,S2)` with S2 >= S1 + `duration(T1,D1)`. |
| [`@dumbo/resource usage over time`](#dumboresource-usage-over-time) | Compute, for every resource and time in `time/1`, the total demand (`usage(Resource,Time,Amount)`) of the tasks running at that time: task T uses… |
| [`@dumbo/task end times`](#dumbotask-end-times) | Compute the end time (`end(Task,S+D)`) of every task from `start(Task,S)` and `duration(Task,D)`; combine with `@dumbo/minimize the maximum` to minimize the… |
| [`@dumbo/time windows`](#dumbotime-windows) | Require every task to start no earlier than its release time (`release(Task,R)`) and to end no later than its deadline (`deadline(Task,D)`); tasks without one… |
| [`@dumbo/task lateness`](#dumbotask-lateness) | Compute the lateness (`lateness(Task,L)`, 0 if on time) of every task with a due date (`due(Task,D)`), and the late tasks (`late/1`). |
| [`@dumbo/tasks end by the horizon`](#dumbotasks-end-by-the-horizon) | Require every task to end by the horizon: a task T with `start(T,S)` and `duration(T,D)` occupies the time steps S..S+D-1, and the last of them must be at… |
| [`@dumbo/dl task times`](#dumbodl-task-times) | Difference logic (clingo-dl): integer start and end times of the tasks in `task/1`, as the theory variables `start(Task)` and `end(Task)`, with start >= 0 and… |
| [`@dumbo/dl task precedences`](#dumbodl-task-precedences) | Difference logic (clingo-dl): every task T2 with `before(T1,T2)` starts after T1 ends, `end(T1) <= start(T2)`, on the theory variables of `@dumbo/dl task… |
| [`@dumbo/dl no overlapping tasks`](#dumbodl-no-overlapping-tasks) | Difference logic (clingo-dl): tasks using the same resource (`uses(Task,Resource)`) do not overlap, on the theory variables of `@dumbo/dl task times`; the… |
| [`@dumbo/dl makespan within bound`](#dumbodl-makespan-within-bound) | Difference logic (clingo-dl): every task in `task/1` ends by the bound in `bound/1`, `end(Task) <= Bound`, on the theory variables of `@dumbo/dl task times`. |

### `@dumbo/guess start times`

Guess a start time (`start/2`) in `time/1` for every task in `task/1`.

| | predicate | |
|---|---|---|
| input | `task/1` | the tasks |
| input | `time/1` | the possible start times |
| output | `start(Task,Start)` | the start time |

Size: about 1000 elements; beyond that, grounding is what takes too long.

```prolog
job(a).
slot(0).
begins(a,0).
__apply_template__("@dumbo/guess start times", (task, job), (time, slot), (start, begins)).
__expect_model__(begins(a,0)).
```

<details><summary>More cases</summary>

```prolog
job(a).
slot(0).
slot(1).
__apply_template__("@dumbo/guess start times", (task, job), (time, slot), (start, begins)).
__project__(begins).
__expect_models__(2).
```

</details>

### `@dumbo/no overlapping tasks`

Require tasks using the same resource (`uses/2`) not to overlap in time: task T runs from `start(T,S)` to S + `duration(T,D)` (excluded). Typical uses: one machine, room or person at a time; `start/2` is usually guessed (see [`@dumbo/guess start times`](scheduling.md#dumboguess-start-times)).

| | predicate | |
|---|---|---|
| input | `start(Task,Start)` | the start time |
| input | `duration(Task,Duration)` |  |
| input | `uses(Task,Resource)` |  |

Size: about 200 elements; beyond that, solving is what takes too long.

```prolog
begins(a,0).
begins(b,2).
lasts(a,2).
lasts(b,1).
on_machine(a,m).
on_machine(b,m).
__apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
begins(a,0).
begins(b,1).
lasts(a,2).
lasts(b,1).
on_machine(a,m).
on_machine(b,m).
__apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
__expect__(unsat).
```

```prolog
begins(a,0).
begins(b,1).
lasts(a,2).
lasts(b,1).
on_machine(a,m1).
on_machine(b,m2).
__apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
__expect__(sat).
```

A task of duration 0 runs at no time:

```prolog
begins(a,0).
begins(b,1).
lasts(a,2).
lasts(b,0).
on_machine(a,m).
on_machine(b,m).
__apply_template__("@dumbo/no overlapping tasks", (start, begins), (duration, lasts), (uses, on_machine)).
__expect__(sat).
```

</details>

### `@dumbo/task precedences`

Require every task T2 with `before(T1,T2)` to start after T1 ends: `start(T2,S2)` with S2 >= S1 + `duration(T1,D1)`. Give the possible start times in `time/1` (all of them, as for [`@dumbo/guess start times`](scheduling.md#dumboguess-start-times)) when start times are guessed over a long horizon: grounding is then linear in the time points for each precedence instead of quadratic.

| | predicate | |
|---|---|---|
| input | `start(Task,Start)` | the start time |
| input | `duration(Task,Duration)` |  |
| input | `before(T1,T2)` | T1 must end before T2 starts |
| input (optional) | `time/1` | all the possible start times (as for `@dumbo/guess start times`): makes grounding linear in the time points for each precedence (otherwise quadratic) |

Size: about 50 elements; beyond that, solving is what takes too long.

Too slow? Map the optional input `time/1`: the ground program is much smaller.

```prolog
begins(a,0).
begins(b,2).
lasts(a,2).
requires_done(a,b).
__apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
begins(a,0).
begins(b,1).
lasts(a,2).
requires_done(a,b).
__apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done)).
__expect__(unsat).
```

With the time points, gaps among them:

```prolog
slot(0;1;3;4;7;9).
job(a;b;c).
lasts(a,2).
lasts(b,1).
lasts(c,3).
requires_done(a,b).
requires_done(b,c).
__apply_template__("@dumbo/guess start times", (task, job), (time, slot), (start, begins)).
__apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
__project__(begins).
__expect_models__(14).
```

With the time points, an end after the last one:

```prolog
slot(0..5).
begins(a,4).
begins(b,5).
lasts(a,3).
requires_done(a,b).
__apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
__expect__(unsat).
```

With the time points, every duration counts:

```prolog
slot(0..5).
begins(a,0).
begins(b,2).
lasts(a,2).
lasts(a,3).
requires_done(a,b).
__apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
__expect__(unsat).
```

With the time points, zero duration:

```prolog
slot(0..5).
begins(a,2).
begins(b,2).
lasts(a,0).
requires_done(a,b).
__apply_template__("@dumbo/task precedences", (start, begins), (duration, lasts), (before, requires_done), (time, slot)).
__expect__(sat).
```

</details>

### `@dumbo/resource usage over time`

Compute, for every resource and time in `time/1`, the total demand (`usage(Resource,Time,Amount)`) of the tasks running at that time: task T uses `demand(T,Resource,Amount)` from `start(T,S)` to S + `duration(T,D)` (excluded). Times without running tasks have usage 0. For a capacity: `:- usage(R,T,U), capacity(R,C), U > C.`.

| | predicate | |
|---|---|---|
| input | `time/1` | the time points to report |
| input | `start(Task,Start)` | the start time |
| input | `duration(Task,Duration)` |  |
| input | `demand(Task,Resource,Amount)` |  |
| output | `usage(Resource,Time,Amount)` | the total amount in use |

Size: about 100 elements; beyond that, grounding is what takes too long.

```prolog
hour(0..2).
begins(a,0).
begins(b,1).
lasts(a,2).
lasts(b,2).
needs(a,crew,2).
needs(b,crew,3).
__apply_template__("@dumbo/resource usage over time", (time, hour), (start, begins), (duration, lasts), (demand, needs), (usage, in_use)).
__expect_model__(in_use(crew,0,2), in_use(crew,1,5), in_use(crew,2,3)).
```

<details><summary>More cases</summary>

Two resources and idle times:

```prolog
hour(0..3).
begins(a,0).
lasts(a,1).
needs(a,crew,1).
needs(a,crane,2).
__apply_template__("@dumbo/resource usage over time", (time, hour), (start, begins), (duration, lasts), (demand, needs), (usage, in_use)).
__expect_model__(in_use(crane,0,2), in_use(crane,1,0), in_use(crane,2,0), in_use(crane,3,0), in_use(crew,0,1),
            in_use(crew,1,0), in_use(crew,2,0), in_use(crew,3,0)).
```

</details>

### `@dumbo/task end times`

Compute the end time (`end(Task,S+D)`) of every task from `start(Task,S)` and `duration(Task,D)`; combine with [`@dumbo/minimize the maximum`](optimization.md#dumbominimize-the-maximum) to minimize the makespan.

| | predicate | |
|---|---|---|
| input | `start(Task,Start)` | the start time |
| input | `duration(Task,Duration)` |  |
| output | `end(Task,End)` | the end time |

Size: about 400 elements; beyond that, grounding is what takes too long.

```prolog
begins(a,2).
lasts(a,3).
__apply_template__("@dumbo/task end times", (start, begins), (duration, lasts), (end, finishes)).
__expect_model__(finishes(a,5)).
```

<details><summary>More cases</summary>

Several tasks:

```prolog
begins(a,0).
begins(b,4).
lasts(a,4).
lasts(b,1).
__apply_template__("@dumbo/task end times", (start, begins), (duration, lasts), (end, finishes)).
__expect_model__(finishes(a,4), finishes(b,5)).
```

</details>

### `@dumbo/time windows`

Require every task to start no earlier than its release time (`release(Task,R)`) and to end no later than its deadline (`deadline(Task,D)`); tasks without one of them are not constrained by it.

| | predicate | |
|---|---|---|
| input | `start(Task,Start)` | the start time |
| input | `duration(Task,Duration)` |  |
| input (optional) | `release(Task,Earliest)` | the earliest start |
| input (optional) | `deadline(Task,Latest)` | the latest end |

Size: about 400 elements; beyond that, grounding is what takes too long.

```prolog
begins(a,2).
lasts(a,3).
available_from(a,1).
due_by(a,5).
__apply_template__("@dumbo/time windows", (start, begins), (duration, lasts), (release, available_from), (deadline, due_by)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
begins(a,0).
lasts(a,3).
available_from(a,1).
__apply_template__("@dumbo/time windows", (start, begins), (duration, lasts), (release, available_from), (deadline, due_by)).
__expect__(unsat).
```

```prolog
begins(a,2).
lasts(a,3).
due_by(a,4).
__apply_template__("@dumbo/time windows", (start, begins), (duration, lasts), (release, available_from), (deadline, due_by)).
__expect__(unsat).
```

</details>

### `@dumbo/task lateness`

Compute the lateness (`lateness(Task,L)`, 0 if on time) of every task with a due date (`due(Task,D)`), and the late tasks (`late/1`). Combine with [`@dumbo/minimize the maximum`](optimization.md#dumbominimize-the-maximum) (maximum lateness) or [`@dumbo/minimize selected`](optimization.md#dumbominimize-selected) on `late/1` (number of late tasks).

| | predicate | |
|---|---|---|
| input | `start(Task,Start)` | the start time |
| input | `duration(Task,Duration)` |  |
| input | `due(Task,Due)` | the due date |
| output | `lateness(Task,Lateness)` | time units after the due date, or 0 |
| output | `late/1` | the tasks ending after their due date |

Size: about 400 elements; beyond that, grounding is what takes too long.

```prolog
begins(a,2).
begins(b,0).
lasts(a,3).
lasts(b,1).
due_by(a,4).
due_by(b,4).
__apply_template__("@dumbo/task lateness", (start, begins), (duration, lasts), (due, due_by), (lateness, delay), (late, overdue)).
__expect_model__(delay(a,1), delay(b,0), overdue(a)).
```

<details><summary>More cases</summary>

On time, and no due date:

```prolog
begins(a,1).
begins(b,0).
lasts(a,3).
lasts(b,1).
due_by(a,4).
__apply_template__("@dumbo/task lateness", (start, begins), (duration, lasts), (due, due_by), (lateness, delay), (late, overdue)).
__project__(overdue).
__expect_model__(delay(a,0)).
```

</details>

### `@dumbo/tasks end by the horizon`

Require every task to end by the horizon: a task T with `start(T,S)` and `duration(T,D)` occupies the time steps S..S+D-1, and the last of them must be at most H, the largest time step of `time/1` (S + D - 1 <= H). Typical uses: with [`@dumbo/guess start times`](scheduling.md#dumboguess-start-times), so that guessed start times leave room for the whole task.

| | predicate | |
|---|---|---|
| input | `start(Task,Start)` | the start time |
| input | `duration(Task,Duration)` |  |
| input | `time/1` | the time steps |

Size: about 400 elements; beyond that, grounding is what takes too long.

```prolog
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
```

<details><summary>More cases</summary>

The last time step is used:

```prolog
slot(0..3).
at(a,2).
len(a,2).
__apply_template__("@dumbo/tasks end by the horizon", (start, at), (duration, len), (time, slot)).
__expect__(sat).
```

One step past the horizon:

```prolog
slot(0..3).
at(a,3).
len(a,2).
__apply_template__("@dumbo/tasks end by the horizon", (start, at), (duration, len), (time, slot)).
__expect__(unsat).
```

</details>

### `@dumbo/dl task times`

Difference logic (clingo-dl): integer start and end times of the tasks in `task/1`, as the theory variables `start(Task)` and `end(Task)`, with start >= 0 and end = start + `duration(Task,D)`. Times are not grounded, so horizons can be large. The values are `__value__(start(Task),S)` and `__value__(end(Task),E)` in tests: clingo-dl gives one solution per answer set (usually the earliest times, but this is not guaranteed). See [`@dumbo/guess start times`](scheduling.md#dumboguess-start-times) for grounded times.

| | predicate | |
|---|---|---|
| input | `task/1` | the tasks |
| input | `duration(Task,Duration)` |  |
| variable | `start/1` | the start time of a task |
| variable | `end/1` | the end time of a task |

Needs the theory `dl`.

```prolog
job(a).
len(a,3).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len), (start, begins), (end, ends)).
__expect_value__(begins(a), 0).
__expect_value__(ends(a), 3).
```

<details><summary>More cases</summary>

A start later than 0:

```prolog
job(a).
len(a,3).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len), (start, begins), (end, ends)).
&diff{ 0 - begins(a) } <= -5.
__expect_value__(begins(a), 5).
__expect_value__(ends(a), 8).
```

No negative start:

```prolog
job(a).
len(a,3).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len), (start, begins), (end, ends)).
&diff{ begins(a) - 0 } <= -1.
__expect__(unsat).
```

</details>

### `@dumbo/dl task precedences`

Difference logic (clingo-dl): every task T2 with `before(T1,T2)` starts after T1 ends, `end(T1) <= start(T2)`, on the theory variables of [`@dumbo/dl task times`](scheduling.md#dumbodl-task-times). See [`@dumbo/task precedences`](scheduling.md#dumbotask-precedences) for grounded times.

| | predicate | |
|---|---|---|
| input | `before(T1,T2)` | T1 ends before T2 starts |
| variable | `start/1` | the start time of a task |
| variable | `end/1` | the end time of a task |

Needs the theory `dl`.

```prolog
job(a).
job(b).
len(a,3).
len(b,2).
first(a,b).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
__apply_template__("@dumbo/dl task precedences", (before, first)).
__expect_value__(start(b), 3).
__expect_value__(end(b), 5).
```

<details><summary>More cases</summary>

A cycle of precedences:

```prolog
job(a).
job(b).
len(a,1).
len(b,1).
first(a,b).
first(b,a).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
__apply_template__("@dumbo/dl task precedences", (before, first)).
__expect__(unsat).
```

</details>

### `@dumbo/dl no overlapping tasks`

Difference logic (clingo-dl): tasks using the same resource (`uses(Task,Resource)`) do not overlap, on the theory variables of [`@dumbo/dl task times`](scheduling.md#dumbodl-task-times); the order of each pair is guessed (`ordered(T1,T2)`: T1 ends before T2 starts). Each answer set is an order of the tasks on each resource (also with tasks of duration 0: the orders have no cycles, at a cost cubic in the tasks of a resource). See [`@dumbo/no overlapping tasks`](scheduling.md#dumbono-overlapping-tasks) for grounded times.

| | predicate | |
|---|---|---|
| input | `uses(Task,Resource)` |  |
| output | `ordered(T1,T2)` | T1 and T2 share a resource, and T1 ends before T2 starts |
| variable | `start/1` | the start time of a task |
| variable | `end/1` | the end time of a task |

Needs the theory `dl`.

```prolog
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
```

<details><summary>More cases</summary>

The order fixes the times:

```prolog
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
```

Tasks of duration 0 are ordered too:

```prolog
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
```

Different resources:

```prolog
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
```

</details>

### `@dumbo/dl makespan within bound`

Difference logic (clingo-dl): every task in `task/1` ends by the bound in `bound/1`, `end(Task) <= Bound`, on the theory variables of [`@dumbo/dl task times`](scheduling.md#dumbodl-task-times). Typical uses: with [`@dumbo/dl no overlapping tasks`](scheduling.md#dumbodl-no-overlapping-tasks), the orders that meet a deadline.

| | predicate | |
|---|---|---|
| input | `task/1` | the tasks |
| input | `bound/1` | the largest end time |
| variable | `end/1` | the end time of a task |

Needs the theory `dl`.

```prolog
job(a).
job(b).
len(a,3).
len(b,2).
deadline(5).
__apply_template__("@dumbo/dl task times", (task, job), (duration, len)).
__apply_template__("@dumbo/dl makespan within bound", (task, job), (bound, deadline)).
__expect__(sat).
```

<details><summary>More cases</summary>

One machine, a deadline too early:

```prolog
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
```

</details>
