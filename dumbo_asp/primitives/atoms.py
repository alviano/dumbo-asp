import copy
import dataclasses
import functools
from dataclasses import InitVar
from functools import cached_property, lru_cache
from typing import Final

import clingo
import clingo.ast
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp import utils
from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.terms import SymbolicTerm
from dumbo_asp.utils import typechecked


def _function_parts(term: clingo.ast.AST) -> tuple[str, list[clingo.ast.AST]] | None:
    """Name and arguments of a function term (possibly ground, as a symbol), or None for other terms."""
    if term.ast_type == clingo.ast.ASTType.Function:
        return term.name, list(term.arguments)
    if term.ast_type == clingo.ast.ASTType.SymbolicTerm and term.symbol.type == clingo.SymbolType.Function and \
            term.symbol.positive:
        return term.symbol.name, [clingo.ast.SymbolicTerm(term.location, argument) for argument in term.symbol.arguments]
    return None


def _terms_match(term: clingo.ast.AST, pattern: clingo.ast.AST) -> bool:
    """Whether the term matches the pattern, as in `SymbolicTerm.match`, for any term (also with arithmetic, pools
    or intervals, which must be equal as text)."""
    if term.ast_type == clingo.ast.ASTType.Variable or pattern.ast_type == clingo.ast.ASTType.Variable:
        return True
    term_parts, pattern_parts = _function_parts(term), _function_parts(pattern)
    if term_parts is not None and pattern_parts is not None:
        return term_parts[0] == pattern_parts[0] and len(term_parts[1]) == len(pattern_parts[1]) and \
            all(_terms_match(argument, pattern_parts[1][index]) for index, argument in enumerate(term_parts[1]))
    return str(term) == str(pattern)


@functools.total_ordering
@typechecked
@dataclasses.dataclass(frozen=True)
class GroundAtom:
    """A ground atom wrapping a `clingo.Symbol` of type function, possibly strongly negated (e.g. `p(1,"a")`, `-p`)."""
    value: clingo.Symbol

    def __post_init__(self):
        validate("atom format", self.value.type, equals=clingo.SymbolType.Function,
                 help_msg="An atom must have a predicate name")

    @staticmethod
    def parse(string: str) -> "GroundAtom":
        """Parse a ground atom with `clingo.parse_term`, so arithmetic is evaluated (e.g. `p(1+1)` gives `p(2)`).

        Raise `Parser.Error` on syntax errors, and `ValueError` if the term is not a function (e.g. `1` or `"a"`).
        """
        return GroundAtom(Parser.parse_ground_term(string))

    @cached_property
    def predicate(self) -> Predicate:
        return Predicate.of(self.value)

    @property
    def predicate_name(self) -> str:
        """The name of the predicate of the atom (without the `-` of strong negation)."""
        return self.predicate.name

    @property
    def predicate_arity(self) -> int:
        """The number of arguments of the atom."""
        arity = self.predicate.arity
        assert arity is not None  # the predicate of an atom has an arity
        return arity

    @cached_property
    def arguments(self) -> tuple[clingo.Symbol, ...]:
        return tuple(self.value.arguments)

    @property
    def strongly_negated(self) -> bool:
        """Whether the atom is strongly negated, as `-p(1)`."""
        return self.value.negative

    def __str__(self):
        return str(self.value)

    def __lt__(self, other: "GroundAtom"):
        if self.predicate < other.predicate:
            return True
        if self.predicate == other.predicate:
            for index, argument in enumerate(self.arguments):
                other_argument = other.arguments[index]
                if argument.type < other_argument.type:
                    return True
                if argument.type > other_argument.type:
                    return False
                if argument.type == clingo.SymbolType.Number:
                    if argument < other_argument:
                        return True
                    if argument > other_argument:
                        return False
                else:
                    s1, s2 = str(argument), str(other_argument)
                    if s1 < s2:
                        return True
                    if s1 > s2:
                        return False
            # same predicate and arguments: p(...) comes before -p(...)
            return not self.value.negative and other.value.negative
        return False


