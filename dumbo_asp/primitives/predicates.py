import dataclasses
import functools
from dataclasses import InitVar
from functools import lru_cache

import clingo
import clingo.ast
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.utils import typechecked


@functools.total_ordering
@typechecked
@dataclasses.dataclass(frozen=True)
class Predicate:
    """A predicate, given by its name and possibly its arity (`None` for any arity, as `p` instead of `p/2`)."""
    name: str
    arity: int | None

    key: InitVar[PrivateKey]
    __key = PrivateKey()

    MAX_ARITY = 999

    def __post_init__(self, key: PrivateKey):
        self.__key.validate(key)

    @staticmethod
    def parse(name: str, arity: int | None = None) -> "Predicate":
        """Parse a predicate given as `name/arity`, or as `name` with the optional `arity`.

        Raise `ValueError` if the name is not a constant (e.g. `P`, `-p` or `"p"`), the arity is not in
        `0..MAX_ARITY`, or the arity is given both in `name` and as argument.
        """
        split = name.split('/', maxsplit=1)
        if len(split) == 2:
            validate("arity not given", arity is None, equals=True, help_msg="The arity is given already in the name")
            validate("arity", split[1].isdigit(), equals=True, help_msg="{message}", message=f"The arity must be a number: {name}")
            name, arity = split[0], int(split[1])

        term = Parser.parse_ground_term(name)
        validate("name", term.type, equals=clingo.SymbolType.Function)
        validate("name", term.arguments, length=0)
        validate("name", term.negative, equals=False)
        if arity is not None:
            validate("arity", arity, min_value=0, max_value=Predicate.MAX_ARITY)
        return Predicate(
            name=term.name,
            arity=arity,
            key=Predicate.__key,
        )

    @staticmethod
    def of(term: clingo.Symbol) -> "Predicate":
        """The predicate (name and arity) of a function symbol; strong negation is ignored."""
        return Predicate(
            name=term.name,
            arity=len(term.arguments),
            key=Predicate.__key,
        )

    def drop_arity(self) -> "Predicate":
        """The same predicate without arity (so it matches predicates with the same name and any arity)."""
        return Predicate(
            name=self.name,
            arity=None,
            key=Predicate.__key,
        )

    def with_arity(self, arity: int) -> "Predicate":
        """The predicate with the same name and the given arity, which must be in `0..MAX_ARITY`."""
        validate("arity", arity, min_value=0, max_value=Predicate.MAX_ARITY)
        return Predicate(
            name=self.name,
            arity=arity,
            key=Predicate.__key,
        )

    def match(self, other: "Predicate") -> bool:
        """Whether the predicates have the same name and, when both have an arity, the same arity."""
        if self.name != other.name:
            return False
        if self.arity is None or other.arity is None:
            return True
        return self.arity == other.arity

    def __lt__(self, other: "Predicate"):
        if self.name < other.name:
            return True
        if self.name > other.name:
            return False

        if self.arity is None:
            return False
        if other.arity is None:
            return True

        return self.arity < other.arity

    @staticmethod
    @lru_cache
    def false() -> "Predicate":
        return Predicate.of(clingo.Function("__false__")).drop_arity()
