import copy
import dataclasses
from dataclasses import InitVar
from functools import cached_property
from typing import Final

import clingo
import clingo.ast
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp import utils
from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.utils import typechecked


@typechecked
@dataclasses.dataclass(frozen=True)
class SymbolicTerm:
    """A term as it occurs in a rule: a number (possibly negative), string, constant, function, tuple or variable
    (e.g. `f(X,"a")`); arithmetic and intervals are not supported.
    """
    __value: clingo.ast.AST
    __parsed_string: str | None

    key: InitVar[PrivateKey]
    __key = PrivateKey()

    def __post_init__(self, key: PrivateKey):
        self.__key.validate(key)
        object.__setattr__(self, "_SymbolicTerm__value", SymbolicTerm.__negative_number_as_number(self.__value))
        validate("type", self.__value.ast_type, is_in=[clingo.ast.ASTType.SymbolicTerm, clingo.ast.ASTType.Function,
                                                       clingo.ast.ASTType.Variable])

    @staticmethod
    def __negative_number_as_number(value: clingo.ast.AST) -> clingo.ast.AST:
        """The number term for `-n` (which clingo parses as a unary minus applied to `n`), else `value`."""
        if value.ast_type == clingo.ast.ASTType.UnaryOperation and \
                value.operator_type == clingo.ast.UnaryOperator.Minus and \
                value.argument.ast_type == clingo.ast.ASTType.SymbolicTerm and \
                value.argument.symbol.type == clingo.SymbolType.Number:
            return clingo.ast.SymbolicTerm(value.location, clingo.Number(-value.argument.symbol.number))
        return value

    @staticmethod
    def parse(string: str) -> "SymbolicTerm":
        """Parse one term, possibly with variables; `str()` gives back the parsed text.

        Raise `Parser.Error` on syntax errors (columns refer to `string`), and `ValueError` for sequences of terms and
        unsupported terms (e.g. `1,2`, `X+1`, `1..2` or `-X`).
        """
        rule: Final = f":- a({string})."
        try:
            program = Parser.parse_program(rule)
        except Parser.Error as error:
            raise error.drop(first=5, last=2) from None

        validate("one rule", program, length=1,
                 help_msg="{message}", message=f"Unexpected sequence of {len(program)} rules in {utils.one_line(string)}")
        validate("one atom", program[0].body, length=1,
                 help_msg="{message}", message=f"Unexpected conjunction of {len(program[0].body)} atoms in {utils.one_line(string)}")
        atom = program[0].body[0].atom.symbol
        validate("arity", atom.arguments, length=1,
                 help_msg="{message}", message=f"Unexpected sequence of {len(atom.arguments)} terms in {utils.one_line(string)}")
        return SymbolicTerm(atom.arguments[0], utils.extract_parsed_string(rule, atom.arguments[0].location),
                            key=SymbolicTerm.__key)

    @staticmethod
    def of(value: clingo.ast.AST) -> "SymbolicTerm":
        """The term of an AST node, as `SymbolicTerm.parse(str(value))` but without parsing the string again."""
        return SymbolicTerm(value, str(value), key=SymbolicTerm.__key)

    @staticmethod
    def of_int(value: int) -> "SymbolicTerm":
        """The number term `value`."""
        return SymbolicTerm.parse(str(value))

    @staticmethod
    def of_string(value: str) -> "SymbolicTerm":
        """The string term with content `value` (quotes, backslashes and newlines are escaped)."""
        return SymbolicTerm.parse(str(clingo.String(value)))

    def __str__(self):
        return self.__parsed_string or str(self.__value)

    def is_int(self) -> bool:
        """Whether the term is a number."""
        return self.__value.ast_type == clingo.ast.ASTType.SymbolicTerm and \
            self.__value.symbol.type == clingo.SymbolType.Number

    def is_string(self) -> bool:
        """Whether the term is a string."""
        return self.__value.ast_type == clingo.ast.ASTType.SymbolicTerm and \
            self.__value.symbol.type == clingo.SymbolType.String

    def is_function(self) -> bool:
        """Whether the term is a function, a constant or a tuple (possibly with variables in its arguments)."""
        return self.__value.ast_type == clingo.ast.ASTType.Function or \
            self.__value.ast_type == clingo.ast.ASTType.SymbolicTerm and \
            self.__value.symbol.type == clingo.SymbolType.Function

    def is_variable(self) -> bool:
        """Whether the term is a variable (including the anonymous variable `_`)."""
        return self.__value.ast_type == clingo.ast.ASTType.Variable

    def int_value(self) -> int:
        """The value of a number term; raise `ValueError` for other terms."""
        validate("number term", self.is_int(), equals=True, help_msg="{message}", message=f"Not a number: {self}")
        return self.__value.symbol.number

    def string_value(self) -> str:
        """The content of a string term, with escape sequences resolved; raise `ValueError` for other terms."""
        validate("string term", self.is_string(), equals=True, help_msg="{message}", message=f"Not a string: {self}")
        return self.__value.symbol.string

    @property
    def function_name(self) -> str:
        """The name of a function or constant term (empty for tuples); raise `ValueError` for other terms."""
        validate("function term", self.is_function(), equals=True, help_msg="{message}", message=f"Not a function: {self}")
        return self.__value.name if self.__value.ast_type == clingo.ast.ASTType.Function else self.__value.symbol.name

    @property
    def function_arity(self) -> int:
        """The number of arguments of a function or tuple term (0 for constants); raise `ValueError` for other
        terms."""
        validate("function term", self.is_function(), equals=True, help_msg="{message}", message=f"Not a function: {self}")
        return len(self.__value.arguments if self.__value.ast_type == clingo.ast.ASTType.Function else
                   self.__value.symbol.arguments)

    @cached_property
    def arguments(self) -> tuple["SymbolicTerm", ...]:
        return tuple(SymbolicTerm.of(argument) for argument in self.__value.arguments) \
            if "arguments" in self.__value.keys() else ()

    def make_copy_of_value(self) -> clingo.ast.AST:
        """A deep copy of the underlying `clingo.ast` node, which can be modified freely."""
        return copy.deepcopy(self.__value)

    def match(self, pattern: "SymbolicTerm") -> bool:
        """Whether the term matches `pattern`: a variable on either side matches any term, functions match functions
        with the same name and arity whose arguments match, and other terms must be equal.
        """
        if pattern.is_variable() or self.is_variable():
            return True
        if pattern.is_function():
            return self.is_function() and pattern.function_name == self.function_name and \
                pattern.function_arity == self.function_arity and \
                all(argument.match(pattern.arguments[index]) for index, argument in enumerate(self.arguments))
        return pattern == self

