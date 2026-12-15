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
