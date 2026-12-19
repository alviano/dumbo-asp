import pytest
from clingo.ast import Location, Position

from dumbo_asp.utils import NEW_LINE_SYMBOL, one_line, replace_in_parsed_string


@pytest.mark.parametrize("lines", [
    "a\nb\nc",
    "a\nb\n\n\nc",
    "a\n\nb\n\tc",
])
def test_one_line(lines):
    assert one_line(lines).split(NEW_LINE_SYMBOL) == lines.split('\n')


def test_replace_in_parsed_string():
    rule = """
a | re
place
me :- body.
    """.strip()
    location = Location(begin=Position('<string>', line=1, column=5), end=Position('<string>', line=3, column=3))
    assert replace_in_parsed_string(rule, location, "b") == "a | b :- body."


def test_type_checks_are_active_in_tests():
    import typeguard

    from dumbo_asp.primitives.predicates import Predicate
    with pytest.raises(typeguard.TypeCheckError):
        Predicate.parse(123)


def test_columns_count_bytes():
    rule = 'b :- a("è"), c.'
    location = Location(Position("<string>", 1, 15), Position("<string>", 1, 16))  # c, after a 2-byte character
    assert replace_in_parsed_string(rule, location, "d") == 'b :- a("è"), d.'
