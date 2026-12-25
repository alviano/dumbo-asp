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
