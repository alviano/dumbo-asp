__template__("@dumbo/reflexive closure").
    __doc__("Compute the reflexive closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.").
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "relation plus X-X for every element X").

    __example__.
        city(a). city(b).
        road(a,b).
        __apply_template__("@dumbo/reflexive closure", (element, city), (relation, road), (closure, road_or_stay)).
        __expect_model__(road_or_stay(a,a), road_or_stay(b,b), road_or_stay(a,b)).
    __end_example__.

    __test__("closure into the relation itself").
        element(a). element(b).
        link(a,b).
        __apply_template__("@dumbo/reflexive closure", (relation, link), (closure, link)).
        __expect_model__(element(a), element(b), link(a,b), link(a,a), link(b,b)).
    __end_test__.

    closure(X,X) :- element(X).
    closure(X,Y) :- relation(X,Y).
__end__.

__template__("@dumbo/reflexive closure guaranteed").
    __doc__(
        "Compute the reflexive closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a `__debug__` atom is produced."
    ).
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "relation plus X-X for every element X").

    __example__.
        city(a). city(b).
        road(a,b).
        __apply_template__("@dumbo/reflexive closure guaranteed", (element, city), (relation, road), (closure, road_or_stay)).
        __expect_model__(road_or_stay(a,a), road_or_stay(b,b), road_or_stay(a,b)).
    __end_example__.

    __test__("closure altered outside the template").
        city(a). city(b).
        road(a,b).
        road_or_stay(b,a).
        __apply_template__("@dumbo/reflexive closure guaranteed", (element, city), (relation, road), (closure, road_or_stay)).
        __apply_template__("@dumbo/fail if debug messages").
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/reflexive closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/symmetric closure").
    __doc__("Compute the symmetric closure (in `closure/2`) of the relation encoded by predicate `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation, e.g. undirected edges given in one direction").
    __output__("closure", 2, "relation in both directions").

    __example__.
        bridge(a,b).
        __apply_template__("@dumbo/symmetric closure", (relation, bridge), (closure, adjacent)).
        __expect_model__(adjacent(a,b), adjacent(b,a)).
    __end_example__.

    __test__("loops and links in both directions").
        bridge(a,a). bridge(a,b). bridge(b,a).
        __apply_template__("@dumbo/symmetric closure", (relation, bridge), (closure, adjacent)).
        __expect_model__(adjacent(a,a), adjacent(a,b), adjacent(b,a)).
    __end_test__.

    closure(X,Y) :- relation(X,Y).
    closure(X,Y) :- relation(Y,X).
__end__.

__template__("@dumbo/symmetric closure guaranteed").
    __doc__(
        "Compute the symmetric closure (in `closure/2`) of the relation encoded by predicate `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a `__debug__` atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation, e.g. undirected edges given in one direction").
    __output__("closure", 2, "relation in both directions").

    __example__.
        bridge(a,b).
        __apply_template__("@dumbo/symmetric closure guaranteed", (relation, bridge), (closure, adjacent)).
        __expect_model__(adjacent(a,b), adjacent(b,a)).
    __end_example__.

    __test__("closure altered outside the template").
        bridge(a,b).
        adjacent(a,c).
        __apply_template__("@dumbo/symmetric closure guaranteed", (relation, bridge), (closure, adjacent)).
        __apply_template__("@dumbo/fail if debug messages").
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/symmetric closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/transitive closure").
    __doc__("Compute the transitive closure (in `closure/2`) of the relation encoded by predicate `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Z if Z is reachable from X in one or more steps").

    __example__.
        parent(a,b). parent(b,c).
        __apply_template__("@dumbo/transitive closure", (relation, parent), (closure, ancestor)).
        __expect_model__(ancestor(a,b), ancestor(b,c), ancestor(a,c)).
    __end_example__.

    __test__("closure into the relation itself").
        link(a,b). link(b,a).
        __apply_template__("@dumbo/transitive closure", (relation, link), (closure, link)).
        __expect_model__(link(a,b), link(b,a), link(a,a), link(b,b)).
    __end_test__.

    closure(X,Y) :- relation(X,Y).
    closure(X,Z) :- closure(X,Y), relation(Y,Z).
__end__.

