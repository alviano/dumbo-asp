import clingo
import pytest
from dumbo_utils.validation import ValidationError

from dumbo_asp.primitives.atoms import SymbolicAtom
from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.rules import ANONYMOUS_VARIABLE_PREFIX, SymbolicRule
from dumbo_asp.primitives.terms import SymbolicTerm


@pytest.mark.parametrize("rule", [
    "a :- b.",
    "a(X) :- b(X).",
    "a(X) :- b(Y).",
    "a\n\t:- b.",
    "a :- b( 1 ).",
])
def test_parse_valid_symbolic_rule(rule):
    assert str(SymbolicRule.parse(rule)) == rule


@pytest.mark.parametrize("rule", [
    "a :- b.\na(X) :- b(X).",
    "a(X) :- b(.",
])
def test_parse_invalid_symbolic_rule(rule):
    with pytest.raises(ValueError):
        SymbolicRule.parse(rule)


def test_symbolic_rule_predicates():
    assert set(SymbolicRule.parse("a(X) :- b(X), not c(X).").predicates) == \
           set(Predicate.parse(p) for p in "a/1 b/1 c/1".split())


def test_symbolic_rule_head_variables():
    assert SymbolicRule.parse("a(X) :- b(X,Y).").head_variables == ("X",)
    assert SymbolicRule.parse("{a(X,Z) : c(Z)} = 1 :- b(X,Y).").head_variables == ("X", "Z")


def test_symbolic_rule_body_variables():
    assert SymbolicRule.parse("a(X) :- b(X,Y).").body_variables == ("X", "Y")
    assert SymbolicRule.parse("{a(X,Z) : c(Z)} = 1 :- b(X,Y), not c(W).").body_variables == ("W", "X", "Y")


def test_symbolic_rule_global_safe_variables():
    assert SymbolicRule.parse("a(X) :- b(X,Y).").global_safe_variables == ("X", "Y")
    assert SymbolicRule.parse("a(X,Y) :- b(X).").global_safe_variables == ("X",)
    assert SymbolicRule.parse("a(X) :- b(X), not c(Y).").global_safe_variables == ("X",)
    assert SymbolicRule.parse("a(X) :- X = #count{Y : b(Y)} = X.").global_safe_variables == ("X",)


def test_symbolic_rule_global_safe_variables_when_there_are_anonymous_variables():
    assert SymbolicRule.parse("a(X) :- b(X,_).").global_safe_variables == ("X",)


def test_symbolic_rule_with_extended_body():
    assert str(SymbolicRule.parse("a.").with_extended_body(SymbolicAtom.parse("b"))) == "a :- b."
    assert str(SymbolicRule.parse("a :- b.").with_extended_body(SymbolicAtom.parse("c"), clingo.ast.Sign.Negation)) == \
           "a :- b; not c."
    assert str(SymbolicRule.parse(" a( X , Y ) . ").with_extended_body(SymbolicAtom.parse(" b( Z ) "))) == \
           " a( X , Y )  :- b( Z ). "


def test_symbolic_rule_with_chopped_body():
    assert str(SymbolicRule.parse("a :- b, c.").with_chopped_body()) == "a :- b."
    assert str(SymbolicRule.parse("a :- b, not c.").with_chopped_body()) == "a :- b."
    assert str(SymbolicRule.parse("a :- b.").with_chopped_body()) == "a."
    with pytest.raises(ValidationError):
        SymbolicRule.parse("a.").with_chopped_body()

    assert str(SymbolicRule.parse("a :- b , c.").with_chopped_body(with_backward_search=True)) == "a :- b ."
    assert str(SymbolicRule.parse("a :- b ; c.").with_chopped_body(with_backward_search=True)) == "a :- b ."
    assert (str(SymbolicRule.parse("a :- b %* foo *%, c.").with_chopped_body(with_backward_search=True)) ==
            "a :- b %* foo *%.")
    assert str(SymbolicRule.parse("a :- b.").with_chopped_body(with_backward_search=True,
                                                               backward_search_symbols=(' :-',))) == "a."


