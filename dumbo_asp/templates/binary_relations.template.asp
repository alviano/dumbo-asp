__template__("@dumbo/reflexive closure").
    __doc__("Compute the reflexive closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.").
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "relation plus X-X for every element X").
    __example__("__apply_template__(\"@dumbo/reflexive closure\", (element, city), (relation, road), (closure, road_or_stay)).").
    __test__("city(a). city(b). road(a,b).", "road_or_stay(a,a). road_or_stay(b,b). road_or_stay(a,b).").

    closure(X,X) :- element(X).
    closure(X,Y) :- relation(X,Y).
__end__.

__template__("@dumbo/reflexive closure guaranteed").
    __doc__(
        "Compute the reflexive closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a __debug__ atom is produced."
    ).
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "relation plus X-X for every element X").
    __example__("__apply_template__(\"@dumbo/reflexive closure guaranteed\", (element, city), (relation, road), (closure, road_or_stay)).").
    __test__("city(a). city(b). road(a,b).", "road_or_stay(a,a). road_or_stay(b,b). road_or_stay(a,b).").

    __apply_template__("@dumbo/reflexive closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/symmetric closure").
    __doc__("Compute the symmetric closure (in `closure/2`) of the relation encoded by predicates `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation, e.g. undirected edges given in one direction").
    __output__("closure", 2, "relation in both directions").
    __example__("__apply_template__(\"@dumbo/symmetric closure\", (relation, bridge), (closure, adjacent)).").
    __test__("bridge(a,b).", "adjacent(a,b). adjacent(b,a).").

    closure(X,Y) :- relation(X,Y).
    closure(X,Y) :- relation(Y,X).
__end__.

__template__("@dumbo/symmetric closure guaranteed").
    __doc__(
        "Compute the symmetric closure (in `closure/2`) of the relation encoded by predicates `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a __debug__ atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation, e.g. undirected edges given in one direction").
    __output__("closure", 2, "relation in both directions").
    __example__("__apply_template__(\"@dumbo/symmetric closure guaranteed\", (relation, bridge), (closure, adjacent)).").
    __test__("bridge(a,b).", "adjacent(a,b). adjacent(b,a).").

    __apply_template__("@dumbo/symmetric closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/transitive closure").
    __doc__("Compute the transitive closure (in `closure/2`) of the relation encoded by predicates `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Z if Z is reachable from X in one or more steps").
    __example__("__apply_template__(\"@dumbo/transitive closure\", (relation, parent), (closure, ancestor)).").
    __test__("parent(a,b). parent(b,c).", "ancestor(a,b). ancestor(b,c). ancestor(a,c).").

    closure(X,Y) :- relation(X,Y).
    closure(X,Z) :- closure(X,Y), relation(Y,Z).
__end__.

__template__("@dumbo/transitive closure guaranteed").
    __doc__(
        "Compute the transitive closure (in `closure/2`) of the relation encoded by predicates `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a __debug__ atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Z if Z is reachable from X in one or more steps").
    __example__("__apply_template__(\"@dumbo/transitive closure guaranteed\", (relation, parent), (closure, ancestor)).").
    __test__("parent(a,b). parent(b,c).", "ancestor(a,b). ancestor(b,c). ancestor(a,c).").

    __apply_template__("@dumbo/transitive closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/antisymmetric closure").
    __doc__(
        "Remove XY if YX is also in the relation encoded by predicate `relation/2`.",
        "The new relation is stored in predicate `closure/2`."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Y of relation such that Y-X is not in relation (loops X-X are kept)").
    __example__("__apply_template__(\"@dumbo/antisymmetric closure\", (relation, likes), (closure, likes_one_way)).").
    __test__("likes(a,b). likes(b,a). likes(a,c). likes(c,c).", "likes_one_way(a,c). likes_one_way(c,c).").

    closure(X,Y) :- relation(X,Y), not relation(Y,X).
    closure(X,X) :- relation(X,X).
__end__.

__template__("@dumbo/equivalence closure").
    __doc__("Compute the equivalence closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.").
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "smallest equivalence relation containing relation").
    __example__("__apply_template__(\"@dumbo/equivalence closure\", (element, item), (relation, same), (closure, equivalent)).").
    __test__("item(a). item(b). item(c). same(a,b).",
             "equivalent(a,a). equivalent(b,b). equivalent(c,c). equivalent(a,b). equivalent(b,a).").

    __apply_template__("@dumbo/reflexive closure").
    __apply_template__("@dumbo/symmetric closure").
    __apply_template__("@dumbo/transitive closure").
__end__.