__template__("@dumbo/transitive closure guaranteed").
    __doc__(
        "Compute the transitive closure (in `closure/2`) of the relation encoded by predicate `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a `__debug__` atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Z if Z is reachable from X in one or more steps").

    __example__.
        parent(a,b). parent(b,c).
        __apply_template__("@dumbo/transitive closure guaranteed", (relation, parent), (closure, ancestor)).
        __expect_model__(ancestor(a,b), ancestor(b,c), ancestor(a,c)).
    __end_example__.

    __test__("closure into the relation itself").
        link(a,b). link(b,a).
        __apply_template__("@dumbo/transitive closure guaranteed", (relation, link), (closure, link)).
        __apply_template__("@dumbo/fail if debug messages").
        __expect_model__(link(a,b), link(b,a), link(a,a), link(b,b)).
    __end_test__.

    __test__("closure altered outside the template").
        link(a,b).
        closure(a,a).
        __apply_template__("@dumbo/transitive closure guaranteed", (relation, link)).
        __apply_template__("@dumbo/fail if debug messages").
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/transitive closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/antisymmetric part").
    __doc__(
        "Remove X-Y if Y-X is also in the relation encoded by predicate `relation/2` (loops X-X are kept).",
        "The new relation is stored in predicate `closure/2`."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "X-Y of relation such that Y-X is not in relation (loops X-X are kept)").

    __example__.
        likes(a,b). likes(b,a). likes(a,c). likes(c,c).
        __apply_template__("@dumbo/antisymmetric part", (relation, likes), (closure, likes_one_way)).
        __expect_model__(likes_one_way(a,c), likes_one_way(c,c)).
    __end_example__.

    __test__("only mutual pairs").
        likes(a,b). likes(b,a).
        __apply_template__("@dumbo/antisymmetric part", (relation, likes), (closure, likes_one_way)).
        __project__(likes_one_way).
        __expect_model__.
    __end_test__.

    closure(X,Y) :- relation(X,Y), not relation(Y,X).
    closure(X,X) :- relation(X,X).
__end__.

__template__("@dumbo/equivalence closure").
    __doc__("Compute the equivalence closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.").
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "smallest equivalence relation containing relation").

    __example__.
        item(a). item(b). item(c).
        same(a,b).
        __apply_template__("@dumbo/equivalence closure", (element, item), (relation, same), (closure, equivalent)).
        __expect_model__(equivalent(a,a), equivalent(b,b), equivalent(c,c), equivalent(a,b), equivalent(b,a)).
    __end_example__.

    __test__("transitivity through the inverse").
        item(a). item(b). item(c). item(d).
        same(a,b). same(c,b).
        __apply_template__("@dumbo/equivalence closure", (element, item), (relation, same), (closure, equivalent)).
        __expect_model__(equivalent(a,a), equivalent(a,b), equivalent(a,c), equivalent(b,a), equivalent(b,b),
            equivalent(b,c), equivalent(c,a), equivalent(c,b), equivalent(c,c), equivalent(d,d)).
    __end_test__.

    % each closure extends the previous one, so that transitivity also applies to the links added by symmetry
    __apply_template__("@dumbo/reflexive closure").
    __apply_template__("@dumbo/symmetric closure", (relation, closure)).
    __apply_template__("@dumbo/transitive closure", (relation, closure)).
__end__.

__template__("@dumbo/equivalence closure guaranteed").
    __doc__(
        "Compute the equivalence closure (in `closure/2`) of the relation encoded by predicates `element/1` and `relation/2`.",
        "If the `closure/2` predicate is altered by other rules in the program, a `__debug__` atom is produced."
    ).
    __topic__("closures").
    __input__("element", 1, "the elements").
    __input__("relation", 2, "the relation").
    __output__("closure", 2, "smallest equivalence relation containing relation").

    __example__.
        item(a). item(b). item(c).
        same(a,b).
        __apply_template__("@dumbo/equivalence closure guaranteed", (element, item), (relation, same), (closure, equivalent)).
        __expect_model__(equivalent(a,a), equivalent(b,b), equivalent(c,c), equivalent(a,b), equivalent(b,a)).
    __end_example__.

    __test__("closure altered outside the template").
        item(a). item(b).
        same(a,b).
        equivalent(a,c).
        __apply_template__("@dumbo/equivalence closure guaranteed", (element, item), (relation, same), (closure, equivalent)).
        __apply_template__("@dumbo/fail if debug messages").
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/equivalence closure", (closure, __closure)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __closure), (output, closure)).
__end__.