def test_symbolic_rule_body_as_string():
    assert SymbolicRule.parse("a :- b, c.").body_as_string() == "b; c"
    assert SymbolicRule.parse("a :- b, not c.").body_as_string(drop_negative_literals=True) == "b"


def test_symbolic_rule_apply_variable_substitution():
    assert str(SymbolicRule.parse("a(X) :- b(X,Y).").apply_variable_substitution(X=SymbolicTerm.of_int(1))) == \
           "a(1) :- b(1,Y)."


def test_symbolic_rule_is_fact():
    assert SymbolicRule.parse("a.").is_fact
    assert SymbolicRule.parse("a(1).").is_fact
    assert SymbolicRule.parse("a(x).").is_fact
    assert SymbolicRule.parse("a(X).").is_fact
    assert not SymbolicRule.parse("a | b.").is_fact


def test_expand_zero_global_variables_with_local_variables():
    rule = SymbolicRule.parse(":- bar(X) : foo(X).")
    rules = rule.expand_global_and_local_variables(herbrand_base=Model.of_program("foo(1..3)."))
    assert len(rules) == 1
    assert str(rules[0]) == ":- bar(3); bar(2); bar(1)."


def test_expand_local_variables_in_conditional_literal_may_be_empty():
    rule = SymbolicRule.parse(":- bar(X) : foo(X).")
    rules = rule.expand_global_and_local_variables(herbrand_base=Model.empty())
    assert len(rules) == 1
    assert str(rules[0]) == ":- #true."


def test_expand_global_variables_when_there_are_anonymous_variables():
    rule = SymbolicRule.parse("a(X) :- b(X,_).")
    rules = rule.expand_global_and_local_variables(herbrand_base=Model.of_program("b(1..3, 6..7)."))
    assert len(rules) == 3
    assert "a(1) :- b(1,_)." in '\n'.join(str(rule) for rule in rules)

    rule = rule.with_named_anonymous_variables
    rules = rule.expand_global_and_local_variables(herbrand_base=Model.of_program("b(1..3, 6..7)."))
    assert len(rules) == 6
    assert "a(1) :- b(1,6)." in '\n'.join(str(rule) for rule in rules)


def test_with_named_anonymous_variables():
    assert SymbolicRule.parse("a(X) :- b(X,_).").with_named_anonymous_variables == SymbolicRule.parse(f"a(X) :- b(X,{ANONYMOUS_VARIABLE_PREFIX}_1).")


def test_predicate_renaming_in_symbolic_rule():
    rule = SymbolicRule.parse("a(b) :- b(a).")
    rule = rule.apply_predicate_renaming(a=Predicate.parse("c"))
    assert str(rule) == "c(b) :- b(a)."


def test_predicate_renaming_debug_is_special():
    # functions of arity 0 in __debug__ are not renamed
    rule = SymbolicRule.parse("__debug__(foo, foo(1)) :- foo, foo(1), buzz(foo, foo(1)).")
    rule = rule.apply_predicate_renaming(foo=Predicate.parse("bar"))
    assert str(rule) == "__debug__(foo,bar(1)) :- bar; bar(1); buzz(foo,foo(1))."


def test_rule_to_zero_simplification_version():
    rule = SymbolicRule.parse("a(X) :- b(X,Y).").to_zero_simplification_version()
    assert rule == SymbolicRule.parse('__false__(("YShYKSA6LSBiKFgsWSku", ("X","Y")), (X,Y)) |\na(X) :- b(X,Y).')


def test_rule_to_zero_simplification_version_compact():
    rule = SymbolicRule.parse("a(X) :- b(X,Y).").to_zero_simplification_version(compact=True)
    assert rule == SymbolicRule.parse('__false__ |\na(X) :- b(X,Y).')
    assert rule == SymbolicRule.parse('__false__ |\na(X) :- b(X,Y).')


def test_rule_is_choice_rule():
    assert SymbolicRule.parse("{a}.").is_choice_rule
    assert not SymbolicRule.parse("a.").is_choice_rule
    assert SymbolicRule.parse("{a(X) : b(X,Y)} = 1 :- c(Y).").is_choice_rule