__template__("@dumbo/equivalence closure guaranteed").
    __doc__(
        "Compute the equivalence closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a __debug__ atom is produced."
    ).
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "smallest equivalence relation containing relation").
    __example__("__apply_template__(\"@dumbo/equivalence closure guaranteed\", (element, item), (relation, same), (closure, equivalent)).").
    __test__("item(a). item(b). item(c). same(a,b).",
             "equivalent(a,a). equivalent(b,b). equivalent(c,c). equivalent(a,b). equivalent(b,a).").

    __apply_template__("@dumbo/equivalence closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/inverse relation").
    __doc__("Compute the inverse relation (in `inverse/2`) of the relation encoded by predicate `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("inverse", 2, "Y-X for every X-Y in relation (also: transpose of cell(R,C))").
    __example__("__apply_template__(\"@dumbo/inverse relation\", (relation, parent), (inverse, child)).").
    __test__("parent(a,b).", "child(b,a).").

    inverse(Y,X) :- relation(X,Y).
__end__.

__template__("@dumbo/inverse relation guaranteed").
    __doc__(
        "Compute the inverse relation (in `inverse/2`) of the relation encoded by predicate `relation/2`.",
        "If the `inverse/2` predicate is altered by other rules in the program, a __debug__ atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("inverse", 2, "Y-X for every X-Y in relation").
    __example__("__apply_template__(\"@dumbo/inverse relation guaranteed\", (relation, parent), (inverse, child)).").
    __test__("parent(a,b).", "child(b,a).").

    __apply_template__("@dumbo/inverse relation", (inverse, __inverse)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __inverse), (output, inverse)).
__end__.

__template__("@dumbo/relation composition").
    __doc__("Compute the relation composition (in `composed/2`) of the relation encoded by predicate `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("composed", 2, "X-Z if X-Y and Y-Z are in relation (two steps)").
    __example__("__apply_template__(\"@dumbo/relation composition\", (relation, parent), (composed, grandparent)).").
    __test__("parent(a,b). parent(b,c).", "grandparent(a,c).").

    composed(X,Z) :- relation(X,Y), relation(Y,Z).
__end__.

__template__("@dumbo/relation composition guaranteed").
    __doc__(
        "Compute the relation composition (in `composed/2`) of the relation encoded by predicate `relation/2`.",
        "If the `composed/2` predicate is altered by other rules in the program, a __debug__ atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("composed", 2, "X-Z if X-Y and Y-Z are in relation (two steps)").
    __example__("__apply_template__(\"@dumbo/relation composition guaranteed\", (relation, parent), (composed, grandparent)).").
    __test__("parent(a,b). parent(b,c).", "grandparent(a,c).").

    __apply_template__("@dumbo/relation composition", (composed, __composed)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __composed), (output, composed)).
__end__.

__template__("@dumbo/relation is a function").
    __doc__(
        "Require `relation/2` to be a total function from `domain/1`: every element of the domain is mapped to exactly one value."
    ).
    __topic__("closures").
    __input__("domain", 1, "the domain").
    __input__("relation", 2, "(Element,Value)").
    __example__("__apply_template__(\"@dumbo/relation is a function\", (domain, person), (relation, born_in)).").
    __test__("person(a). person(b). born_in(a,rome). born_in(b,rome).", "SAT").
    __test__("person(a). person(b). born_in(a,rome).", "UNSAT").
    __test__("person(a). born_in(a,rome). born_in(a,paris).", "UNSAT").

    :- domain(X), #count{Y : relation(X,Y)} != 1.
__end__.

__template__("@dumbo/relation is injective").
    __doc__("Require `relation/2` to be injective: no two different elements are related to the same value.").
    __topic__("closures").
    __input__("relation", 2, "(Element,Value)").
    __example__("__apply_template__(\"@dumbo/relation is injective\", (relation, assigned_desk)).").
    __test__("assigned_desk(ann,1). assigned_desk(bob,2).", "SAT").
    __test__("assigned_desk(ann,1). assigned_desk(bob,1).", "UNSAT").

    :- relation(X1,Y), relation(X2,Y), X1 != X2.
__end__.

__template__("@dumbo/relation is surjective").
    __doc__("Require `relation/2` to be surjective onto `codomain/1`: every element of the codomain is the value of some element.").
    __topic__("closures").
    __input__("relation", 2, "(Element,Value)").
    __input__("codomain", 1, "the values that must be covered").
    __example__("__apply_template__(\"@dumbo/relation is surjective\", (relation, assigned_shift), (codomain, shift)).").
    __test__("shift(day). shift(night). assigned_shift(ann,day). assigned_shift(bob,night).", "SAT").
    __test__("shift(day). shift(night). assigned_shift(ann,day). assigned_shift(bob,day).", "UNSAT").

    __image(Y) :- relation(_,Y).
    :- codomain(Y), not __image(Y).
__end__.

__template__("@dumbo/relation is a partial order").
    __doc__(
        "Require `relation/2` to be a partial order on `element/1`: reflexive, antisymmetric and transitive.",
        "For a strict order, check the reflexive closure."
    ).
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __example__("__apply_template__(\"@dumbo/relation is a partial order\", (element, task), (relation, not_after)).").
    __test__("task(a). task(b). task(c). not_after(a,a). not_after(b,b). not_after(c,c). not_after(a,b). not_after(a,c).", "SAT").
    __test__("task(a). task(b). not_after(a,a). not_after(b,b). not_after(a,b). not_after(b,a).", "UNSAT").
    __test__("task(a). task(b). task(c). not_after(a,a). not_after(b,b). not_after(c,c). not_after(a,b). not_after(b,c).", "UNSAT").
    __test__("task(a). task(b). not_after(a,a). not_after(a,b).", "UNSAT").

    :- element(X), not relation(X,X).
    :- relation(X,Y), relation(Y,X), X != Y.
    :- relation(X,Y), relation(Y,Z), not relation(X,Z).
__end__.

__template__("@dumbo/relation is a total order").
    __doc__(
        "Require `relation/2` to be a total order on `element/1`: a partial order in which every two elements are comparable.",
        "For a strict order, check the reflexive closure."
    ).
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __example__("__apply_template__(\"@dumbo/relation is a total order\", (element, runner), (relation, not_behind)).").
    __test__("runner(a). runner(b). not_behind(a,a). not_behind(b,b). not_behind(a,b).", "SAT").
    __test__("runner(a). runner(b). not_behind(a,a). not_behind(b,b).", "UNSAT").

    __apply_template__("@dumbo/relation is a partial order").
    :- element(X), element(Y), X < Y, not relation(X,Y), not relation(Y,X).
__end__.

__template__("@dumbo/transitive reduction").
    __doc__(
        "Compute the transitive reduction (in `reduction/2`) of the acyclic relation `relation/2`: the links X-Y not implied by longer chains (the Hasse diagram of an order).",
        "Self-loops are dropped; the result is not meaningful for relations with cycles."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation, without cycles (self-loops are allowed)").
    __output__("reduction", 2, "links of relation/2 not implied by transitivity").
    __example__("__apply_template__(\"@dumbo/transitive reduction\", (relation, precedes), (reduction, immediately_precedes)).").
    __test__("precedes(a,b). precedes(b,c). precedes(a,c). precedes(a,a).", "immediately_precedes(a,b). immediately_precedes(b,c).").

    __link(X,Y) :- relation(X,Y), X != Y.
    __apply_template__("@dumbo/transitive closure", (relation, __link), (closure, __closure)).
    __indirect(X,Z) :- __link(X,Y), __closure(Y,Z).
    reduction(X,Y) :- __link(X,Y), not __indirect(X,Y).
__end__.

__template__("@dumbo/guess total function").
    __doc__(
        "Guess a total function (`function/2`) from `domain/1` to `codomain/1`: every element of the domain is mapped to exactly one value.",
        "See `@dumbo/relation is injective` and `@dumbo/relation is surjective` to restrict it further."
    ).
    __topic__("closures").
    __input__("domain", 1, "the domain").
    __input__("codomain", 1, "the possible values").
    __output__("function", 2, "(Element,Value)").
    __example__("__apply_template__(\"@dumbo/guess total function\", (domain, exam), (codomain, room), (function, held_in)).").
    __test__("exam(math). room(r1). room(r2). held_in(math,r2).", "held_in(math,r2).").
    __test__("exam(math). exam(art). room(r1).", "held_in(math,r1). held_in(art,r1).").

    {function(X,Y) : codomain(Y)} = 1 :- domain(X).
__end__.

__template__("@dumbo/guess one-to-one assignment").
    __doc__(
        "Guess an assignment (`assign(Left,Right)`) of every element of `left/1` to a distinct element of `right/1`, using only the pairs in `allowed/2`.",
        "Every left element gets exactly one right element and every right element is used at most once; if the two sets have the same size, the assignment is a bijection.",
        "Typical uses: workers to jobs, students to projects, stable-marriage style problems."
    ).
    __topic__("closures").
    __input__("left", 1, "the elements to assign").
    __input__("right", 1, "the elements to assign to").
    __input__("allowed", 2, "(Left,Right) pairs that can be assigned").
    __output__("assign", 2, "(Left,Right)").
    __example__("__apply_template__(\"@dumbo/guess one-to-one assignment\", (left, worker), (right, job), (allowed, can_do), (assign, does)).").
    __test__("worker(ann). worker(bob). job(j1). job(j2). can_do(ann,j1). can_do(bob,j1). can_do(bob,j2).", "does(ann,j1). does(bob,j2).").
    __test__("worker(ann). worker(bob). job(j1). can_do(ann,j1). can_do(bob,j1).", "UNSAT").

    {assign(X,Y) : allowed(X,Y), right(Y)} = 1 :- left(X).
    :- right(Y), #count{X : assign(X,Y)} > 1.
__end__.

__template__("@dumbo/undirected edges").
    __doc__(
        "Normalize the links of an undirected graph given in either or both directions (`link/2`): each edge is reported once as `edge(X,Y)` with X < Y.",
        "Self-loops are dropped. For both directions of every link, see `@dumbo/symmetric closure`."
    ).
    __topic__("graphs").
    __input__("link", 2, "edges, in either or both directions").
    __output__("edge", 2, "(X,Y) with X < Y for each edge").
    __example__("__apply_template__(\"@dumbo/undirected edges\", (link, road), (edge, road_once)).").
    __test__("road(a,b). road(b,a). road(c,b). road(c,c).", "road_once(a,b). road_once(b,c).").

    edge(X,Y) :- link(X,Y), X < Y.
    edge(X,Y) :- link(Y,X), X < Y.
__end__.
