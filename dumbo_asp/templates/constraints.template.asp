__template__("@dumbo/satisfy clauses").
    __doc__(
        "Guess a truth assignment (`true/1`) satisfying the clauses given by their literals: `positive(Clause,Var)` and `negative(Clause,Var)`.",
        "A clause with `weight(Clause,W)` is soft: violating it costs W at priority `level/1` (default 0), as in weighted MaxSAT. Variables are the ones occurring in some clause."
    ).
    __topic__("logic and constraints").
    __clingo_option__("--opt-strategy", "usc,oll,stratify").
    __input__(positive, 2, "(Clause,Var): Var occurs positively in Clause").
    __input__(negative, 2, "(Clause,Var): Var occurs negatively in Clause").
    __input__(weight, 2, "optional (Clause,W) for soft clauses").
    __input__(level, 1, "optional priority of the cost (default 0)").
    __output__(true, 1, "the variables assigned true").

    __example__.
        pos(c1,x). pos(c2,y).
        neg(c1,y). neg(c3,x).
        weight(c3,1).
        __apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
    __end_example__.

    __test__.
        pos(c1,x). pos(c2,y).
        neg(c1,y). neg(c3,x).
        __apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
        __expect__(unsat).
    __end_test__.

    __test__.
        pos(c1,x). pos(c2,y).
        neg(c1,y). neg(c3,x).
        weight(c3,1).
        __apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
        __expect_model__(holds(x), holds(y)).
    __end_test__.

    __test__.
        pos(c1,x).
        neg(c2,x).
        weight(c1,3). weight(c2,1).
        __apply_template__("@dumbo/satisfy clauses", (positive, pos), (negative, neg), (true, holds)).
        __expect_model__(holds(x)).
    __end_test__.

    __zero(0).
    __apply_template__("@dumbo/default value", (input, level), (default, __zero), (output, __level)).
    __var(X) :- positive(_,X).
    __var(X) :- negative(_,X).
    __clause(C) :- positive(C,_).
    __clause(C) :- negative(C,_).
    __clause(C) :- weight(C,_).
    {true(X) : __var(X)}.
    __satisfied(C) :- positive(C,X), true(X).
    __satisfied(C) :- negative(C,X), not true(X).
    :- __clause(C), not weight(C,_), not __satisfied(C).
    :~ weight(C,W), not __satisfied(C), __level(L). [W@L,C]
__end__.

__template__("@dumbo/qualitative constraint network").
    __doc__(
        "Guess one base relation (`label(X,Y,R)`) for every ordered pair of distinct entities in `entity/1` so that every triple is consistent with the composition table: `composition(R1,R2,R3)` lists the relations R3 possible between X and Z when X R1 Y and Y R2 Z.",
        "Relations are the ones in `base/1`, with converses in `converse/2`; the table must respect converses, as in relation algebras, because each triple is checked once (X < Y < Z). A pair with `allowed(X,Y,R)` atoms can only take those relations (in either direction).",
        "Typical uses: Allen's interval algebra, RCC8, point algebra (qualitative temporal and spatial reasoning)."
    ).
    __topic__("logic and constraints").
    __input__(entity, 1, "the entities").
    __input__(base, 1, "the base relations").
    __input__(converse, 2, "(R,Converse of R)").
    __input__(composition, 3, "(R1,R2,R3): R3 is possible for the composition of R1 and R2").
    __input__(allowed, 3, "optional (X,Y,R): the relations allowed between X and Y").
    __output__(label, 3, "(X,Y,R) for every ordered pair of distinct entities").

    __example__.
        point(a;b;c).
        rel(lt;eq;gt).
        conv(lt,gt). conv(gt,lt). conv(eq,eq).
        comp(lt,lt,lt). comp(lt,eq,lt). comp(lt,gt,(lt;eq;gt)).
        comp(eq,R,R) :- rel(R).
        comp(gt,gt,gt). comp(gt,eq,gt). comp(gt,lt,(lt;eq;gt)).
        may_be(a,b,lt). may_be(b,c,lt). may_be(c,a,(gt;eq)).
        __apply_template__("@dumbo/qualitative constraint network", (entity, point), (base, rel), (converse, conv), (composition, comp), (allowed, may_be), (label, is)).
    __end_example__.

    __test__.
        point(a;b;c).
        rel(lt;eq;gt).
        conv(lt,gt). conv(gt,lt). conv(eq,eq).
        comp(lt,lt,lt). comp(lt,eq,lt). comp(lt,gt,(lt;eq;gt)).
        comp(eq,R,R) :- rel(R).
        comp(gt,gt,gt). comp(gt,eq,gt). comp(gt,lt,(lt;eq;gt)).
        may_be(a,b,lt). may_be(b,c,lt). may_be(c,a,lt).
        __apply_template__("@dumbo/qualitative constraint network", (entity, point), (base, rel), (converse, conv), (composition, comp), (allowed, may_be), (label, is)).
        __expect__(unsat).
    __end_test__.

    __test__.
        point(a;b;c).
        rel(lt;eq;gt).
        conv(lt,gt). conv(gt,lt). conv(eq,eq).
        comp(lt,lt,lt). comp(lt,eq,lt). comp(lt,gt,(lt;eq;gt)).
        comp(eq,R,R) :- rel(R).
        comp(gt,gt,gt). comp(gt,eq,gt). comp(gt,lt,(lt;eq;gt)).
        may_be(a,b,lt). may_be(b,c,lt). may_be(c,a,(gt;eq)).
        __apply_template__("@dumbo/qualitative constraint network", (entity, point), (base, rel), (converse, conv), (composition, comp), (allowed, may_be), (label, is)).
        __expect_model__(is(a,b,lt), is(b,c,lt), is(a,c,lt), is(b,a,gt), is(c,b,gt), is(c,a,gt)).
    __end_test__.

    __pair(X,Y) :- entity(X), entity(Y), X < Y.
    __excluded(X,Y,R) :- __pair(X,Y), base(R), allowed(X,Y,_), not allowed(X,Y,R).
    __excluded(X,Y,R) :- __pair(X,Y), base(R), converse(R,R'), allowed(Y,X,_), not allowed(Y,X,R').
    {label(X,Y,R) : base(R), not __excluded(X,Y,R)} = 1 :- __pair(X,Y).
    label(Y,X,R') :- label(X,Y,R), converse(R,R'), X < Y.
    % for relation algebras (tables respecting converses), checking each triple once is enough
    :- label(X,Y,R1), label(Y,Z,R2), X < Y, Y < Z, #count{R3 : label(X,Z,R3), composition(R1,R2,R3)} = 0.
__end__.