def test_rule_to_zero_simplification_version_choice_with_elements():
    rule = SymbolicRule.parse("1 <= %* comment *% {a(X)} :- b(X,Y).").to_zero_simplification_version()
    assert rule == SymbolicRule.parse(
        '1 <= %* comment *% {__false__(("MSA8PSAlKiBjb21tZW50IColIHthKFgpfSA6LSBiKFgsWSku", ("X","Y")), (X,Y));\n'
        '                    a(X)} '
        ':- b(X,Y).')


def test_rule_to_zero_simplification_version_choice_with_no_elements():
    rule = SymbolicRule.parse("1 <= %* comment {} *% {} :- b(X,Y).").to_zero_simplification_version()
    assert rule == SymbolicRule.parse(
        '1 <= %* comment {} *% '
        '{__false__(("MSA8PSAlKiBjb21tZW50IHt9IColIHt9IDotIGIoWCxZKS4=", ("X","Y")), (X,Y))} :- b(X,Y).')


def test_rule_to_zero_simplification_version_constraint():
    rule = SymbolicRule.parse(":- b(X,Y).").to_zero_simplification_version()
    assert rule == SymbolicRule.parse(
        '__false__(("Oi0gYihYLFkpLg==", ("X","Y")), (X,Y))\n:- b(X,Y).')


def test_rule_positive_body_literals():
    assert len(SymbolicRule.parse(":- b(X), c(X), not d(X).").positive_body_literals) == 2
    assert len(SymbolicRule.parse("a(X) :- X == 1..2.").positive_body_literals) == 0


def test_rule_negative_body_literals():
    assert len(SymbolicRule.parse(":- b(X), c(X), not d(X).").negative_body_literals) == 1
    assert len(SymbolicRule.parse("a(X) :- X == 1..2, not X == 2..3.").negative_body_literals) == 0


def test_rule_serialization():
    assert Model.of_atoms(SymbolicRule.parse("a(1) :- b(1,2), not c(2).").serialize()).as_facts == """
head("YSgxKSA6LSBiKDEsMiksIG5vdCBjKDIpLg==","YSgxKQ==").
neg_body("YSgxKSA6LSBiKDEsMiksIG5vdCBjKDIpLg==","YygyKQ==").
pos_body("YSgxKSA6LSBiKDEsMiksIG5vdCBjKDIpLg==","YigxLDIp").
rule("YSgxKSA6LSBiKDEsMiksIG5vdCBjKDIpLg==").    
    """.strip()


def test_constraint_serialization():
    assert Model.of_atoms(SymbolicRule.parse(":- b(1,2), not c(2).".strip()).serialize(base64_encode=False)) == \
           Model.of_program("""
neg_body(":- b(1,2), not c(2).","c(2)").
pos_body(":- b(1,2), not c(2).","b(1,2)").
rule(":- b(1,2), not c(2).").
           """.strip())


def test_choice_rule_serialization():
    assert Model.of_atoms(SymbolicRule.parse("{a; b} = 1 :- c.".strip()).serialize(base64_encode=False)) == \
           Model.of_program("""
choice("{a; b} = 1 :- c.",1,1).
head("{a; b} = 1 :- c.","a").
head("{a; b} = 1 :- c.","b").
pos_body("{a; b} = 1 :- c.","c").
rule("{a; b} = 1 :- c.").
           """.strip())


def test_disjunctive_rule_serialization():
    assert Model.of_atoms(SymbolicRule.parse("a | b :- c.".strip()).serialize(base64_encode=False)) == \
           Model.of_program("""
head("a | b :- c.","a").
head("a | b :- c.","b").
pos_body("a | b :- c.","c").
rule("a | b :- c.").
           """.strip())


def test_interval_serialization():
    assert Model.of_atoms(SymbolicRule.parse("a :- 1 = 2..3.").serialize(base64_encode=False)) == \
           Model.of_program("""
head("a :- 1 = 2..3.","a").
pos_body("a :- 1 = 2..3.","1 = (2..3)").
rule("a :- 1 = 2..3.").
           """.strip())
    assert Model.of_atoms(SymbolicRule.parse("a :- 2 = 1..3.").serialize(base64_encode=False)) == \
           Model.of_program("""
head("a :- 2 = 1..3.","a").
rule("a :- 2 = 1..3.").
           """.strip())


