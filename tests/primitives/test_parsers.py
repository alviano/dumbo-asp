import pytest

from dumbo_asp.primitives.parsers import Parser


def test_parser_error():
    with pytest.raises(Parser.Error) as err:
        Parser.parse_ground_term("\"a\nb")
    assert err.value.line == 1


@pytest.mark.parametrize("program", [
    "a",
    "a : -- b.",
    "a\n\n : --\n\n b.",
])
def test_parse_invalid_program(program):
    with pytest.raises(ValueError):
        Parser.parse_program(program)


def test_first_of_several_errors_is_reported():
    with pytest.raises(Parser.Error) as err:
        Parser.parse_program("a :- b(.\nc :- d(.")
    assert (err.value.line, err.value.begin) == (1, 8)
    assert "Line 1" in err.value.llm_message


def test_parser_error_accepts_notes_and_is_hashable():
    with pytest.raises(Parser.Error) as err:
        Parser.parse_program("a :- b(.")
    err.value.add_note("a note")
    assert err.value.__notes__ == ["a note"]
    assert err.value in {err.value}
    assert err.value.args == (err.value.message,)


@pytest.mark.parametrize("parse,string", [
    ("term", "f("),
    ("atom", "p("),
])
def test_errors_of_terms_and_atoms_are_parser_errors(parse, string):
    from dumbo_asp.primitives.atoms import SymbolicAtom
    from dumbo_asp.primitives.terms import SymbolicTerm
    with pytest.raises(Parser.Error) as err:
        (SymbolicTerm if parse == "term" else SymbolicAtom).parse(string)
    assert err.value.parsed_string == string
    assert 1 <= err.value.begin <= err.value.end <= len(string) + 1
    assert string in err.value.llm_message


def test_parser_error_hides_the_clingo_runtime_error():
    with pytest.raises(Parser.Error) as err:
        Parser.parse_program("a :- b(.")
    assert err.value.__cause__ is None and err.value.__suppress_context__


def test_atom_with_trailing_comment_is_a_parsing_error():
    from dumbo_asp.primitives.atoms import SymbolicAtom
    with pytest.raises(Parser.Error):
        SymbolicAtom.parse("a %")
