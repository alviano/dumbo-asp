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