def test_head_elements():
    assert ' '.join(atom for atom in SymbolicRule.parse("a(X) :- b(X).").head_elements) == "a(X)"
    assert ' '.join(atom for atom in SymbolicRule.parse("a(X) | c(X) :- b(X).").head_elements) == "a(X) c(X)"
    assert ' '.join(atom for atom in SymbolicRule.parse("{a(X); c(X)} :- b(X).").head_elements) == "a(X) c(X)"
    assert ' '.join(atom for atom in SymbolicRule.parse("{a(X) : X = 1..3} :- b(X).").head_elements) == "a(X): X = (1..3)"


@pytest.mark.parametrize("variable", ["X", "Xy", "Long_name"])
def test_rule_to_zero_simplification_version_one_variable_gives_tuples(variable):
    rule = SymbolicRule.parse(f"a({variable}) :- b({variable}).").to_zero_simplification_version()
    assert f'("{variable}",)), ({variable},))' in str(rule)


@pytest.mark.parametrize("rule, expected", [
    ("a.", True), ("-a.", True), ("#false.", True), ("a(1;2).", False), ("-a :- b.", False), ("{a}.", False),
])
def test_is_fact(rule, expected):
    assert SymbolicRule.parse(rule).is_fact == expected


def test_head_atom_of_strongly_negated_fact():
    atom = SymbolicRule.parse("-a(1).").head_atom
    assert str(atom) == "-a(1)" and atom.strongly_negated


@pytest.mark.parametrize("rule, expected", [
    ("-a | b :- c.", ("-a", "b")),
    ("{-a; b}.", ("-a", "b")),
    ("-a(1;2).", ("-a(1)", "-a(2)")),
])
def test_head_elements_keep_strong_negation(rule, expected):
    assert SymbolicRule.parse(rule).head_elements == expected


def test_body_literals_with_strong_negation():
    rule = SymbolicRule.parse("a :- -e, b, not -f.")
    assert [str(atom) for atom in rule.positive_body_literals] == ["-e", "b"]
    assert rule.positive_body == rule.positive_body_literals
    assert [str(atom) for atom in rule.negative_body_literals] == ["-f"]


@pytest.mark.parametrize("accessor", ["positive_body", "positive_body_literals", "negative_body_literals"])
def test_body_accessors_reject_directives(accessor):
    with pytest.raises(ValueError, match="rules only"):
        getattr(SymbolicRule.parse("#show a/1."), accessor)


def test_choice_lower_bound_is_a_string():
    assert SymbolicRule.parse("{a}.").choice_lower_bound == "0"
    assert SymbolicRule.parse("1 <= {a}.").choice_lower_bound == "1"


def test_serialize_keeps_comparisons_with_variables():
    serialized = SymbolicRule.parse("a :- b, X = 1, 1 < 2, not 2 < 1.").serialize_as_strings(base64_encode=False)
    bodies = [atom for atom in serialized if "_body(" in atom]
    assert bodies == ['pos_body("a :- b, X = 1, 1 < 2, not 2 < 1.", "b")',
                      'pos_body("a :- b, X = 1, 1 < 2, not 2 < 1.", "X = 1")']


def test_to_zero_simplification_version_of_disabled_rule():
    rule = SymbolicRule.parse("a(X) :- b(X).").disable().to_zero_simplification_version()
    assert rule.disabled
    assert str(rule).startswith("%* __false__(")


def test_non_ascii_text_keeps_rules_intact():
    rule = SymbolicRule.parse('b :- a("è").')
    assert str(rule.with_extended_body(SymbolicAtom.parse("c"))) == 'b :- a("è"); c.'
    assert str(rule.with_chopped_body()) == 'b.'
    assert str(SymbolicRule.parse('p("日本", _) :- q(_).').with_named_anonymous_variables) == \
        f'p("日本", {ANONYMOUS_VARIABLE_PREFIX}_1) :- q({ANONYMOUS_VARIABLE_PREFIX}_2).'


