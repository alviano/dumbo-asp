import pytest

from dumbo_asp.primitives.terms import SymbolicTerm


def test_symbolic_term_parse():
    assert str(SymbolicTerm.parse("1")) == "1"


def test_symbolic_term_string():
    term = SymbolicTerm.parse('"foo"')
    assert term.is_string()
    assert str(term) == '"foo"'


def test_symbolic_term_function():
    term = SymbolicTerm.parse("foo(bar)")
    assert term.is_function()
    assert term.function_name == "foo"
    assert term.function_arity == 1


def test_symbolic_term_int():
    term = SymbolicTerm.parse("123")
    assert term.is_int()
    assert term.int_value() == 123


@pytest.mark.parametrize("value", [-3, 0, 42])
def test_of_int_also_negative(value):
    term = SymbolicTerm.of_int(value)
    assert term.is_int() and term.int_value() == value and str(term) == str(value)


def test_parse_negative_number():
    assert SymbolicTerm.parse("-12").int_value() == -12
    with pytest.raises(ValueError):
        SymbolicTerm.parse("-X")


@pytest.mark.parametrize("value", ['a"b', 'back\\slash', 'new\nline', ''])
def test_of_string_escapes(value):
    term = SymbolicTerm.of_string(value)
    assert term.is_string() and term.string_value() == value


@pytest.mark.parametrize("term, accessor", [
    ("X", "int_value"), ("f(1)", "int_value"), ("1", "string_value"), ("1", "function_name"),
    ('"s"', "function_arity"), ("X", "function_name"),
])
def test_accessors_reject_other_kinds_of_terms(term, accessor):
    with pytest.raises(ValueError):
        value = getattr(SymbolicTerm.parse(term), accessor)
        if callable(value):
            value()
