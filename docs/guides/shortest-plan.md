# A shortest plan

*Templates: [`incremental STRIPS planning`](../reference/planning.md#dumboincremental-strips-planning); then
[`actions without gaps`](../reference/planning.md#dumboactions-without-gaps),
[`STRIPS state transition`](../reference/planning.md#dumbostrips-state-transition),
[`goal at horizon`](../reference/planning.md#dumbogoal-at-horizon),
[`minimize selected`](../reference/optimization.md#dumbominimize-selected). Programs:
[shortest-plan.asp](shortest-plan.asp) and [cheapest-plan.asp](cheapest-plan.asp).*

A map and a portrait must be hung in a gallery. They are in a locked store, together with the ladder needed to hang them.
One person does the job and carries one thing at a time. At the end the store must be locked again. What is the shortest
list of actions?

## The steps

| the text | the step | with |
|---|---|---|
| in a locked store; hung, locked again | what is true at the start, and at the end | facts |
| the ladder needed, one thing at a time | what each action needs and changes | facts |
| the shortest list of actions | find a plan | `incremental STRIPS planning` |

Most of the work is in the second step: describe the actions well, and the template does the rest.

## Step 1: the start and the goal

A *fluent* is something that can become true or false, as `store_open` or `holding(map)`. List only the fluents that are
true at the start: the others are false.

```prolog
picture(map). picture(portrait).
thing(ladder).
thing(X) :- picture(X).
```

```prolog
start(store_locked). start(hands_free).
wanted(hung(P)) :- picture(P).
wanted(store_locked).
```

## Step 2: the actions

An action has three lists of fluents: those it needs, those it makes true, and those it makes false. "One thing at a
time" is a fluent too: `hands_free`, which `fetch` needs and takes away.

```prolog
act(fetch(X)) :- thing(X).
needs(fetch(X),in_store(X)) :- thing(X).
needs(fetch(X),(store_open;hands_free)) :- thing(X).
makes(fetch(X),holding(X)) :- thing(X).
undoes(fetch(X),(in_store(X);hands_free)) :- thing(X).
```

`(a;b)` is a pool: one fact for `a` and one for `b`. Check that everything an action makes false is listed. If `fetch` did
not take away `in_store(X)`, the same picture could be fetched twice, and nothing would look wrong in a short plan.

`unlock`, `lock`, `place(ladder)` and `hang(P)` are written in the same way: see [the program](#the-whole-program).

## Step 3: the plan

```prolog
__apply_template__("@dumbo/incremental STRIPS planning",
    (action, act), (init, start), (precondition, needs), (adds, makes), (deletes, undoes), (goal, wanted),
    (occurs, do), (holds, state)).
```

The program is *incremental*: clingo looks for a plan of 0 actions, then 1, then 2, and stops at the first that exists. So
the plan is the shortest, and there is no maximum length to guess. clingo needs one more line to do this:

```
$ dumbo-asp expand shortest-plan.asp > plan.lp
$ echo '#include <incmode>.' | clingo plan.lp -
do(unlock,1) do(fetch(ladder),2) do(place(ladder),3) do(fetch(portrait),4) do(hang(portrait),5) do(fetch(map),6) do(hang(map),7) do(lock,8)
SATISFIABLE
```

If there is no plan at all, clingo never stops: run it with a limit, as `-c imax=30`.

## Constraints on the plan

Suppose that the ladder cannot be used. In an incremental program, this constraint **does nothing**, and there is no
error:

```
:- do(fetch(ladder),_).
```

It is read once, before the first step exists. A constraint on the actions goes in the part that is read at each step:

```prolog
#program step(t).
:- do(fetch(ladder),t).
```

A constraint on the state at every step, including the start, goes in `#program check(t).`. Rules that follow it stay in
that part until `#program base.`, so put these parts at the end of the program.

## A plan of least effort

The shortest plan is not always the cheapest. To minimize a cost, fix a largest number of actions and use the templates for
a fixed horizon. The first two steps are the same; the third becomes:

<!-- from: cheapest-plan.asp -->
```prolog
step(0..10).
__apply_template__("@dumbo/actions without gaps", (time, step), (action, act), (occurs, do)).
__apply_template__("@dumbo/STRIPS state transition",
    (time, step), (init, start), (precondition, needs), (adds, makes), (deletes, undoes),
    (occurs, do), (holds, state)).
__apply_template__("@dumbo/goal at horizon", (time, step), (goal, wanted), (holds, state)).
```

Time 0 is the start, and the first action is at time 1. `actions without gaps` allows plans shorter than 10 and keeps the
idle steps at the end: otherwise the same plan would be found many times, with pauses in different places.

The cost is paid for each action done, so what is selected is the pair of the action and its time. Selecting the action
alone would make a repeated action cost once.

<!-- from: cheapest-plan.asp -->
```prolog
done((A,T)) :- do(A,T).
cost((A,T),E) :- do(A,T), effort(A,E).
__apply_template__("@dumbo/minimize selected", (selected, done), (weight, cost)).
```

Here constraints such as `:- do(fetch(ladder),_).` work as usual.

| | incremental | fixed horizon |
|---|---|---|
| finds | a shortest plan | a cheapest plan, up to a length |
| you give | nothing | the largest number of steps |
| constraints on steps | in `step(t)` or `check(t)` | as usual |
| run with | `#include <incmode>.` | clingo alone |

## Test it

```prolog
__test__("no plan without the ladder").
    __max_steps__(12).
    __expect__(unsat).
    #program step(t).
    :- do(fetch(ladder),t).
__end_test__.
```

`__expect_horizon__(8)` in the other test states the length of the shortest plans.

## The whole program

<!-- program: shortest-plan.asp -->
```prolog
% Hanging the pictures of an exhibition in as few actions as possible.
% Run: dumbo-asp expand shortest-plan.asp > plan.lp && echo '#include <incmode>.' | clingo plan.lp -

% the input
picture(map). picture(portrait).
thing(ladder).
thing(X) :- picture(X).

% step 1: what is true at the start, and what must be true at the end
start(store_locked). start(hands_free).
wanted(hung(P)) :- picture(P).
wanted(store_locked).

% step 2: the actions, each with what it needs, what it makes true and what it makes false
act(unlock).
needs(unlock,store_locked).       makes(unlock,store_open).        undoes(unlock,store_locked).
needs(unlock,hands_free).

act(lock).
needs(lock,store_open).           makes(lock,store_locked).        undoes(lock,store_open).
needs(lock,hands_free).

act(fetch(X)) :- thing(X).
needs(fetch(X),in_store(X)) :- thing(X).
needs(fetch(X),(store_open;hands_free)) :- thing(X).
makes(fetch(X),holding(X)) :- thing(X).
undoes(fetch(X),(in_store(X);hands_free)) :- thing(X).
start(in_store(X)) :- thing(X).

act(place(ladder)).
needs(place(ladder),holding(ladder)).
makes(place(ladder),(ladder_ready;hands_free)).
undoes(place(ladder),holding(ladder)).

act(hang(P)) :- picture(P).
needs(hang(P),(holding(P);ladder_ready)) :- picture(P).
makes(hang(P),(hung(P);hands_free)) :- picture(P).
undoes(hang(P),holding(P)) :- picture(P).

% step 3: the shortest plan
__apply_template__("@dumbo/incremental STRIPS planning",
    (action, act), (init, start), (precondition, needs), (adds, makes), (deletes, undoes), (goal, wanted),
    (occurs, do), (holds, state)).

#show do/2.

__test__("eight actions, the pictures in either order").
    __project__(do).
    __expect_horizon__(8).
    __expect_models__(2).
    __expect_true__(do(unlock,1), do(fetch(ladder),2), do(place(ladder),3), do(lock,8)).
__end_test__.

__test__("no plan without the ladder").
    __max_steps__(12).
    __expect__(unsat).
    #program step(t).
    :- do(fetch(ladder),t).
__end_test__.
```