def test_named_anonymous_variables_on_the_same_line():
    assert str(SymbolicRule.parse("a :- q(_,_), r(_).").with_named_anonymous_variables) == \
        f"a :- q({ANONYMOUS_VARIABLE_PREFIX}_1,{ANONYMOUS_VARIABLE_PREFIX}_2), r({ANONYMOUS_VARIABLE_PREFIX}_3)."


def test_extended_body_of_rule_without_text():
    rule = SymbolicRule.parse("b.").apply_predicate_renaming(b=Predicate.parse("a"))  # built from the AST
    assert str(rule.with_extended_body(SymbolicAtom.parse("c"))) == "a :- c."


@pytest.mark.parametrize("rule, expected", [
    ("a :- X = p(1), p(X).", "a :- X = p(1); z(X)."),
    ("a :- #count{p(X): p(X)} > 0.", "a :- 0 < #count { p(X): z(X) }."),
    (":~ p(X). [1@1,p(X)]", ":~ z(X). [1@1,p(X)]"),
    ("a :- @p(1) = 1, -p(1).", "a :- @p(1) = 1; -z(1)."),
    ("q(p(1)) :- p(1;2).", "q(p(1)) :- z(1;2)."),
    ("#show p(X) : p(X).", "#show z(X) : z(X)."),
])
def test_predicate_renaming_does_not_rename_terms(rule, expected):
    assert str(SymbolicRule.parse(rule).apply_predicate_renaming(p=Predicate.parse("z"))) == expected


def test_match_atoms_with_arithmetic():
    assert SymbolicRule.parse("q(X) :- p(X+1), r(X).").match(SymbolicAtom.parse("p(X)"))
    assert SymbolicRule.parse("p(1..3).").match(SymbolicAtom.parse("p(1..3)"))
    assert not SymbolicRule.parse("p(1..3).").match(SymbolicAtom.parse("q(X)"))


def test_zero_simplification_of_explicit_false_and_head_aggregates():
    assert str(SymbolicRule.parse("#false :- a.").to_zero_simplification_version(compact=True)) == "__false__ :- a."
    with pytest.raises(ValueError):
        SymbolicRule.parse("#sum{X: p(X)} = 2 :- r.").to_zero_simplification_version()


@pytest.mark.parametrize("rule", ["a. % note", 'a("*%").'])
def test_disabled_rule_with_percent_is_valid(rule):
    text = str(SymbolicRule.parse(rule).disable())
    assert [str(statement) for statement in Parser.parse_program(text + "\nb.")] == ["b."]


def test_chop_only_literal_of_constraint():
    assert str(SymbolicRule.parse(":- b.").with_chopped_body()) == "#false."


@pytest.mark.parametrize("access", [
    lambda: SymbolicRule.parse("{a}.").head_atom,
    lambda: SymbolicRule.parse("a | b.").head_atom,
    lambda: SymbolicRule.parse("#show a/0.").global_safe_variables,
    lambda: SymbolicRule.parse("#show a/0.").head_variables,
])
def test_unsupported_accessors_raise_value_error(access):
    with pytest.raises(ValueError):
        access()


def test_expand_global_safe_variables_accepts_iterators():
    rules = SymbolicRule.parse("p(X) :- q(X).").expand_global_safe_variables(
        variables=iter(["X"]), herbrand_base=Model.of_program("q(1)."))
    assert [str(rule) for rule in rules] == ["p(1) :- q(1)."]


@pytest.mark.parametrize("rule, expected", [
    ("a(1).", ["a/1"]),
    ("a(X) :- b(X).", ["a/1"]),
    ("a(1;2).", ["a/1"]),
    ("a; -b :- c.", ["a/0", "b/0"]),
    ("{a(X) : b(X)} = 1 :- c.", ["a/1"]),
    ("#sum{1 : a(X) : b(X)} >= 1 :- c.", ["a/1"]),
    ("a(X) : b(X) :- c.", ["a/1"]),
    (":- a.", []),
    ("not a :- b.", []),
    (":~ a. [1@1]", []),
    ("#show a/1.", []),
])
def test_head_predicates(rule, expected):
    assert [f"{p.name}/{p.arity}" for p in SymbolicRule.parse(rule).head_predicates] == expected
