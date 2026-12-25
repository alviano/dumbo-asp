% Hanging the pictures of an exhibition with the least effort. Run: dumbo-asp expand cheapest-plan.asp | clingo -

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

% step 3: a plan of at most 10 actions, without idle steps before its last action
step(0..10).
__apply_template__("@dumbo/actions without gaps", (time, step), (action, act), (occurs, do)).
__apply_template__("@dumbo/STRIPS state transition",
    (time, step), (init, start), (precondition, needs), (adds, makes), (deletes, undoes),
    (occurs, do), (holds, state)).
__apply_template__("@dumbo/goal at horizon", (time, step), (goal, wanted), (holds, state)).

% step 4: the least effort
effort(fetch(ladder),5). effort(place(ladder),3).
effort(fetch(P),2) :- picture(P).
effort(hang(P),1) :- picture(P).
effort(unlock,1). effort(lock,1).
done((A,T)) :- do(A,T).
cost((A,T),E) :- do(A,T), effort(A,E).
__apply_template__("@dumbo/minimize selected", (selected, done), (weight, cost)).

#show do/2.

__test__("the effort of the eight actions").
    __expect_cost__(16).
__end_test__.

__test__("the same two plans").
    __project__(do).
    __expect_models__(2).
__end_test__.
