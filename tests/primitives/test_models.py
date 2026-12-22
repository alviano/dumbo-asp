from builtins import ValueError

import clingo
import clingo.ast
import pytest

from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.programs import SymbolicProgram


@pytest.mark.parametrize("atoms", [
    ["a", "b", "c"],
    ["a", "-b", "c"],
    ["a(1)", "a(2)", "a(b)"],
])
def test_valid_model_of_atoms(atoms):
    assert len(Model.of_atoms(atoms)) == len(atoms)
    assert len(Model.of_atoms(*atoms)) == len(atoms)


@pytest.mark.parametrize("atoms", [
    ["\"a\"", "b", "c"],
    ["a", "not b", "c"],
    ["a(X)", "a(2)", "a(b)"],
])
def test_invalid_model_of_atoms(atoms):
    with pytest.raises(ValueError):
        Model.of_atoms(atoms)


def test_model_of_atoms_cannot_receive_a_program():
    with pytest.raises(ValueError):
        Model.of_atoms(SymbolicProgram.parse("a."))


def test_model_of_empty_program():
    assert len(Model.of_program("")) == 0


def test_model_drop():
    assert len(Model.of_atoms("a(1)", "a(1,2)", "b(1)", "c(2)").drop(Predicate.parse("b"))) == 3
    assert len(Model.of_atoms("a(1)", "a(1,2)", "b(1)", "c(2)").drop(Predicate.parse("a"))) == 2
    assert len(Model.of_atoms("a(1)", "a(1,2)", "b(1)", "c(2)").drop(Predicate.parse("a/2"))) == 3
    assert len(Model.of_elements("a(1)", "1", '"a(1)"').drop(Predicate.parse("a/1"))) == 2
    assert len(Model.of_elements("a(1)", "1", 2, '"a(1)"').drop(numbers=True)) == 3
    assert len(Model.of_elements("a(1)", "1", 2, '"a(1)"').drop(numbers=True, strings=True)) == 1


def test_model_of_control():
    control = clingo.Control()
    control.add("base", [], "c. a. b.")
    control.ground([("base", [])])
    model = Model.of_control(control)
    assert len(model) == 3
    assert model[0].predicate == Predicate.parse("a/0")
    assert model[1].predicate == Predicate.parse("b/0")
    assert model[2].predicate == Predicate.parse("c/0")


def test_model_of_control_with_show_numbers():
    control = clingo.Control()
    control.add("base", [], "#show 1.")
    control.ground([("base", [])])
    model = Model.of_control(control)
    assert len(model) == 1
    assert model[0] == 1


def test_no_model():
    control = clingo.Control()
    control.add("base", [], "a :- not a.")
    control.ground([("base", [])])
    with pytest.raises(ValueError):
        Model.of_control(control)


def test_model_of_control_cannot_be_used_for_more_than_one_model():
    control = clingo.Control(["0"])
    control.add("base", [], "{a}.")
    control.ground([("base", [])])
    with pytest.raises(ValueError):
        Model.of_control(control)


def test_model_as_facts():
    assert Model.of_atoms("a", "b", "c").as_facts == "a.\nb.\nc."


def test_model_block_up():
    assert Model.of_atoms("a", "b").block_up == ":- a, b."


def test_model_project():
    assert Model.of_atoms("a(1,2,3)").project(Predicate.parse("a/3"), 1).as_facts == "a(2,3)."


def test_model_substitute():
    assert Model.of_atoms("a(1,2,3)").substitute(Predicate.parse("a/3"), 1, Parser.parse_ground_term("5")).as_facts == \
           "a(5,2,3)."


def test_model_of_elements():
    assert Model.of_elements(1, "2", "\"3\"").as_facts == """
__number(1).
__string(\"2\").
__string(\"3\").
    """.strip()


def test_model_compute_substitutions():
    model = Model.of_program("""
block((sub, Row', Col'), (Row, Col)) :- Row = 1..9; Col = 1..9; Row' = (Row-1) / 3; Col' = (Col-1) / 3.
    """)
    res = model.compute_substitutions(
        arguments="Row, Col",
        number_of_arguments=2,
        conjunctive_query="block((sub, Row', Col'), (Row, Col)), block((sub, Row', Col'), (7, 9))",
    )
    assert len(res) == 9


def test_strings_with_quotes_as_facts_and_choice_rules():
    model = Model.of_elements(clingo.String('say "hi"\\now'), "a")
    assert Model.of_program(model.as_facts).filter(when=lambda atom: atom.predicate_name == "__string") == \
           Model.of_atoms(clingo.Function("__string", [clingo.String('say "hi"\\now')]))
    control = clingo.Control()
    control.add(model.as_choice_rules)
    control.ground([("base", [])])


