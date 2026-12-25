<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->

# Planning

[All topics](README.md)

| template | |
|---|---|
| [`@dumbo/inertia`](#dumboinertia) | Frame axiom for planning: a fluent holding at time T keeps holding at T+1 unless it is terminated at T+1. |
| [`@dumbo/one action per step`](#dumboone-action-per-step) | Guess exactly one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`. |
| [`@dumbo/action preconditions`](#dumboaction-preconditions) | Require that an action occurring at T (`occurs(Action,T)`) has all its preconditions (`precondition(Action,Fluent)`) true at T-1 (`holds(Fluent,T-1)`). |
| [`@dumbo/goal at horizon`](#dumbogoal-at-horizon) | Require every fluent in `goal/1` to hold (`holds(Fluent,T)`) at the last time step of `time/1`. |
| [`@dumbo/fluent always holds`](#dumbofluent-always-holds) | Require every fluent in `always/1` to hold (`holds(Fluent,T)`) at every time step of `time/1` (an invariant or safety condition). |
| [`@dumbo/fluent eventually holds`](#dumbofluent-eventually-holds) | Require every fluent in `eventually/1` to hold (`holds(Fluent,T)`) at some time step of `time/1`. |
| [`@dumbo/fluent never holds`](#dumbofluent-never-holds) | Require every fluent in `never/1` to be false (no `holds(Fluent,T)`) at every time step of `time/1`. |
| [`@dumbo/actions without gaps`](#dumboactions-without-gaps) | Guess at most one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`, with no idle step before an action: plans of any length… |
| [`@dumbo/action effects`](#dumboaction-effects) | Effects of actions: an action occurring at T (`occurs(Action,T)`) makes the fluents in `adds(Action,Fluent)` true and those in `deletes(Action,Fluent)` false… |
| [`@dumbo/parallel actions`](#dumboparallel-actions) | Guess any set of actions (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`, where conflicting actions never occur together. |
| [`@dumbo/minimize plan length`](#dumbominimize-plan-length) | Minimize the last time step with an action (`occurs(Action,T)`), reported in `plan_length/1` (0 for the empty plan). |
| [`@dumbo/earliest goal time`](#dumboearliest-goal-time) | Compute the earliest time step (`goal_time/1`) of `time/1` at which every fluent in `goal/1` holds at once (`holds(Fluent,T)`); unsatisfiable when there is… |
| [`@dumbo/STRIPS state transition`](#dumbostrips-state-transition) | Compute the fluents that hold at each time step (`holds(Fluent,T)`) of `time/1` from the initial fluents (`init/1`) and the actions that occur… |
| [`@dumbo/inertia of multi-valued fluents`](#dumboinertia-of-multi-valued-fluents) | Frame axiom for multi-valued fluents: a fluent keeps its value (`value(Fluent,Value,T)`) from T to T+1 unless it is assigned at T+1… |
| [`@dumbo/multi-valued action effects`](#dumbomulti-valued-action-effects) | Effects of actions on multi-valued fluents: an action occurring at T (`occurs(Action,T)`) gives Fluent the Value in `sets(Action,Fluent,Value)` at T. |
| [`@dumbo/no repeated state`](#dumbono-repeated-state) | Require the states at different time steps to differ: no two time steps of `time/1` have the same values of the fluents (`value(Fluent,Value,T)`). |
| [`@dumbo/incremental inertia`](#dumboincremental-inertia) | Frame axiom for incremental planning (clingo's incmode): `holds(Fluent,0)` for the fluents in `init/1`, and at each step t a fluent holds if it is initiated… |
| [`@dumbo/incremental one action per step`](#dumboincremental-one-action-per-step) | Guess exactly one action (`occurs(Action,t)`) among `action/1` at each step t of incremental planning (clingo's incmode). |
| [`@dumbo/incremental action effects`](#dumboincremental-action-effects) | Effects of actions at each step t of incremental planning (clingo's incmode): an action occurring at t (`occurs(Action,t)`) makes the fluents in… |
| [`@dumbo/incremental action preconditions`](#dumboincremental-action-preconditions) | Require at each step t of incremental planning (clingo's incmode) that an action occurring at t (`occurs(Action,t)`) has all its preconditions… |
| [`@dumbo/incremental goal`](#dumboincremental-goal) | Require every fluent in `goal/1` to hold (`holds(Fluent,t)`) at the horizon t of incremental planning (clingo's incmode), the step where the external… |
| [`@dumbo/incremental STRIPS state transition`](#dumboincremental-strips-state-transition) | Compute the fluents that hold at each step t of incremental planning (clingo's incmode), `holds(Fluent,t)`, from the initial fluents (`init/1`) and the… |
| [`@dumbo/incremental STRIPS planning`](#dumboincremental-strips-planning) | Find a shortest plan by incremental solving (clingo's incmode): one action of `action/1` per step (`occurs(Action,T)`), STRIPS preconditions and effects from… |

### `@dumbo/inertia`

Frame axiom for planning: a fluent holding at time T keeps holding at T+1 unless it is terminated at T+1. Fluents initially true are in `init/1`, effects of actions in `initiated/2` and `terminated/2` (both at the time step they take effect), time steps in `time/1`. A fluent both initiated and terminated at T holds at T.

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps, consecutive integers starting from 0 |
| input (optional) | `init/1` | fluents true at time 0 |
| input (optional) | `initiated(Fluent,T)` | Fluent becomes true at T |
| input (optional) | `terminated(Fluent,T)` | Fluent becomes false at T |
| output | `holds(Fluent,T)` | Fluent is true at T |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..3).
initially(pump).
turned_off(pump,2).
turned_on(pump,3).
__apply_template__("@dumbo/inertia", (time, step), (init, initially), (initiated, turned_on), (terminated, turned_off), (holds, running)).
__expect_model__(running(pump,0), running(pump,1), running(pump,3)).
```

<details><summary>More cases</summary>

Initiated later, and never terminated:

```prolog
step(0..2).
turned_on(pump,1).
initially(heater).
__apply_template__("@dumbo/inertia", (time, step), (init, initially), (initiated, turned_on), (terminated, turned_off), (holds, running)).
__expect_model__(running(heater,0), running(heater,1), running(heater,2), running(pump,1), running(pump,2)).
```

Initiated and terminated at the same step:

```prolog
step(0..2).
initially(pump).
turned_on(pump,1).
turned_off(pump,1).
turned_off(pump,2).
__apply_template__("@dumbo/inertia", (time, step), (init, initially), (initiated, turned_on), (terminated, turned_off), (holds, running)).
__expect_model__(running(pump,0), running(pump,1)).
```

</details>

### `@dumbo/one action per step`

Guess exactly one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`. Add a `noop` action if steps may be idle. Actions occurring at T take effect at T (see [`@dumbo/inertia`](planning.md#dumboinertia)).

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps, starting from 0 |
| input | `action/1` | the actions |
| output | `occurs(Action,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..1).
move(left).
do(left,1).
__apply_template__("@dumbo/one action per step", (time, step), (action, move), (occurs, do)).
__expect_model__(do(left,1)).
```

<details><summary>More cases</summary>

One action at each step after 0:

```prolog
step(0..2).
move(left).
move(right).
__apply_template__("@dumbo/one action per step", (time, step), (action, move), (occurs, do)).
__expect_models__(4).
__expect_false__(do(left,0), do(right,0)).
```

</details>

### `@dumbo/action preconditions`

Require that an action occurring at T (`occurs(Action,T)`) has all its preconditions (`precondition(Action,Fluent)`) true at T-1 (`holds(Fluent,T-1)`).

| | predicate | |
|---|---|---|
| input | `occurs(Action,T)` |  |
| input | `precondition(Action,Fluent)` |  |
| input | `holds(Fluent,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
do(open,1).
requires(open,unlocked).
true_at(unlocked,0).
__apply_template__("@dumbo/action preconditions", (occurs, do), (precondition, requires), (holds, true_at)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
do(open,1).
requires(open,unlocked).
true_at(unlocked,1).
__apply_template__("@dumbo/action preconditions", (occurs, do), (precondition, requires), (holds, true_at)).
__expect__(unsat).
```

</details>

### `@dumbo/goal at horizon`

Require every fluent in `goal/1` to hold (`holds(Fluent,T)`) at the last time step of `time/1`.

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps |
| input | `goal/1` | the fluents to achieve |
| input | `holds(Fluent,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..2).
wanted(gate_open).
true_at(gate_open,2).
__apply_template__("@dumbo/goal at horizon", (time, step), (goal, wanted), (holds, true_at)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
step(0..2).
wanted(gate_open).
true_at(gate_open,1).
__apply_template__("@dumbo/goal at horizon", (time, step), (goal, wanted), (holds, true_at)).
__expect__(unsat).
```

</details>

### `@dumbo/fluent always holds`

Require every fluent in `always/1` to hold (`holds(Fluent,T)`) at every time step of `time/1` (an invariant or safety condition).

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps |
| input | `always/1` | the fluents that must always hold |
| input | `holds(Fluent,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..1).
invariant(safe).
true_at(safe,0).
true_at(safe,1).
__apply_template__("@dumbo/fluent always holds", (time, step), (always, invariant), (holds, true_at)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
step(0..1).
invariant(safe).
true_at(safe,0).
__apply_template__("@dumbo/fluent always holds", (time, step), (always, invariant), (holds, true_at)).
__expect__(unsat).
```

</details>

### `@dumbo/fluent eventually holds`

Require every fluent in `eventually/1` to hold (`holds(Fluent,T)`) at some time step of `time/1`.

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps |
| input | `eventually/1` | the fluents that must hold at some time |
| input | `holds(Fluent,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..2).
visit(at_shop).
true_at(at_shop,1).
__apply_template__("@dumbo/fluent eventually holds", (time, step), (eventually, visit), (holds, true_at)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
step(0..2).
visit(at_shop).
true_at(at_shop,5).
__apply_template__("@dumbo/fluent eventually holds", (time, step), (eventually, visit), (holds, true_at)).
__expect__(unsat).
```

</details>

### `@dumbo/fluent never holds`

Require every fluent in `never/1` to be false (no `holds(Fluent,T)`) at every time step of `time/1`.

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps |
| input | `never/1` | the fluents that must never hold |
| input | `holds(Fluent,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..1).
forbidden(collision).
true_at(collision,3).
__apply_template__("@dumbo/fluent never holds", (time, step), (never, forbidden), (holds, true_at)).
__expect__(sat).
```

<details><summary>More cases</summary>

```prolog
step(0..1).
forbidden(collision).
true_at(collision,1).
__apply_template__("@dumbo/fluent never holds", (time, step), (never, forbidden), (holds, true_at)).
__expect__(unsat).
```

</details>

### `@dumbo/actions without gaps`

Guess at most one action (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`, with no idle step before an action: plans of any length up to the horizon, padded with idle steps at the end. See [`@dumbo/one action per step`](planning.md#dumboone-action-per-step) for exactly one action per step.

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps, starting from 0 |
| input | `action/1` | the actions |
| output | `occurs(Action,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..2).
move(left).
do(left,1).
:- do(left,2).
__apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
```

<details><summary>More cases</summary>

```prolog
step(0..2).
move(left).
:- not do(left,2).
:- do(left,1).
__apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
__expect__(unsat).
```

```prolog
step(0..2).
move(left).
do(left,1).
:- do(left,2).
__apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
__expect_model__(do(left,1)).
```

```prolog
step(0..2).
move(left).
:- do(_,_).
__apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
__expect__(sat).
```

</details>

### `@dumbo/action effects`

Effects of actions: an action occurring at T (`occurs(Action,T)`) makes the fluents in `adds(Action,Fluent)` true and those in `deletes(Action,Fluent)` false at T. They are given in `initiated/2` and `terminated/2`, ready for [`@dumbo/inertia`](planning.md#dumboinertia). A fluent both added and deleted at T is added.

| | predicate | |
|---|---|---|
| input | `occurs(Action,T)` |  |
| input | `adds(Action,Fluent)` |  |
| input (optional) | `deletes(Action,Fluent)` |  |
| output | `initiated(Fluent,T)` | Fluent becomes true at T |
| output | `terminated(Fluent,T)` | Fluent becomes false at T |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..2).
initially(dry).
switches_on(spray,wet).
switches_off(spray,dry).
do(spray,2).
__apply_template__("@dumbo/action effects", (occurs, do), (adds, switches_on), (deletes, switches_off)).
__apply_template__("@dumbo/inertia", (time, step), (init, initially), (holds, state)).
__project__(state).
__expect_model__(state(dry,0), state(dry,1), state(wet,2)).
```

<details><summary>More cases</summary>

Added wins:

```prolog
occurs(a,1).
adds(a,f).
deletes(a,f).
__apply_template__("@dumbo/action effects").
__expect_model__(initiated(f,1)).
```

</details>

### `@dumbo/parallel actions`

Guess any set of actions (`occurs(Action,T)`) among `action/1` for every time step T > 0 in `time/1`, where conflicting actions never occur together. Two actions conflict if they are in `mutex/2` (in any order), or if one deletes a fluent (`deletes(Action,Fluent)`) that the other adds (`adds/2`) or requires (`precondition/2`).

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps, starting from 0 |
| input | `action/1` | the actions |
| input (optional) | `mutex(Action,Action)` | actions that cannot occur together |
| input (optional) | `adds(Action,Fluent)` |  |
| input (optional) | `deletes(Action,Fluent)` |  |
| input (optional) | `precondition(Action,Fluent)` |  |
| output | `occurs(Action,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..1).
task(paint).
task(sand).
task(sweep).
requires(paint,dry).
removes(sand,dry).
exclusive(sweep,sand).
__apply_template__("@dumbo/parallel actions", (time, step), (action, task), (mutex, exclusive), (deletes, removes), (precondition, requires), (occurs, do)).
__expect_models__(5).
__expect_possible__(do(paint,1), do(sweep,1)).
```

<details><summary>More cases</summary>

Deleting a precondition:

```prolog
time(0..1).
action(a).
action(b).
deletes(a,f).
precondition(b,f).
__apply_template__("@dumbo/parallel actions").
__expect_models__(3).
```

</details>

### `@dumbo/minimize plan length`

Minimize the last time step with an action (`occurs(Action,T)`), reported in `plan_length/1` (0 for the empty plan). Actions in `idle/1` (e.g. `noop`) are not counted. The cost has priority `level/1` (default 0). Use it with [`@dumbo/actions without gaps`](planning.md#dumboactions-without-gaps) or [`@dumbo/parallel actions`](planning.md#dumboparallel-actions).

| | predicate | |
|---|---|---|
| input | `occurs(Action,T)` |  |
| input (optional) | `idle/1` | actions that are not counted |
| input (optional) | `level/1` | priority of the cost (default 0) |
| output | `plan_length/1` | the last time step with an action |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..3).
move(go).
move(wait).
goal(T) :- do(go,T).
__apply_template__("@dumbo/actions without gaps", (time, step), (action, move), (occurs, do)).
:- not goal(_).
__apply_template__("@dumbo/minimize plan length", (occurs, do), (plan_length, length)).
__project__(do, length).
__expect_model__(do(go,1), length(1)).
```

<details><summary>More cases</summary>

Idle actions are not counted:

```prolog
occurs(a,1).
occurs(noop,3).
idle(noop).
__apply_template__("@dumbo/minimize plan length").
__project__(plan_length).
__expect_model__(plan_length(1)).
```

Empty plan:

```prolog
time(0..2).
__apply_template__("@dumbo/minimize plan length").
__expect_model__(plan_length(0)).
```

</details>

### `@dumbo/earliest goal time`

Compute the earliest time step (`goal_time/1`) of `time/1` at which every fluent in `goal/1` holds at once (`holds(Fluent,T)`); unsatisfiable when there is none. Typical uses: the shortest plan within a horizon that is only a bound, minimizing `goal_time/1`. Unlike [`@dumbo/fluent eventually holds`](planning.md#dumbofluent-eventually-holds), the goals must hold together.

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps |
| input | `goal/1` | the fluents to achieve |
| input | `holds(Fluent,T)` |  |
| output | `goal_time/1` | the earliest time at which every goal holds |

Size: at least 4000 elements (the largest input tried).

```prolog
t(0..3).
wanted(p).
wanted(q).
at(p,1).
at(p,2).
at(q,2).
at(p,3).
at(q,3).
__apply_template__("@dumbo/earliest goal time", (time, t), (goal, wanted), (holds, at), (goal_time, reached)).
__expect_true__(reached(2)).
__expect_false__(reached(3)).
```

<details><summary>More cases</summary>

The goals never hold together:

```prolog
t(0..2).
wanted(p).
wanted(q).
at(p,1).
at(q,2).
__apply_template__("@dumbo/earliest goal time", (time, t), (goal, wanted), (holds, at), (goal_time, reached)).
__expect__(unsat).
```

No goal: the first time step:

```prolog
t(0..2).
__apply_template__("@dumbo/earliest goal time", (time, t), (goal, wanted), (holds, at), (goal_time, reached)).
__expect_model__(reached(0)).
```

</details>

### `@dumbo/STRIPS state transition`

Compute the fluents that hold at each time step (`holds(Fluent,T)`) of `time/1` from the initial fluents (`init/1`) and the actions that occur (`occurs(Action,T)`), with STRIPS effects (`adds/2`, `deletes/2`) and inertia; an action needs its preconditions (`precondition/2`) at the step before it. An add wins over a delete. It combines [`@dumbo/action effects`](planning.md#dumboaction-effects), [`@dumbo/inertia`](planning.md#dumboinertia) and [`@dumbo/action preconditions`](planning.md#dumboaction-preconditions). Typical uses: checking a given plan, or with `occurs/2` guessed by [`@dumbo/one action per step`](planning.md#dumboone-action-per-step) or [`@dumbo/actions without gaps`](planning.md#dumboactions-without-gaps), and the goal by [`@dumbo/goal at horizon`](planning.md#dumbogoal-at-horizon) or [`@dumbo/earliest goal time`](planning.md#dumboearliest-goal-time).

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps, consecutive integers starting from 0 |
| input (optional) | `init/1` | fluents true at time 0 |
| input | `occurs(Action,T)` |  |
| input (optional) | `precondition(Action,Fluent)` |  |
| input | `adds(Action,Fluent)` |  |
| input (optional) | `deletes(Action,Fluent)` |  |
| output | `holds(Fluent,T)` |  |

Size: at least 4000 elements (the largest input tried).

```prolog
t(0..1).
start(p).
does(a,1).
pre(a,p).
add(a,q).
del(a,p).
__apply_template__("@dumbo/STRIPS state transition", (time, t), (init, start), (occurs, does), (precondition, pre), (adds, add), (deletes, del), (holds, true_at)).
__project__(true_at).
__expect_model__(true_at(p,0), true_at(q,1)).
```

<details><summary>More cases</summary>

Inertia keeps what no action touches:

```prolog
t(0..2).
start(r).
does(b,1).
does(b,2).
add(b,s).
__apply_template__("@dumbo/STRIPS state transition", (time, t), (init, start), (occurs, does), (precondition, pre), (adds, add), (deletes, del), (holds, true_at)).
__project__(true_at).
__expect_model__(true_at(r,0), true_at(r,1), true_at(s,1), true_at(r,2), true_at(s,2)).
```

A precondition that does not hold:

```prolog
t(0..1).
does(a,1).
pre(a,p).
add(a,q).
__apply_template__("@dumbo/STRIPS state transition", (time, t), (init, start), (occurs, does), (precondition, pre), (adds, add), (deletes, del), (holds, true_at)).
__expect__(unsat).
```

An add wins over a delete:

```prolog
t(0..1).
start(p).
does(a,1).
add(a,p).
del(a,p).
__apply_template__("@dumbo/STRIPS state transition", (time, t), (init, start), (occurs, does), (precondition, pre), (adds, add), (deletes, del), (holds, true_at)).
__project__(true_at).
__expect_model__(true_at(p,0), true_at(p,1)).
```

No action: the initial state persists:

```prolog
t(0..2).
start(p).
pre(a,p).
add(a,q).
del(a,p).
__apply_template__("@dumbo/STRIPS state transition", (time, t), (init, start), (occurs, does), (precondition, pre), (adds, add), (deletes, del), (holds, true_at)).
__project__(true_at).
__expect_model__(true_at(p,0), true_at(p,1), true_at(p,2)).
```

</details>

### `@dumbo/inertia of multi-valued fluents`

Frame axiom for multi-valued fluents: a fluent keeps its value (`value(Fluent,Value,T)`) from T to T+1 unless it is assigned at T+1 (`assigned(Fluent,Value,T+1)`). A fluent has at most one value at each time step, so two different values at once are unsatisfiable. Initial values are in `init/2`, overridden by assignments at time 0; time steps in `time/1`. A fluent with no initial value has none until assigned. Assignments by actions come from [`@dumbo/multi-valued action effects`](planning.md#dumbomulti-valued-action-effects); for fluents that are just true or false see [`@dumbo/inertia`](planning.md#dumboinertia).

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps, consecutive integers starting from 0 |
| input (optional) | `init(Fluent,Value)` | the value of Fluent at time 0 |
| input (optional) | `assigned(Fluent,Value,T)` | Fluent takes Value at T |
| output | `value(Fluent,Value,T)` | the value of Fluent at T |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..3).
initially(robot,hall).
moved_to(robot,kitchen,2).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (assigned, moved_to), (value, at)).
__expect_model__(at(robot,hall,0), at(robot,hall,1), at(robot,kitchen,2), at(robot,kitchen,3)).
```

<details><summary>More cases</summary>

No initial value: none until assigned:

```prolog
step(0..2).
set_to(lamp,dim,1).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (assigned, set_to), (value, at)).
__expect_model__(at(lamp,dim,1), at(lamp,dim,2)).
```

An assignment at time 0 overrides the initial value:

```prolog
step(0..1).
initially(lamp,off).
set_to(lamp,dim,0).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (assigned, set_to), (value, at)).
__expect_model__(at(lamp,dim,0), at(lamp,dim,1)).
```

Fluents change independently:

```prolog
step(0..2).
initially(lamp,off).
initially(fan,low).
set_to(lamp,bright,1).
set_to(fan,high,2).
set_to(lamp,off,2).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (assigned, set_to), (value, at)).
__expect_model__(
            at(lamp,off,0), at(lamp,bright,1), at(lamp,off,2),
            at(fan,low,0), at(fan,low,1), at(fan,high,2)
        ).
```

Two values at once:

```prolog
step(0..1).
set_to(lamp,dim,1).
set_to(lamp,bright,1).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (assigned, set_to), (value, at)).
__expect__(unsat).
```

Two initial values:

```prolog
step(0..1).
initially(lamp,off).
initially(lamp,dim).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (assigned, set_to), (value, at)).
__expect__(unsat).
```

The same value assigned twice:

```prolog
step(0..1).
set_to(lamp,dim,1).
set_to(lamp,dim,1).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (assigned, set_to), (value, at)).
__expect_model__(at(lamp,dim,1)).
```

</details>

### `@dumbo/multi-valued action effects`

Effects of actions on multi-valued fluents: an action occurring at T (`occurs(Action,T)`) gives Fluent the Value in `sets(Action,Fluent,Value)` at T. They are given in `assigned/3`, ready for [`@dumbo/inertia of multi-valued fluents`](planning.md#dumboinertia-of-multi-valued-fluents), which makes actions giving different values to the same fluent at once unsatisfiable. For fluents that are just true or false see [`@dumbo/action effects`](planning.md#dumboaction-effects).

| | predicate | |
|---|---|---|
| input | `occurs(Action,T)` |  |
| input | `sets(Action,Fluent,Value)` |  |
| output | `assigned(Fluent,Value,T)` | Fluent takes Value at T |

Size: at least 4000 elements (the largest input tried).

```prolog
step(0..2).
initially(robot,hall).
moves(go_kitchen,robot,kitchen).
do(go_kitchen,2).
__apply_template__("@dumbo/multi-valued action effects", (occurs, do), (sets, moves)).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (value, at)).
__project__(at).
__expect_model__(at(robot,hall,0), at(robot,hall,1), at(robot,kitchen,2)).
```

<details><summary>More cases</summary>

An action with several effects:

```prolog
occurs(reset,1).
sets(reset,lamp,off).
sets(reset,fan,low).
__apply_template__("@dumbo/multi-valued action effects").
__expect_model__(assigned(lamp,off,1), assigned(fan,low,1)).
```

Conflicting actions at once:

```prolog
step(0..1).
do(dim,1).
do(brighten,1).
changes(dim,lamp,dim).
changes(brighten,lamp,bright).
__apply_template__("@dumbo/multi-valued action effects", (occurs, do), (sets, changes)).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (value, at)).
__expect__(unsat).
```

Guessed actions reach a goal value:

```prolog
step(0..2).
move(go_kitchen).
move(go_hall).
moves(go_kitchen,robot,kitchen).
moves(go_hall,robot,hall).
initially(robot,hall).
__apply_template__("@dumbo/one action per step", (time, step), (action, move), (occurs, do)).
__apply_template__("@dumbo/multi-valued action effects", (occurs, do), (sets, moves)).
__apply_template__("@dumbo/inertia of multi-valued fluents", (time, step), (init, initially), (value, at)).
:- not at(robot,kitchen,2).
__project__(do).
__expect_models__(2).
```

</details>

### `@dumbo/no repeated state`

Require the states at different time steps to differ: no two time steps of `time/1` have the same values of the fluents (`value(Fluent,Value,T)`). Use it to forbid loops in a plan (a shortest plan never repeats a state). `value/3` is the output of [`@dumbo/inertia of multi-valued fluents`](planning.md#dumboinertia-of-multi-valued-fluents); for fluents that are true or false give `value(F,true,T)` for each `holds(F,T)` (absent means false). Grounding grows with the square of the number of time steps.

| | predicate | |
|---|---|---|
| input | `time/1` | the time steps |
| input | `value(Fluent,Value,T)` | the value of Fluent at T |

Size: about 1000 elements; beyond that, solving is what takes too long.

```prolog
time(0..2).
{ at(ferry,B,T) : bank(B) } = 1 :- time(T).
bank(north;south).
value(F,V,T) :- at(F,V,T).
__apply_template__("@dumbo/no repeated state").
__expect__(unsat).
```

<details><summary>More cases</summary>

All states differ:

```prolog
time(0..2).
value(x,0,0).
value(x,1,1).
value(x,2,2).
value(y,0,0..2).
__apply_template__("@dumbo/no repeated state").
__expect__(sat).
```

A fluent missing at one step makes the states differ:

```prolog
time(0..1).
value(x,0,0).
value(x,0,1).
value(y,true,0).
__apply_template__("@dumbo/no repeated state").
__expect__(sat).
```

A state repeated after a different one:

```prolog
time(0..2).
value(x,0,0).
value(x,1,1).
value(x,0,2).
__apply_template__("@dumbo/no repeated state").
__expect__(unsat).
```

</details>

### `@dumbo/incremental inertia`

Frame axiom for incremental planning (clingo's incmode): `holds(Fluent,0)` for the fluents in `init/1`, and at each step t a fluent holds if it is initiated at t (`initiated(Fluent,t)`), or held at t-1 and is not terminated at t (`terminated(Fluent,t)`). Its rules go to the parts `base` and `step(t)`; see [`@dumbo/inertia`](planning.md#dumboinertia) for a fixed horizon. Tests of incremental programs stop at the first horizon with an answer set (see `__expect_horizon__`).

| | predicate | |
|---|---|---|
| input (optional) | `init/1` | fluents true at time 0 |
| input | `initiated(Fluent,T)` | Fluent becomes true at T |
| input (optional) | `terminated(Fluent,T)` | Fluent becomes false at T |
| output | `holds(Fluent,T)` | Fluent is true at T |

```prolog
initially(dry).
__apply_template__("@dumbo/incremental inertia", (init, initially), (initiated, switched_on), (terminated, switched_off), (holds, state)).
#program step(t).
switched_on(wet,t) :- t = 2.
switched_off(dry,t) :- t = 2.
#program check(t).
#external query(t). [false]
:- query(t), not state(wet,t).
__project__(state).
__expect_horizon__(2).
__expect_model__(state(dry,0), state(dry,1), state(wet,2)).
```

<details><summary>More cases</summary>

Initiated and terminated at the same step:

```prolog
initially(pump).
__apply_template__("@dumbo/incremental inertia", (init, initially), (initiated, on), (terminated, off), (holds, running)).
#program step(t).
on(pump,t) :- t = 1.
off(pump,t) :- t = 1.
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__project__(running).
__expect_horizon__(1).
__expect_model__(running(pump,0), running(pump,1)).
```

</details>

### `@dumbo/incremental one action per step`

Guess exactly one action (`occurs(Action,t)`) among `action/1` at each step t of incremental planning (clingo's incmode). Its rule goes to the part `step(t)`; see [`@dumbo/one action per step`](planning.md#dumboone-action-per-step) for a fixed horizon.

| | predicate | |
|---|---|---|
| input | `action/1` | the actions |
| output | `occurs(Action,T)` |  |

```prolog
move(left).
move(right).
__apply_template__("@dumbo/incremental one action per step", (action, move), (occurs, do)).
#program check(t).
#external query(t). [false]
:- query(t), t < 2.
__expect_horizon__(2).
__expect_models__(4).
```

<details><summary>More cases</summary>

No action, no step:

```prolog
__apply_template__("@dumbo/incremental one action per step", (action, move), (occurs, do)).
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__max_steps__(3).
__expect__(unsat).
```

</details>

### `@dumbo/incremental action effects`

Effects of actions at each step t of incremental planning (clingo's incmode): an action occurring at t (`occurs(Action,t)`) makes the fluents in `adds(Action,Fluent)` true and those in `deletes(Action,Fluent)` false at t, given in `initiated/2` and `terminated/2`, ready for [`@dumbo/incremental inertia`](planning.md#dumboincremental-inertia). A fluent both added and deleted at t is added. Its rules go to the part `step(t)`; see [`@dumbo/action effects`](planning.md#dumboaction-effects) for a fixed horizon.

| | predicate | |
|---|---|---|
| input | `occurs(Action,T)` |  |
| input | `adds(Action,Fluent)` |  |
| input (optional) | `deletes(Action,Fluent)` |  |
| output | `initiated(Fluent,T)` | Fluent becomes true at T |
| output | `terminated(Fluent,T)` | Fluent becomes false at T |

```prolog
switches_on(spray,wet).
switches_off(spray,dry).
__apply_template__("@dumbo/incremental action effects", (occurs, do), (adds, switches_on), (deletes, switches_off)).
#program step(t).
do(spray,t) :- t = 1.
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__project__(initiated, terminated).
__expect_model__(initiated(wet,1), terminated(dry,1)).
```

<details><summary>More cases</summary>

Added wins:

```prolog
adds(a,f).
deletes(a,f).
__apply_template__("@dumbo/incremental action effects").
#program step(t).
occurs(a,t).
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__project__(initiated, terminated).
__expect_model__(initiated(f,1)).
```

</details>

### `@dumbo/incremental action preconditions`

Require at each step t of incremental planning (clingo's incmode) that an action occurring at t (`occurs(Action,t)`) has all its preconditions (`precondition(Action,Fluent)`) true at t-1 (`holds(Fluent,t-1)`). Its rule goes to the part `step(t)`; see [`@dumbo/action preconditions`](planning.md#dumboaction-preconditions) for a fixed horizon.

| | predicate | |
|---|---|---|
| input | `occurs(Action,T)` |  |
| input | `precondition(Action,Fluent)` |  |
| input | `holds(Fluent,T)` |  |

```prolog
requires(open,unlocked).
true_at(unlocked,0).
__apply_template__("@dumbo/incremental action preconditions", (occurs, do), (precondition, requires), (holds, true_at)).
#program step(t).
do(open,t) :- t = 1.
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__expect_horizon__(1).
```

<details><summary>More cases</summary>

A precondition that does not hold:

```prolog
requires(open,unlocked).
__apply_template__("@dumbo/incremental action preconditions", (occurs, do), (precondition, requires), (holds, true_at)).
#program step(t).
do(open,t).
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__max_steps__(3).
__expect__(unsat).
```

</details>

### `@dumbo/incremental goal`

Require every fluent in `goal/1` to hold (`holds(Fluent,t)`) at the horizon t of incremental planning (clingo's incmode), the step where the external `query(t)` is true. Its rules go to the part `check(t)`, with `#external query(t).`; `query/1` is set by the solver and cannot be renamed. See [`@dumbo/goal at horizon`](planning.md#dumbogoal-at-horizon) for a fixed horizon. The first horizon with an answer set is the shortest plan.

| | predicate | |
|---|---|---|
| input | `goal/1` | the fluents to achieve |
| input | `holds(Fluent,T)` |  |

```prolog
wanted(gate_open).
__apply_template__("@dumbo/incremental goal", (goal, wanted), (holds, true_at)).
#program step(t).
true_at(gate_open,t) :- t >= 2.
__expect_horizon__(2).
```

<details><summary>More cases</summary>

A goal never reached:

```prolog
wanted(gate_open).
__apply_template__("@dumbo/incremental goal", (goal, wanted), (holds, true_at)).
__max_steps__(5).
__expect__(unsat).
```

</details>

### `@dumbo/incremental STRIPS state transition`

Compute the fluents that hold at each step t of incremental planning (clingo's incmode), `holds(Fluent,t)`, from the initial fluents (`init/1`) and the actions that occur (`occurs(Action,t)`), with STRIPS effects (`adds/2`, `deletes/2`) and inertia; an action needs its preconditions (`precondition/2`) at the step before it. An add wins over a delete. It combines [`@dumbo/incremental action effects`](planning.md#dumboincremental-action-effects), [`@dumbo/incremental inertia`](planning.md#dumboincremental-inertia) and [`@dumbo/incremental action preconditions`](planning.md#dumboincremental-action-preconditions); see [`@dumbo/STRIPS state transition`](planning.md#dumbostrips-state-transition) for a fixed horizon.

| | predicate | |
|---|---|---|
| input (optional) | `init/1` | fluents true at time 0 |
| input | `occurs(Action,T)` |  |
| input (optional) | `precondition(Action,Fluent)` |  |
| input | `adds(Action,Fluent)` |  |
| input (optional) | `deletes(Action,Fluent)` |  |
| output | `holds(Fluent,T)` |  |

```prolog
start(p).
pre(a,p).
add(a,q).
del(a,p).
__apply_template__("@dumbo/incremental STRIPS state transition", (init, start), (occurs, does), (precondition, pre), (adds, add), (deletes, del), (holds, true_at)).
#program step(t).
does(a,t) :- t = 1.
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__project__(true_at).
__expect_model__(true_at(p,0), true_at(q,1)).
```

<details><summary>More cases</summary>

A precondition that does not hold:

```prolog
add(a,q).
pre(a,p).
__apply_template__("@dumbo/incremental STRIPS state transition", (init, start), (occurs, does), (precondition, pre), (adds, add), (deletes, del), (holds, true_at)).
#program step(t).
does(a,t).
#program check(t).
#external query(t). [false]
:- query(t), t < 1.
__max_steps__(3).
__expect__(unsat).
```

</details>

### `@dumbo/incremental STRIPS planning`

Find a shortest plan by incremental solving (clingo's incmode): one action of `action/1` per step (`occurs(Action,T)`), STRIPS preconditions and effects from the initial fluents in `init/1`, and every fluent of `goal/1` true at the horizon; the fluents at each step are in `holds/2`. It combines [`@dumbo/incremental one action per step`](planning.md#dumboincremental-one-action-per-step), [`@dumbo/incremental STRIPS state transition`](planning.md#dumboincremental-strips-state-transition) and [`@dumbo/incremental goal`](planning.md#dumboincremental-goal). The first horizon with an answer set is the length of the shortest plans.

| | predicate | |
|---|---|---|
| input | `action/1` | the actions |
| input (optional) | `init/1` | fluents true at time 0 |
| input (optional) | `precondition(Action,Fluent)` |  |
| input | `adds(Action,Fluent)` |  |
| input (optional) | `deletes(Action,Fluent)` |  |
| input | `goal/1` | the fluents to achieve |
| output | `occurs(Action,T)` | the plan |
| output | `holds(Fluent,T)` |  |

```prolog
block(a).
block(b).
on_table(a).
on_table(b).
move(stack_a_on_b).
move(stack_b_on_a).
needs(stack_a_on_b,on_table(a)).
needs(stack_b_on_a,on_table(b)).
makes(stack_a_on_b,on(a,b)).
makes(stack_b_on_a,on(b,a)).
breaks(stack_a_on_b,on_table(a)).
breaks(stack_b_on_a,on_table(b)).
start(on_table(a)).
start(on_table(b)).
wanted(on(a,b)).
__apply_template__("@dumbo/incremental STRIPS planning", (action, move), (init, start), (precondition, needs), (adds, makes), (deletes, breaks), (goal, wanted), (occurs, do), (holds, state)).
__project__(do).
__expect_horizon__(1).
__expect_model__(do(stack_a_on_b,1)).
```

<details><summary>More cases</summary>

Two steps:

```prolog
action(a).
action(b).
precondition(b,p).
adds(a,p).
adds(b,q).
goal(q).
__apply_template__("@dumbo/incremental STRIPS planning").
__project__(occurs).
__expect_horizon__(2).
__expect_model__(occurs(a,1), occurs(b,2)).
```

No plan:

```prolog
action(a).
adds(a,p).
goal(q).
__apply_template__("@dumbo/incremental STRIPS planning").
__max_steps__(4).
__expect__(unsat).
```

</details>
