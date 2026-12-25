# A delivery route

*Templates: [`traveling salesperson`](../reference/optimization.md#dumbotraveling-salesperson),
[`path positions`](../reference/graphs.md#dumbopath-positions). Program: [delivery-route.asp](delivery-route.asp).*

Every morning a van leaves the bakery, brings bread to five shops, and comes back. The roads and their length are known.
All can be driven both ways, except one. The school wants its bread by the second stop. Which round is the shortest?

## The steps

| the text | the step | with |
|---|---|---|
| roads go both ways, except one | the drives from a stop to another | rules |
| leaves the bakery, visits all the shops, comes back; the shortest | a cycle through all the nodes, of least cost | `traveling salesperson` |
| by the second stop | number the stops along the round | `path positions` |
| | forbid the late ones | a constraint |

## The input

```prolog
bakery(oven).
shop(harbour). shop(market). shop(school). shop(station). shop(museum).
road(oven,harbour,4). road(oven,market,3). road(oven,station,6). road(harbour,market,2). road(harbour,school,5).
road(market,school,4). road(market,museum,7). road(school,station,3). road(school,museum,2). road(station,museum,4).
one_way(museum,oven,3).
by_stop(school,2).          % the school wants its bread by the second stop
```

## Step 1: from roads to links

The template has a *directed* graph: `link(From,To,Cost)` can be driven only from `From` to `To`. A road given once must
become two links. Forgetting this is the most common mistake with graphs: the program still runs, but has fewer rounds,
or none.

```prolog
stop(X) :- bakery(X).
stop(X) :- shop(X).
drive(X,Y,Km) :- road(X,Y,Km).
drive(Y,X,Km) :- road(X,Y,Km).
drive(X,Y,Km) :- one_way(X,Y,Km).
```

## Step 2: the round

```prolog
__apply_template__("@dumbo/traveling salesperson", (node, stop), (link, drive), (cycle, next)).
```

`next(X,Y)` says that the van drives from X to Y. The template takes care of the hard part, that the drives form *one*
round and not several separate ones, and it minimizes the length. If any round is fine, use
[`hamiltonian cycle`](../reference/graphs.md#dumbohamiltonian-cycle), which has no costs and takes much larger graphs.

## Step 3: the position of each stop

A cycle has no first stop. `path positions` starts counting where you say:

```prolog
__apply_template__("@dumbo/path positions", (path, next), (start, bakery), (position, position)).
```

## Step 4: the early shops

The bakery has position 1, so the N-th stop of the van has position N+1.

```prolog
:- by_stop(X,N), position(X,P), P > N+1.
```

This is one short rule about this problem only: no template is needed.

## Run it

```
$ dumbo-asp expand delivery-route.asp | clingo -
next(oven,station) next(harbour,oven) next(market,harbour) next(school,museum) next(station,school) next(museum,market)
Optimization: 24
OPTIMUM FOUND
```

Follow `next` from the oven: station, school, museum, market, harbour, and back, 24 km. The atoms are printed in no
particular order; add `#show position/2.` to read the route more easily. Without the request of the school, the shortest
round is 20 km.

`dumbo-asp expand` also starts the program with a comment that suggests options of clingo for this template. With more
stops they make a difference.

## Test it

```prolog
__test__("a shop without roads").
    shop(island).
    __expect__(unsat).
__end_test__.
```

The test adds a shop that cannot be reached. A program that quietly skips it would fail.

## Variations

- **Pass through a stop more than once.** On a sparse map, the shortest trip may cross the same place twice, and a round
  that visits every node *once* may not exist. Then link the stops by the length of the shortest way between them: apply
  [`weighted shortest distance`](../reference/graphs.md#dumboweighted-shortest-distance) for a single start, or compute
  the distances before calling clingo.
- **The van does not come back.** See [`hamiltonian path`](../reference/graphs.md#dumbohamiltonian-path).
- **From one place to another, not through all.** See
  [`guess path between two nodes`](../reference/graphs.md#dumboguess-path-between-two-nodes).

## The whole program

<!-- program: delivery-route.asp -->
```prolog
% The morning round of a bakery van. Run: dumbo-asp expand delivery-route.asp | clingo -

% the input
bakery(oven).
shop(harbour). shop(market). shop(school). shop(station). shop(museum).
road(oven,harbour,4). road(oven,market,3). road(oven,station,6). road(harbour,market,2). road(harbour,school,5).
road(market,school,4). road(market,museum,7). road(school,station,3). road(school,museum,2). road(station,museum,4).
one_way(museum,oven,3).
by_stop(school,2).          % the school wants its bread by the second stop

% step 1: the stops, and the drives between them: a road goes both ways, unless it is one-way
stop(X) :- bakery(X).
stop(X) :- shop(X).
drive(X,Y,Km) :- road(X,Y,Km).
drive(Y,X,Km) :- road(X,Y,Km).
drive(X,Y,Km) :- one_way(X,Y,Km).

% step 2: the shortest round that visits every stop once and comes back
__apply_template__("@dumbo/traveling salesperson", (node, stop), (link, drive), (cycle, next)).

% step 3: number the stops, from the bakery (position 1)
__apply_template__("@dumbo/path positions", (path, next), (start, bakery), (position, position)).

% step 4: some shops are served early
:- by_stop(X,N), position(X,P), P > N+1.

#show next/2.

__test__("the shortest round with the school early").
    __expect_cost__(24).
    __expect_true__(position(school,3)).
__end_test__.

__test__("a one-way road is not driven backwards").
    __expect_false__(next(oven,museum)).
__end_test__.

__test__("a shop without roads").
    shop(island).
    __expect__(unsat).
__end_test__.
```