__template__("@dumbo/inverse relation").
    __doc__("Compute the inverse relation (in `inverse/2`) of the relation encoded by predicate `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("inverse", 2, "Y-X for every X-Y in relation (also: transpose of cell(R,C))").

    __example__.
        parent(a,b).
        __apply_template__("@dumbo/inverse relation", (relation, parent), (inverse, child)).
        __expect_model__(child(b,a)).
    __end_example__.

    __test__("loops and several links").
        parent(a,a). parent(a,b). parent(a,c).
        __apply_template__("@dumbo/inverse relation", (relation, parent), (inverse, child)).
        __expect_model__(child(a,a), child(b,a), child(c,a)).
    __end_test__.

    inverse(Y,X) :- relation(X,Y).
__end__.

__template__("@dumbo/inverse relation guaranteed").
    __doc__(
        "Compute the inverse relation (in `inverse/2`) of the relation encoded by predicate `relation/2`.",
        "If the `inverse/2` predicate is altered by other rules in the program, a `__debug__` atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("inverse", 2, "Y-X for every X-Y in relation").

    __example__.
        parent(a,b).
        __apply_template__("@dumbo/inverse relation guaranteed", (relation, parent), (inverse, child)).
        __expect_model__(child(b,a)).
    __end_example__.

    __test__("inverse altered outside the template").
        parent(a,b).
        child(a,b).
        __apply_template__("@dumbo/inverse relation guaranteed", (relation, parent), (inverse, child)).
        __apply_template__("@dumbo/fail if debug messages").
        __expect__(unsat).
    __end_test__.

    __apply_template__("@dumbo/inverse relation", (inverse, __inverse)).
    __apply_template__("@dumbo/exact copy (arity 2)", (input, __inverse), (output, inverse)).
__end__.

__template__("@dumbo/relation composition").
    __doc__("Compute the relation composition (in `composed/2`) of the relation encoded by predicate `relation/2`.").
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("composed", 2, "X-Z if X-Y and Y-Z are in relation (two steps)").

    __example__.
        parent(a,b). parent(b,c).
        __apply_template__("@dumbo/relation composition", (relation, parent), (composed, grandparent)).
        __expect_model__(grandparent(a,c)).
    __end_example__.

    __test__("cycle").
        parent(a,b). parent(b,a).
        __apply_template__("@dumbo/relation composition", (relation, parent), (composed, grandparent)).
        __expect_model__(grandparent(a,a), grandparent(b,b)).
    __end_test__.

    composed(X,Z) :- relation(X,Y), relation(Y,Z).
__end__.

__template__("@dumbo/relation composition guaranteed").
    __doc__(
        "Compute the relation composition (in `composed/2`) of the relation encoded by predicate `relation/2`.",
        "If the `composed/2` predicate is altered by other rules in the program, a `__debug__` atom is produced."
    ).
    __topic__("closures").
    __input__("relation", 2, "the relation").
    __output__("composed", 2, "X-Z if X-Y and Y-Z are in relation (two steps)").

    __example__.
        parent(a,b). parent(b,c).
        __apply_template__("@dumbo/relation composition guaranteed", (relation, parent), (composed, grandparent)).
        __expect_model__(grandparent(a,c)).
    __end_example__.

    __test__("composition altered outside the template").
        parent(a,b). parent(b,c).
        grandparent(a,b).
        __apply_template__("@dumbo/relation composition guaranteed", (relation, parent), (composed, grandparent)).
        __apply_template__("@dumbo/fail if debug messages").
        __expect__(unsat).
    __end_test__.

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

    __example__.
        person(a). person(b).
        born_in(a,rome). born_in(b,rome).
        __apply_template__("@dumbo/relation is a function", (domain, person), (relation, born_in)).
        __expect__(sat).
    __end_example__.

    __test__.
        person(a). person(b).
        born_in(a,rome).
        __apply_template__("@dumbo/relation is a function", (domain, person), (relation, born_in)).
        __expect__(unsat).
    __end_test__.

    __test__.
        person(a).
        born_in(a,rome). born_in(a,paris).
        __apply_template__("@dumbo/relation is a function", (domain, person), (relation, born_in)).
        __expect__(unsat).
    __end_test__.

    :- domain(X), #count{Y : relation(X,Y)} != 1.
__end__.

__template__("@dumbo/relation is injective").
    __doc__("Require `relation/2` to be injective: no two different elements are related to the same value.").
    __topic__("closures").
    __input__("relation", 2, "(Element,Value)").

    __example__.
        assigned_desk(ann,1). assigned_desk(bob,2).
        __apply_template__("@dumbo/relation is injective", (relation, assigned_desk)).
        __expect__(sat).
    __end_example__.

    __test__.
        assigned_desk(ann,1). assigned_desk(bob,1).
        __apply_template__("@dumbo/relation is injective", (relation, assigned_desk)).
        __expect__(unsat).
    __end_test__.

    :- relation(X1,Y), relation(X2,Y), X1 != X2.
__end__.

__template__("@dumbo/relation is surjective").
    __doc__("Require `relation/2` to be surjective onto `codomain/1`: every element of the codomain is the value of some element.").
    __topic__("closures").
    __input__("relation", 2, "(Element,Value)").
    __input__("codomain", 1, "the values that must be covered").

    __example__.
        shift(day). shift(night).
        assigned_shift(ann,day). assigned_shift(bob,night).
        __apply_template__("@dumbo/relation is surjective", (relation, assigned_shift), (codomain, shift)).
        __expect__(sat).
    __end_example__.

    __test__.
        shift(day). shift(night).
        assigned_shift(ann,day). assigned_shift(bob,day).
        __apply_template__("@dumbo/relation is surjective", (relation, assigned_shift), (codomain, shift)).
        __expect__(unsat).
    __end_test__.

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

    __example__.
        task(a). task(b). task(c).
        not_after(a,a). not_after(b,b). not_after(c,c). not_after(a,b). not_after(a,c).
        __apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
        __expect__(sat).
    __end_example__.

    __test__.
        task(a). task(b).
        not_after(a,a). not_after(b,b). not_after(a,b). not_after(b,a).
        __apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
        __expect__(unsat).
    __end_test__.

    __test__.
        task(a). task(b). task(c).
        not_after(a,a). not_after(b,b). not_after(c,c). not_after(a,b). not_after(b,c).
        __apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
        __expect__(unsat).
    __end_test__.

    __test__.
        task(a). task(b).
        not_after(a,a). not_after(a,b).
        __apply_template__("@dumbo/relation is a partial order", (element, task), (relation, not_after)).
        __expect__(unsat).
    __end_test__.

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

    __example__.
        runner(a). runner(b).
        not_behind(a,a). not_behind(b,b). not_behind(a,b).
        __apply_template__("@dumbo/relation is a total order", (element, runner), (relation, not_behind)).
        __expect__(sat).
    __end_example__.

    __test__.
        runner(a). runner(b).
        not_behind(a,a). not_behind(b,b).
        __apply_template__("@dumbo/relation is a total order", (element, runner), (relation, not_behind)).
        __expect__(unsat).
    __end_test__.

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

    __example__.
        precedes(a,b). precedes(b,c). precedes(a,c). precedes(a,a).
        __apply_template__("@dumbo/transitive reduction", (relation, precedes), (reduction, immediately_precedes)).
        __expect_model__(immediately_precedes(a,b), immediately_precedes(b,c)).
    __end_example__.

    __test__("diamond").
        precedes(a,b). precedes(a,c). precedes(b,d). precedes(c,d). precedes(a,d).
        __apply_template__("@dumbo/transitive reduction", (relation, precedes), (reduction, immediately_precedes)).
        __expect_model__(immediately_precedes(a,b), immediately_precedes(a,c), immediately_precedes(b,d),
            immediately_precedes(c,d)).
    __end_test__.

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

    __example__.
        exam(math).
        room(r1). room(r2).
        held_in(math,r2).
        __apply_template__("@dumbo/guess total function", (domain, exam), (codomain, room), (function, held_in)).
        __expect_model__(held_in(math,r2)).
    __end_example__.

    __test__.
        exam(math). exam(art).
        room(r1).
        __apply_template__("@dumbo/guess total function", (domain, exam), (codomain, room), (function, held_in)).
        __expect_model__(held_in(math,r1), held_in(art,r1)).
    __end_test__.

    {function(X,Y) : codomain(Y)} = 1 :- domain(X).
__end__.

__template__("@dumbo/guess one-to-one assignment").
    __doc__(
        "Guess an assignment (`assign(Left,Right)`) of every element of `left/1` to a distinct element of `right/1`, using only the pairs in `allowed/2`.",
        "Every left element gets exactly one right element and every right element is used at most once; if the two sets have the same size, the assignment is a bijection. Typical uses: workers to jobs, students to projects, stable-marriage style problems."
    ).
    __topic__("closures").
    __input__("left", 1, "the elements to assign").
    __input__("right", 1, "the elements to assign to").
    __input__("allowed", 2, "(Left,Right) pairs that can be assigned").
    __output__("assign", 2, "(Left,Right)").

    __example__.
        worker(ann). worker(bob).
        job(j1). job(j2).
        can_do(ann,j1). can_do(bob,j1). can_do(bob,j2).
        __apply_template__("@dumbo/guess one-to-one assignment", (left, worker), (right, job), (allowed, can_do), (assign, does)).
        __expect_model__(does(ann,j1), does(bob,j2)).
    __end_example__.

    __test__.
        worker(ann). worker(bob).
        job(j1).
        can_do(ann,j1). can_do(bob,j1).
        __apply_template__("@dumbo/guess one-to-one assignment", (left, worker), (right, job), (allowed, can_do), (assign, does)).
        __expect__(unsat).
    __end_test__.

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

    __example__.
        road(a,b). road(b,a). road(c,b). road(c,c).
        __apply_template__("@dumbo/undirected edges", (link, road), (edge, road_once)).
        __expect_model__(road_once(a,b), road_once(b,c)).
    __end_example__.

    __test__("numbers").
        road(2,1). road(1,3). road(3,1).
        __apply_template__("@dumbo/undirected edges", (link, road), (edge, road_once)).
        __expect_model__(road_once(1,2), road_once(1,3)).
    __end_test__.

    edge(X,Y) :- link(X,Y), X < Y.
    edge(X,Y) :- link(Y,X), X < Y.
__end__.