@typechecked
@dataclasses.dataclass(frozen=True)
class SymbolicAtom:
    """A positive atom as it occurs in a rule, possibly with variables and strongly negated (e.g. `p(X,1)` or
    `-p(X)`), or `#false`."""
    __value: clingo.ast.AST
    __parsed_string: str | None

    key: InitVar[PrivateKey]
    __key = PrivateKey()

    def __post_init__(self, key: PrivateKey):
        self.__key.validate(key)
        validate("type", self.__value.ast_type,
                 is_in=[clingo.ast.ASTType.SymbolicAtom, clingo.ast.ASTType.Function,
                        clingo.ast.ASTType.BooleanConstant, clingo.ast.ASTType.UnaryOperation])
        if self.__value.ast_type == clingo.ast.ASTType.UnaryOperation:
            validate("strong negation", self.__value.operator_type == clingo.ast.UnaryOperator.Minus and
                     self.__value.argument.ast_type == clingo.ast.ASTType.Function, equals=True,
                     help_msg="{message}", message=f"Not an atom: {self}")

    @property
    def __function(self) -> clingo.ast.AST:
        """The function node of the atom (without strong negation)."""
        if self.__value.ast_type == clingo.ast.ASTType.UnaryOperation:
            return self.__value.argument
        return self.__value

    @staticmethod
    @lru_cache
    def of_false() -> "SymbolicAtom":
        return SymbolicAtom.parse("#false")

    @staticmethod
    def of_ground_atom(atom: GroundAtom) -> "SymbolicAtom":
        """The symbolic atom of a ground atom."""
        return SymbolicAtom.parse(str(atom))

    @staticmethod
    def parse(string: str) -> "SymbolicAtom":
        """Parse one atom, possibly with variables and strongly negated, or `#false`; `str()` gives back the parsed
        text.

        Raise `Parser.Error` on syntax errors (columns refer to `string`), and `ValueError` for conjunctions,
        default-negated literals, comparisons, aggregates and `#true`.
        """
        rule: Final = f":- {string}."
        try:
            program = Parser.parse_program(rule)
        except Parser.Error as error:
            raise error.drop(first=3, last=1) from None

        validate("one rule", program, length=1,
                 help_msg="{message}", message=f"Unexpected sequence of {len(program)} rules in {utils.one_line(string)}")
        validate("one atom", program[0].body, length=1,
                 help_msg="{message}", message=f"Unexpected conjunction of {len(program[0].body)} atoms in {utils.one_line(string)}")
        literal = program[0].body[0]
        validate("positive", literal.sign, equals=clingo.ast.Sign.NoSign,
                 help_msg="{message}", message=f"Unexpected default negation in {utils.one_line(string)}")
        validate("atom", literal.ast_type == clingo.ast.ASTType.Literal and
                 literal.atom.ast_type in [clingo.ast.ASTType.SymbolicAtom, clingo.ast.ASTType.BooleanConstant],
                 equals=True, help_msg="{message}", message=f"Not an atom: {utils.one_line(string)}")
        if "value" in literal.atom.keys():
            validate("#false", literal.atom.value, equals=0)
            atom = SymbolicAtom.parse("foo").__value.update(name="#false")
        else:
            atom = literal.atom.symbol
        return SymbolicAtom(atom, utils.extract_parsed_string(rule, literal.location), key=SymbolicAtom.__key)

    @staticmethod
    def of(value: clingo.ast.AST) -> "SymbolicAtom":
        """The atom of a `clingo.ast` function node, possibly strongly negated (not copied), printed as clingo prints
        it."""
        validate("value", value.ast_type, is_in=[
            clingo.ast.ASTType.Function, clingo.ast.ASTType.UnaryOperation,
        ])
        return SymbolicAtom(value, None, key=SymbolicAtom.__key)

    def __str__(self):
        return self.__parsed_string or str(self.__value)

    def make_copy_of_value(self) -> clingo.ast.AST:
        """A deep copy of the underlying `clingo.ast` node, which can be modified freely."""
        return copy.deepcopy(self.__value)

    @cached_property
    def predicate(self) -> Predicate:
        if self.__function.name == '#false':
            return Predicate.of(clingo.Function('#false'))
        return Predicate.parse(self.__function.name, len(self.__function.arguments))

    @property
    def predicate_name(self) -> str:
        """The name of the predicate of the atom (without the `-` of strong negation), or `#false` for `#false`."""
        return self.predicate.name

    @property
    def predicate_arity(self) -> int:
        """The number of arguments of the atom."""
        arity = self.predicate.arity
        assert arity is not None  # the predicate of an atom has an arity
        return arity

    @cached_property
    def arguments(self) -> tuple[SymbolicTerm, ...]:
        return tuple(SymbolicTerm.of(argument) for argument in self.__function.arguments)

    @property
    def strongly_negated(self) -> bool:
        """Whether the atom is strongly negated, as `-p(X)`."""
        return self.__value.ast_type == clingo.ast.ASTType.UnaryOperation

    def match(self, *pattern: "SymbolicAtom") -> bool:
        """Whether the atom matches some pattern: same predicate and strong negation, and arguments matching by
        `SymbolicTerm.match`."""
        for a_pattern in pattern:
            if self.predicate == a_pattern.predicate and self.strongly_negated == a_pattern.strongly_negated and \
                    all(_terms_match(argument, a_pattern.__function.arguments[index])
                        for index, argument in enumerate(self.__function.arguments)):
                return True
        return False