def test_rename_substitute_and_project_keep_numbers_and_strings():
    model = Model.of_elements("a(1,2)", 3, '"s"')
    assert model.rename(Predicate.parse("a/2"), Predicate.parse("b/2")) == Model.of_elements("b(1,2)", 3, '"s"')
    assert model.substitute(Predicate.parse("a/2"), 1, clingo.Number(5)) == Model.of_elements("a(5,2)", 3, '"s"')
    assert model.project(Predicate.parse("a/2"), 1) == Model.of_elements("a(2)", 3, '"s"')


def test_models_with_classical_negation_do_not_depend_on_order():
    assert Model.of_atoms("p(1)", "-p(1)") == Model.of_atoms("-p(1)", "p(1)")
    assert [str(atom) for atom in Model.of_atoms("-p(1)", "p(1)")] == ["p(1)", "-p(1)"]


@pytest.mark.parametrize("program,expected", [
    ("a.", "a"),
    ("{a}. :- not a.", "a"),
    ("{a}. #show.", ""),
    ("{a;b}. :- not a. #show a/0.", "a"),
    ("{a;b}=1. #minimize{1:a; 2:b}.", "a"),
    ("{a;b;c}=1. #minimize{3:a; 2:b; 1,x:c}. :~ c. [5@2]", "b"),
    ("{a;b}=1. #minimize{1:a; 1:b}. #show.", ""),
])
def test_of_program_returns_the_unique_model(program, expected):
    assert str(Model.of_program(program)) == expected


@pytest.mark.parametrize("program", [
    "{a}.",
    "{a;b}. :- not a. #show b/0.",
    "{a;b}=1. #minimize{1:a; 1:b}.",
    "{a;b}=1. {c}. #minimize{1:a; 1:b}. #show c/0.",
])
def test_of_program_rejects_multiple_models(program):
    with pytest.raises(Model.MultipleModelsError):
        Model.of_program(program)


def test_of_program_rejects_programs_without_models():
    with pytest.raises(Model.NoModelError):
        Model.of_program("a. :- a.")


def test_of_control_with_default_configuration_returns_the_first_or_best_model():
    control = clingo.Control()
    control.add("{a}.")
    control.ground([("base", [])])
    assert len(Model.of_control(control)) <= 1
    control = clingo.Control()
    control.add("{a;b}=1. #minimize{1:a; 2:b}.")
    control.ground([("base", [])])
    assert str(Model.of_control(control)) == "a"


def test_of_elements_takes_non_terms_as_strings():
    assert list(Model.of_elements("hello world")) == ["hello world"]


def test_block_up_of_empty_model_blocks_everything():
    assert Model.empty().block_up == ":- ."


def test_block_up_rejects_numbers_and_strings():
    with pytest.raises(ValueError):
        _ = Model.of_elements("a", 1).block_up
    with pytest.raises(ValueError):
        _ = Model.of_elements("a", '"s"').block_up


def test_compute_substitutions_after_an_invalid_query():
    model = Model.of_atoms("p(1)")
    with pytest.raises(ValueError):
        model.compute_substitutions(arguments="Y", number_of_arguments=1, conjunctive_query="p(X)")
    with pytest.raises(ValueError):
        model.compute_substitutions(arguments="X", number_of_arguments=1, conjunctive_query="p(X")
    assert model.compute_substitutions(arguments="X", number_of_arguments=1, conjunctive_query="p(X)") == \
           ([clingo.Number(1)],)


def test_of_program_rejects_syntax_errors_with_value_error():
    with pytest.raises(ValueError):
        Model.of_program("a :- ")


def test_rename_substitute_and_project_keep_strong_negation():
    predicate = Predicate.parse("p/2")
    model = Model.of_atoms("-p(1,2)", "p(3,4)")
    assert model.rename(predicate, Predicate.parse("q/2")) == Model.of_atoms("-q(1,2)", "q(3,4)")
    assert model.substitute(predicate, 1, clingo.Number(5)) == Model.of_atoms("-p(5,2)", "p(5,4)")
    assert model.project(predicate, 1) == Model.of_atoms("-p(2)", "p(4)")


@pytest.mark.parametrize("string", ['say "hi"', "a\\\\b", "a\nb", '"', "", '"a"b"'])
def test_of_elements_takes_any_non_atom_string_as_string(string):
    assert list(Model.of_elements(string)) == [string]
    assert Model.of_program(Model.of_elements(string).as_facts) == \
           Model.of_atoms(clingo.Function("__string", [clingo.String(string)]))


def test_models_with_mixed_elements_are_totally_ordered():
    models = [Model.of_atoms("p"), Model.of_elements(1), Model.of_elements('"s"'), Model.empty(),
              Model.of_elements(1, "p")]
    assert [str(model) for model in sorted(models)] == ["", "1", "1 p", "s", "p"]
    assert Model.of_elements(1) < Model.of_atoms("p")
    assert Model.of_atoms("p") >= Model.of_elements(2)
