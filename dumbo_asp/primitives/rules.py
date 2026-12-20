import base64
import dataclasses
import re
from collections.abc import Iterable
from dataclasses import InitVar
from functools import cached_property
from typing import Final

import clingo
import clingo.ast
from clingo.ast import ComparisonOperator, Location, Position
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp import utils
from dumbo_asp.primitives.atoms import GroundAtom, SymbolicAtom
from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.terms import SymbolicTerm
from dumbo_asp.utils import extract_parsed_string, typechecked

ANONYMOUS_VARIABLE_PREFIX: Final = "AnonVar_2837c0c3_fe3d_4b61_95f8_7c756a83c5dd"
SUBSTITUTE_VARIABLE_PREFIX: Final = "§2837c0c3"
SUBSTITUTE_VARIABLE_SUFFIX: Final = "§§2837c0c3"
STATEMENT_TYPES: Final = tuple(ast_type for ast_type in clingo.ast.ASTType if ast_type.name in (
    "Rule", "Minimize", "Definition", "ShowSignature", "ShowTerm", "ProjectAtom", "ProjectSignature", "Defined",
    "External", "Edge", "Heuristic", "Script", "Program", "TheoryDefinition",
))


def _is_strongly_negated_atom(node: clingo.ast.AST) -> bool:
    """Whether the AST node is a strongly negated atom, as `-p(X)`."""
    return node.ast_type == clingo.ast.ASTType.UnaryOperation and \
        node.operator_type == clingo.ast.UnaryOperator.Minus and node.argument.ast_type == clingo.ast.ASTType.Function


def _theory_operand_name(node: clingo.ast.AST) -> tuple[str, int] | None:
    """The name and arity of a theory term that can be a theory variable: a (theory) function or a constant."""
    if node.ast_type == clingo.ast.ASTType.TheoryFunction:
        return (node.name, len(node.arguments)) if re.fullmatch(r"_*[a-z][\w']*", node.name) else None
    if node.ast_type == clingo.ast.ASTType.SymbolicTerm and node.symbol.type == clingo.SymbolType.Function and \
            node.symbol.name:
        return node.symbol.name, len(node.symbol.arguments)
    if node.ast_type == clingo.ast.ASTType.Function and node.name:
        return node.name, len(node.arguments)
    return None


def _map_theory_operands(node: clingo.ast.AST, function) -> clingo.ast.AST:
    """The theory term with each operand (the outermost terms between operators, in sequences) mapped by
    `function`; the arguments of an operand are not operands."""
    if node.ast_type == clingo.ast.ASTType.TheoryUnparsedTerm:
        return node.update(elements=[element.update(term=_map_theory_operands(element.term, function))
                                     for element in node.elements])
    if node.ast_type == clingo.ast.ASTType.TheorySequence:
        return node.update(terms=[_map_theory_operands(term, function) for term in node.terms])
    return function(node)


def _map_theory_atom_operands(node: clingo.ast.AST, function) -> clingo.ast.AST:
    """The statement with the operands of the terms of its theory atoms (elements and guards, not conditions)
    mapped by `function`."""
    class Transformer(clingo.ast.Transformer):
        def visit_TheoryAtom(self, atom):
            elements = [element.update(terms=[_map_theory_operands(term, function) for term in element.terms])
                        for element in atom.elements]
            guard = atom.guard.update(term=_map_theory_operands(atom.guard.term, function)) \
                if atom.guard is not None else None
            return atom.update(elements=elements, guard=guard)

    return Transformer().visit(node)


def _has_variables(node: clingo.ast.AST) -> bool:
    """Whether the AST node contains variables."""
    found = False

    class Visitor(clingo.ast.Transformer):
        def visit_Variable(self, variable):
            nonlocal found
            found = True
            return variable

    Visitor().visit(node)
    return found


@typechecked
@dataclasses.dataclass(frozen=True)
class SymbolicRule:
    """A statement of an ASP program: a rule, a weak constraint or a directive, possibly disabled (commented out).

    Build one with `SymbolicRule.parse` or `SymbolicRule.of`. The parsed string is kept, so that the transformations
    of the rule preserve its layout and comments where possible.
    """
    __value: clingo.ast.AST
    __parsed_string: str | None
    disabled: bool

    key: InitVar[PrivateKey]
    __key = PrivateKey()

    def __post_init__(self, key: PrivateKey):
        self.__key.validate(key)
        validate("type", self.__value.ast_type, is_in=STATEMENT_TYPES)

    @staticmethod
    def parse(string: str, disabled: bool = False) -> "SymbolicRule":
        """Parse one statement: a rule, a weak constraint or a directive.

        A `#minimize`/`#maximize` with several elements is several statements: use `SymbolicProgram.parse`.
        """
        program = Parser.parse_program(string)
        validate("one rule", program, length=1,
                 help_msg="{message}", message=f"Unexpected sequence of {len(program)} statements in {utils.one_line(string)}")
        if program[0].ast_type != clingo.ast.ASTType.Rule:
            return SymbolicRule.of(program[0], disabled)
        return SymbolicRule(program[0], string, disabled=disabled, key=SymbolicRule.__key)

    @staticmethod
    def of(value: clingo.ast.AST, disabled: bool = False) -> "SymbolicRule":
        """Wrap a clingo AST statement; the string representation is the one of clingo (the original layout is lost)."""
        validate("value", value.ast_type, is_in=STATEMENT_TYPES)
        return SymbolicRule(value, None, disabled=disabled, key=SymbolicRule.__key)

    @property
    def ast_type(self) -> clingo.ast.ASTType:
        """The clingo AST type of the statement (`Rule`, `Minimize`, `ShowSignature`, ...)."""
        return self.__value.ast_type

    @property
    def is_rule(self) -> bool:
        """True for rules (normal, choice, disjunctive, constraints), false for weak constraints and directives."""
        return self.__value.ast_type == clingo.ast.ASTType.Rule

    @property
    def is_weak_constraint(self) -> bool:
        """True for weak constraints, also from `#minimize` and `#maximize` (one statement per element)."""
        return self.__value.ast_type == clingo.ast.ASTType.Minimize

    def __require_rule(self, what: str) -> None:
        if not self.is_rule:
            raise ValueError(f"{what} is defined for rules only, not for {self.__value.ast_type.name}: {self}")

    def __require_body(self, what: str) -> None:
        if not self.is_rule and not self.is_weak_constraint:
            raise ValueError(f"{what} is defined for rules and weak constraints only, "
                             f"not for {self.__value.ast_type.name}: {self}")

    def __str__(self):
        res = self.__parsed_string or str(self.__value)
        if not self.disabled:
            return res
        if '%' not in res:
            return f"%* {res} *%"
        # a block comment would be closed (or broken) by a `%` in the text: comment each line instead
        return '\n'.join(f"% {line}" for line in res.split('\n'))

    def transform(self, transformer: clingo.ast.Transformer) -> None:
        """Visit the statement with `transformer`; the result of the visit is discarded, and the rule is unchanged."""
        transformer(self.__value)

    @property
    def is_fact(self) -> bool:
        """True for rules with empty body and one atom as head, possibly strongly negated (`a.`, `-a.`, and `#false.`
        included); false for pools, as `a(1;2).`, which are several facts."""
        if not self.is_rule or len(self.__value.body) != 0:
            return False
        if self.is_normal_rule:
            return True
        head = self.__value.head
        return head.ast_type == clingo.ast.ASTType.Literal and head.sign == clingo.ast.Sign.NoSign and \
            head.atom.ast_type == clingo.ast.ASTType.SymbolicAtom and _is_strongly_negated_atom(head.atom.symbol)

    @property
    def is_normal_rule(self) -> bool:
        """True for rules whose head is a plain atom (no pool, no classical negation) or #false."""
        if not self.is_rule:
            return False
        head = self.__value.head
        if head.ast_type != clingo.ast.ASTType.Literal or head.sign != clingo.ast.Sign.NoSign:
            return False
        if head.atom.ast_type == clingo.ast.ASTType.BooleanConstant:
            return head.atom.value == 0
        return head.atom.ast_type == clingo.ast.ASTType.SymbolicAtom and \
            head.atom.symbol.ast_type == clingo.ast.ASTType.Function

    @property
    def is_choice_rule(self) -> bool:
        """True for rules whose head is a choice, as `{a; b} = 1 :- c.`."""
        return self.is_rule and self.__value.head.ast_type == clingo.ast.ASTType.Aggregate

    @property
    def is_disjunctive_rule(self) -> bool:
        """True for rules whose head is a disjunction, as `a | b :- c.`."""
        return self.is_rule and self.__value.head.ast_type == clingo.ast.ASTType.Disjunction

    @property
    def is_constraint(self) -> bool:
        """True for rules with head `#false`, as `:- a, not b.`."""
        return self.is_normal_rule and self.head_atom == SymbolicAtom.of_false()

    @cached_property
    def head_atom(self) -> SymbolicAtom:
        self.__require_rule("head_atom")
        validate("head", self.__value.head.ast_type == clingo.ast.ASTType.Literal and
                 self.__value.head.atom.ast_type in [clingo.ast.ASTType.SymbolicAtom, clingo.ast.ASTType.BooleanConstant],
                 equals=True, help_msg="{message}", message=f"The head is not an atom: {self}")
        if ("atom" in self.__value.head.keys()) and ("value" in self.__value.head.atom.keys()):
            validate("#false", self.__value.head.atom.value, equals=0)
            return SymbolicAtom.of_false()
        return SymbolicAtom.of(self.__value.head.atom.symbol)

    @property
    def head_elements(self) -> tuple[str, ...]:
        """The elements of the head, as strings, in order of appearance.

        They are the atoms of normal and disjunctive heads (pools are expanded; strongly negated atoms keep their
        `-`), and the elements of choices (with their conditions, as `a(X): b(X)`). The head `#false` has no elements.
        Raise `ValueError` if the statement is not a rule.
        """
        self.__require_rule("head_elements")
        res = []

        class Transformer(clingo.ast.Transformer):
            def visit_ConditionalLiteral(self, node):
                res.append(str(node))
                return node

            def visit_Function(self, node):
                res.append(str(node))
                return node

            def visit_UnaryOperation(self, node):
                if _is_strongly_negated_atom(node):
                    res.append(str(node))
                    return node
                if node.operator_type == clingo.ast.UnaryOperator.Minus and \
                        node.argument.ast_type == clingo.ast.ASTType.Pool:  # -a(1;2) is -a(1) and -a(2)
                    res.extend(f"-{argument}" for argument in node.argument.arguments)
                    return node
                return node.update(**self.visit_children(node))

        Transformer().visit(self.__value.head)
        return tuple(res)

    @staticmethod
    def __compute_choice_bounds(choice):
        left = "0"
        right = "unbounded"
        if choice.left_guard is not None:
            validate("left guard", choice.left_guard.comparison != ComparisonOperator.NotEqual, equals=True)
            if choice.left_guard.comparison == ComparisonOperator.LessThan:
                left = f"{choice.left_guard.term} + 1"
            elif choice.left_guard.comparison == ComparisonOperator.LessEqual:
                left = f"{choice.left_guard.term}"
            elif choice.left_guard.comparison == ComparisonOperator.GreaterThan:
                right = f"{choice.left_guard.term} - 1"
            elif choice.left_guard.comparison == ComparisonOperator.GreaterEqual:
                right = f"{choice.left_guard.term}"
            elif choice.left_guard.comparison == ComparisonOperator.Equal:
                left = f"{choice.left_guard.term}"
                right = f"{choice.left_guard.term}"
            else:
                raise ValueError("Choice with != are not supported.")
        if choice.right_guard is not None:
            validate("right guard", choice.right_guard.comparison, is_in=[ComparisonOperator.LessThan,
                                                                          ComparisonOperator.LessEqual])
            if choice.right_guard.comparison == ComparisonOperator.LessThan:
                right = f"{choice.right_guard.term} + 1"
            elif choice.right_guard.comparison == ComparisonOperator.LessEqual:
                right = f"{choice.right_guard.term}"
        return left, right

    @property
    def choice_lower_bound(self) -> str:
        """The lower bound of the choice in the head, as a string (as `"1"` or `"N + 1"`); `"0"` if missing."""
        validate("choice rule", self.is_choice_rule, equals=True)
        return self.__compute_choice_bounds(self.__value.head)[0]

    @property
    def choice_upper_bound(self) -> str:
        """The upper bound of the choice in the head, as a string (as `"3"` or `"N - 1"`); `"unbounded"` if missing."""
        validate("choice rule", self.is_choice_rule, equals=True)
        return self.__compute_choice_bounds(self.__value.head)[1]

    @property
    def positive_body(self) -> tuple[SymbolicAtom, ...]:
        """The positive literals of the body, as atoms; same as `positive_body_literals`."""
        return self.positive_body_literals

    @property
    def positive_body_literals(self) -> tuple[SymbolicAtom, ...]:
        """The positive literals of the body, as atoms, possibly strongly negated; comparisons, aggregates and
        conditional literals are skipped. Raise `ValueError` if the statement is not a rule.
        """
        self.__require_rule("positive_body_literals")
        return tuple(SymbolicAtom.of(literal.atom.symbol)
                     for literal in self.__value.body
                     if literal.sign == clingo.ast.Sign.NoSign and "symbol" in literal.atom.keys())

    @property
    def negative_body_literals(self) -> tuple[SymbolicAtom, ...]:
        """The atoms of the negative literals (`not a`) of the body, possibly strongly negated.

        Double negation, comparisons, aggregates and conditional literals are skipped. Raise `ValueError` if the
        statement is not a rule.
        """
        self.__require_rule("negative_body_literals")
        return tuple(SymbolicAtom.of(literal.atom.symbol)
                     for literal in self.__value.body
                     if literal.sign == clingo.ast.Sign.Negation and "symbol" in literal.atom.keys())

    def serialize(self, *, base64_encode: bool = True) -> tuple[GroundAtom, ...]:
        """Serialize the rule as ground atoms; see `serialize_as_strings`."""
        return tuple(GroundAtom.parse(atom) for atom in self.serialize_as_strings(base64_encode=base64_encode))

    def serialize_as_strings(self, *, base64_encode: bool = True) -> list[str]:
        """Serialize the rule as strings of atoms `rule/1`, `head/2`, `choice/3`, `pos_body/2` and `neg_body/2`.

        The first argument of each atom is the rule, and the second one is an atom of the head or of the body;
        strings are encoded in base64 if `base64_encode` is true, and quoted otherwise. Choices also give their lower
        and upper bounds (see `choice_lower_bound`). Ground comparisons that hold (as `1 < 2`) are dropped from the
        positive body, and those that do not hold are dropped from the negative body. Raise `ValueError` on
        directives, weak constraints, conditional heads, double negation, aggregates and conditional literals in the
        body.
        """
        def b64(s):
            return f'"{base64.b64encode(str(s).encode()).decode()}"' if base64_encode else \
                str(clingo.String(str(s)))
        self.__require_rule("serialize")
        rule = b64(self)
        res = [f'rule({rule})']
        if self.is_normal_rule:
            if not self.is_constraint:
                res.append(f"head({rule}, {b64(self.head_atom)})")
        elif self.is_choice_rule:
            lb, ub = self.__compute_choice_bounds(self.__value.head)
            res.append(f"choice({rule}, {lb}, {ub})")
            for atom in self.__value.head.elements:
                if atom.condition:
                    raise ValueError(f"Serialization of conditional heads is not supported: {self}")
                res.append(f"head({rule}, {b64(atom)})")
        elif self.is_disjunctive_rule:
            for atom in self.__value.head.elements:
                if atom.condition:
                    raise ValueError(f"Serialization of conditional heads is not supported: {self}")
                res.append(f"head({rule}, {b64(atom)})")
        else:
            raise ValueError(f"Serialization is not supported for this kind of rule: {self}")
        for literal in self.__value.body:
            if "atom" not in literal.keys():
                raise ValueError(f"Serialization of this body element is not supported: {literal}")
            if literal.sign == clingo.ast.Sign.NoSign:
                predicate = "pos_body"
            elif literal.sign == clingo.ast.Sign.Negation:
                predicate = "neg_body"
            else:
                raise ValueError(f"Serialization of double negation is not supported: {literal}")

            if literal.atom.ast_type == clingo.ast.ASTType.Comparison and not _has_variables(literal.atom):
                if Model.empty().compute_substitutions(
                    arguments="",
                    number_of_arguments=0,
                    conjunctive_query=str(literal.atom)
                ):
                    if predicate == "pos_body":
                        continue
                else:
                    if predicate == "neg_body":
                        continue
            res.append(f'{predicate}({rule}, {b64(literal.atom)})')
        return res

    @cached_property
    def head_variables(self) -> tuple[str, ...]:
        res = set()

        class Transformer(clingo.ast.Transformer):
            def visit_Variable(self, node):
                res.add(str(node))
                return node

        self.__require_rule("head_variables")
        Transformer().visit(self.__value.head)
        return tuple(sorted(res))

    @cached_property
    def body_variables(self) -> tuple[str, ...]:
        res = set()

        class Transformer(clingo.ast.Transformer):
            def visit_Variable(self, node):
                res.add(str(node))
                return node

        self.__require_body("variables")
        Transformer().visit_sequence(self.__value.body)
        return tuple(sorted(res))

    @cached_property
    def global_safe_variables(self) -> tuple[str, ...]:
        res = set()

        class Transformer(clingo.ast.Transformer):
            def visit_Literal(self, node):
                if node.sign == clingo.ast.Sign.NoSign:
                    self.visit_children(node)

            def visit_ConditionalLiteral(self, node):
                # a conditional literal cannot bound new variables
                # (this is not the case for "existential" variables, which are not covered at the moment)
                pass

            def visit_BodyAggregate(self, node):
                for guard in [node.left_guard, node.right_guard]:
                    if guard is not None and guard.comparison == clingo.ast.ComparisonOperator.Equal:
                        self.visit(guard.term)

            def visit_Variable(self, node):
                if node.name != '_':
                    res.add(node.name)
                return node

        self.__require_body("variables")
        Transformer().visit_sequence(self.__value.body)
        return tuple(sorted(res))

    @cached_property
    def with_named_anonymous_variables(self) -> "SymbolicRule":
        string = self.__parsed_string or str(self.__value)

        class Transformer(clingo.ast.Transformer):
            def __init__(self):
                super().__init__()
                self.locations: list[clingo.ast.Location] = []

            def visit_Variable(self, node):
                if node.name == "_":
                    self.locations.append(node.location)
                return node

            # def visit_BodyAggregateElement(self, node):  NOT SUPPORTED AT THE MOMENT
            def visit_ConditionalLiteral(self, node):
                self.visit_children(node)
                return node

        transformer = Transformer()
        transformer.visit(self.__value)
        # numbered in order of appearance, replaced from the last one, so that the locations of the others stay valid
        numbered = sorted(enumerate(transformer.locations, start=1),
                          key=lambda item: (item[1].begin.line, item[1].begin.column), reverse=True)
        res = string
        for counter, location in numbered:
            res = utils.replace_in_parsed_string(res, location, f'{ANONYMOUS_VARIABLE_PREFIX}_{counter}')
        return SymbolicRule.parse(res, self.disabled)


    @cached_property
    def predicates(self) -> tuple[Predicate, ...]:
        """The predicates of the statement, in order of appearance.

        They are the predicates of atoms anywhere (heads, bodies, aggregates, conditional literals, weak constraints,
        #heuristic, #external, #project and #show directives), and of signatures in #show, #project and #defined.
        Terms are not predicates: for example, `f` in `p(f(X))`, `X = f(1)`, `#count{f(X) : p(X)}` or `[1@1,f(X)]`.
        """
        res: dict[tuple[str, int], None] = {}

        def add_symbol(symbol):
            if symbol.ast_type == clingo.ast.ASTType.Function:
                res[(symbol.name, len(symbol.arguments))] = None
            elif symbol.ast_type == clingo.ast.ASTType.Pool:
                for argument in symbol.arguments:
                    add_symbol(argument)
            elif symbol.ast_type == clingo.ast.ASTType.UnaryOperation:  # classical negation
                add_symbol(symbol.argument)

        class Transformer(clingo.ast.Transformer):
            def visit_SymbolicAtom(self, node):
                add_symbol(node.symbol)
                return node

            def visit_ShowSignature(self, node):
                if node.name:
                    res[(node.name, node.arity)] = None
                return node

            def visit_ProjectSignature(self, node):
                res[(node.name, node.arity)] = None
                return node

            def visit_Defined(self, node):
                res[(node.name, node.arity)] = None
                return node

            def visit_TheoryAtom(self, node):
                self.visit_sequence(node.elements)
                return node

        Transformer().visit(self.__value)
        return tuple(Predicate.parse(*pred) for pred in res)

    @cached_property
    def theory_variables(self) -> tuple[Predicate, ...]:
        """The families of theory variables of the statement, in order of appearance: the names and arities of the
        operands of the terms in its theory atoms (as `start/1` in `&diff{ end(T) - start(T) } <= 0`; not numbers,
        strings and variables, nor the arguments of an operand)."""
        res: dict[tuple[str, int], None] = {}

        def add(node):
            name = _theory_operand_name(node)
            if name is not None:
                res[name] = None
            return node

        _map_theory_atom_operands(self.__value, add)
        return tuple(Predicate.parse(*name) for name in res)

    @cached_property
    def __identifiers(self) -> frozenset[str]:
        """The identifiers in the text of the statement (a superset of its predicate names)."""
        return frozenset(re.findall(r"[_a-z][\w']*", str(self.__value)))

    @cached_property
    def has_theory_atoms(self) -> bool:
        """Whether the statement has theory atoms (as `&diff{...} <= 0`)."""
        if "&" not in str(self.__value):  # every theory atom has a `&`
            return False
        found = []

        class Transformer(clingo.ast.Transformer):
            def visit_TheoryAtom(self, atom):
                found.append(True)
                return atom

        Transformer().visit(self.__value)
        return bool(found)

    @cached_property
    def constant_names(self) -> tuple[str, ...]:
        """The names of the constants defined by the statement: by `#const`, or the parameters of `#program`."""
        if self.disabled:
            return ()
        if self.__value.ast_type == clingo.ast.ASTType.Definition:
            return (self.__value.name,)
        if self.__value.ast_type == clingo.ast.ASTType.Program:
            return tuple(parameter.name for parameter in self.__value.parameters)
        return ()

    def apply_theory_variable_renaming(self, mapping: dict[str, str]) -> "SymbolicRule":
        """Rule with the theory variables renamed as in `mapping` (old name, or `name/arity`, to new name): only the
        operands of the terms in theory atoms (see `theory_variables`) are renamed."""
        if not mapping or not self.has_theory_atoms:
            return self

        def rename(node):
            name = _theory_operand_name(node)
            if name is None:
                return node
            new_name = mapping.get(f"{name[0]}/{name[1]}", mapping.get(name[0]))
            if new_name is None:
                return node
            if node.ast_type == clingo.ast.ASTType.SymbolicTerm:
                symbol = node.symbol
                return node.update(symbol=clingo.Function(new_name, symbol.arguments, symbol.positive))
            return node.update(name=new_name)

        return SymbolicRule(_map_theory_atom_operands(self.__value, rename), None, self.disabled, key=self.__key)

    @cached_property
    def head_predicates(self) -> tuple[Predicate, ...]:
        """The predicates the statement can derive, in order of appearance: of the atoms in the head of a rule
        (disjunctions, choices and head aggregates included, but not the conditions of their elements), positive or
        strongly negated. Empty for constraints, weak constraints and directives."""
        res: dict[tuple[str, int], None] = {}

        def add_symbol(symbol):
            if symbol.ast_type == clingo.ast.ASTType.Function:
                res[(symbol.name, len(symbol.arguments))] = None
            elif symbol.ast_type == clingo.ast.ASTType.Pool:
                for argument in symbol.arguments:
                    add_symbol(argument)
            elif symbol.ast_type == clingo.ast.ASTType.UnaryOperation:  # classical negation
                add_symbol(symbol.argument)

        def add_literal(literal):
            if literal.ast_type == clingo.ast.ASTType.Literal and literal.sign == clingo.ast.Sign.NoSign \
                    and literal.atom.ast_type == clingo.ast.ASTType.SymbolicAtom:
                add_symbol(literal.atom.symbol)

        if self.__value.ast_type == clingo.ast.ASTType.Rule:
            head = self.__value.head
            if head.ast_type == clingo.ast.ASTType.Literal:
                add_literal(head)
            elif head.ast_type in (clingo.ast.ASTType.Disjunction, clingo.ast.ASTType.Aggregate):
                for element in head.elements:
                    add_literal(element.literal)
            elif head.ast_type == clingo.ast.ASTType.HeadAggregate:
                for element in head.elements:
                    add_literal(element.condition.literal)
        return tuple(Predicate.parse(*pred) for pred in res)

    def disable(self) -> "SymbolicRule":
        """Rule disabled (commented out): it keeps its structure, but it is printed as `%* ... *%` (or with `%` at the
        beginning of each line, if its text contains `%`)."""
        return SymbolicRule(self.__value, self.__parsed_string, True, key=self.__key)

    def with_extended_body(self, atom: SymbolicAtom, sign: clingo.ast.Sign = clingo.ast.Sign.NoSign) -> "SymbolicRule":
        """Rule with `atom` added at the end of the body, positive or negated according to `sign`.

        Also for weak constraints; comments and layout of the parsed string are preserved for rules.
        """
        literal = f"{atom}" if sign == clingo.ast.Sign.NoSign else \
            f"not {atom}" if sign == clingo.ast.Sign.Negation else \
            f"not not {atom}"
        if self.is_weak_constraint:
            body_literal = Parser.parse_program(f":- {literal}.")[0].body[0]
            return SymbolicRule.of(self.__value.update(body=[*self.__value.body, body_literal]), self.disabled)
        self.__require_rule("with_extended_body")
        # a rule without source text is printed and parsed again, to have the locations in its text
        the_rule = SymbolicRule.parse(str(self.__value)) if self.__parsed_string is None else self
        string = the_rule.__parsed_string
        assert string is not None
        line = the_rule.__value.location.end.line
        column = the_rule.__value.location.end.column - 1  # before the final dot
        new_rule = utils.insert_in_parsed_string(
            f"; {literal}" if len(self.__value.body) > 0 else f" :- {literal}", string, line, column
        )
        return self.parse(new_rule, self.disabled)

    def with_chopped_body(self, *,
                          with_backward_search=False, backward_search_symbols=(';', ',', ' :-', ':-')) -> "SymbolicRule":
        """Rule without the last literal of the body (that must be nonempty).

        The text between the last two literals of the body (or between head and body) is removed as well, unless
        `with_backward_search` is true: in this case, it is cut at the last of the `backward_search_symbols` (and
        `ValueError` is raised if none is found).
        """
        self.__require_rule("with_chopped_body")
        validate("body", self.__value.body, min_len=1, help_msg="Cannot chop on empty body")
        the_rule = SymbolicRule.parse(str(self.__value)) if self.__parsed_string is None else self
        string = the_rule.__parsed_string
        body = the_rule.__value.body
        if len(body) == 1:
            begin = the_rule.__value.head.location.end
            if begin.line > body[-1].location.begin.line or \
                    (begin.line == body[-1].location.begin.line and begin.column > body[-1].location.begin.column):
                # the implicit #false of `:- b.`, whose location covers the whole rule: the result is `#false.`
                rule_location = the_rule.__value.location
                end = Position(rule_location.end.filename, rule_location.end.line, rule_location.end.column - 1)
                new_rule = utils.replace_in_parsed_string(string, Location(rule_location.begin, end), "#false")
                return self.parse(new_rule, self.disabled)
        else:
            begin = body[-2].location.end
        location = clingo.ast.Location(begin, body[-1].location.end)

        def backward_search():
            res = extract_parsed_string(string, clingo.ast.Location(begin, body[-1].location.begin))
            while True:
                for symbol in backward_search_symbols:
                    if res.endswith(symbol):
                        return res[:-len(symbol)]
                validate("backward search", res, min_len=1,
                         help_msg="Backward search failure! Specify a different symbol")
                res = res[:-1]

        new_rule = utils.replace_in_parsed_string(string, location, backward_search() if with_backward_search else "")
        return self.parse(new_rule, self.disabled)

    def body_as_string(self, *, separator: str = "; ", drop_negative_literals: bool = False) -> str:
        """The literals of the body, joined by `separator`; negated ones are dropped if `drop_negative_literals`."""
        self.__require_rule("body_as_string")
        return separator.join(
            str(x) for x in self.__value.body
            if not drop_negative_literals or (
                x.literal.sign if x.ast_type == clingo.ast.ASTType.ConditionalLiteral else
                x.sign
            ) == clingo.ast.Sign.NoSign
        )

    def apply_variable_substitution(self, **kwargs: SymbolicTerm) -> "SymbolicRule":
        """Rule with variables replaced by terms, as in `apply_variable_substitution(X=SymbolicTerm.of_int(1))`."""
        class Transformer(clingo.ast.Transformer):
            def visit_Variable(self, node):
                if str(node) not in kwargs.keys():
                    return node
                return kwargs[str(node)].make_copy_of_value()

        return self.of(Transformer().visit(self.__value), self.disabled)

    def apply_term_substitution(self, **kwargs: SymbolicTerm) -> "SymbolicRule":
        """Rule with constant terms (numbers, strings and constants) replaced, as in
        `apply_term_substitution(a=SymbolicTerm.of_int(1))`; functions with arguments are not replaced.
        """
        class Transformer(clingo.ast.Transformer):
            def visit_SymbolicTerm(self, node):
                if str(node) not in kwargs.keys():
                    return node
                return kwargs[str(node)].make_copy_of_value()

        return self.of(Transformer().visit(self.__value), self.disabled)

    def apply_predicate_renaming(self, **kwargs: Predicate) -> "SymbolicRule":
        """Rule with predicates renamed, as in `apply_predicate_renaming(p=Predicate.parse("q"))`.

        A key `name/arity` renames only that arity, and takes precedence over a plain `name`, which renames all
        arities. Atoms are renamed everywhere (also strongly negated, in pools, conditions, aggregates, `#external`,
        `#heuristic` and `#project`), as well as signatures in `#show`, `#project` and `#defined`, and the shown term
        of `#show p(X) : p(X).`. Other terms are not renamed: arguments (`p` in `q(p(1))`), comparisons, tuples of
        aggregates and weak constraints, and `@p(1)`; the arguments of `__debug__` atoms are renamed instead.
        """
        if not any(key.split('/')[0] in self.__identifiers for key in kwargs):
            return self  # none of the names occurs in the statement
        def renamed(name: str, arity: int) -> str | None:
            for key in [f"{name}/{arity}", name]:
                if key in kwargs.keys():
                    return kwargs[key].name
            return None

        class ArgumentsTransformer(clingo.ast.Transformer):
            """Renames every function term (for the arguments of `__debug__`)."""
            def visit_Function(self, node):
                node = node.update(**self.visit_children(node))
                name = renamed(node.name, len(node.arguments))
                return node if name is None else node.update(name=name)

        def renamed_atom(node: clingo.ast.AST) -> clingo.ast.AST:
            """The atom term (function, strongly negated function or pool of them) with its predicate renamed."""
            if node.ast_type == clingo.ast.ASTType.UnaryOperation:
                return node.update(argument=renamed_atom(node.argument))
            if node.ast_type == clingo.ast.ASTType.Pool:
                return node.update(arguments=[renamed_atom(argument) for argument in node.arguments])
            if node.ast_type == clingo.ast.ASTType.SymbolicTerm and node.symbol.type == clingo.SymbolType.Function:
                name = renamed(node.symbol.name, len(node.symbol.arguments))  # a constant atom, as in `#show a.`
                return node if name is None else node.update(
                    symbol=clingo.Function(name, node.symbol.arguments, node.symbol.positive))
            if node.ast_type != clingo.ast.ASTType.Function:
                return node
            if node.name == '__debug__':
                return node.update(arguments=[ArgumentsTransformer().visit(argument) for argument in node.arguments])
            name = renamed(node.name, len(node.arguments))
            return node if name is None else node.update(name=name)

        class Transformer(clingo.ast.Transformer):
            def visit_SymbolicAtom(self, node):
                return node.update(symbol=renamed_atom(node.symbol))

            def visit_ShowTerm(self, node):
                return node.update(term=renamed_atom(node.term), body=[self.visit(literal) for literal in node.body])

            def visit_ShowSignature(self, node):
                name = renamed(node.name, node.arity) if node.name else None
                return node if name is None else node.update(name=name)

            def visit_ProjectSignature(self, node):
                name = renamed(node.name, node.arity)
                return node if name is None else node.update(name=name)

            def visit_Defined(self, node):
                name = renamed(node.name, node.arity)
                return node if name is None else node.update(name=name)

        return self.of(Transformer().visit(self.__value), self.disabled)

    def with_cost_tuple_extended_by(self, term: SymbolicTerm) -> "SymbolicRule":
        """Append a term to the tuple of a weak constraint (the terms after weight@priority)."""
        validate("weak constraint", self.is_weak_constraint, equals=True,
                 help_msg="{message}", message=f"Not a weak constraint: {self}")
        return SymbolicRule.of(self.__value.update(terms=[*self.__value.terms, term.make_copy_of_value()]),
                               self.disabled)

    def __expand_global_safe_variables(
            self,
            *,
            variables: Iterable[str],
            herbrand_base: Model,
            expand_also_local_variables=False,
    ) -> tuple["SymbolicRule", ...]:
        variables = tuple(variables)
        the_variables: Final = set(var for var in variables if var in self.global_safe_variables)
        validate("variables", set(variables), equals=the_variables)
        substitutions = herbrand_base.compute_substitutions(
            arguments=','.join(the_variables),
            number_of_arguments=len(the_variables),
            conjunctive_query=self.body_as_string(),
        ) if the_variables else ([],)

        class Transformer(clingo.ast.Transformer):
            def __init__(self):
                super().__init__()
                self.possibly_has_local_variables = False
                self.locations = []

            def visit_Variable(self, node):
                if node.name in the_variables:
                    self.locations.append((node.location,
                                           SUBSTITUTE_VARIABLE_PREFIX + node.name + SUBSTITUTE_VARIABLE_SUFFIX))
                return node

            # def visit_BodyAggregateElement(self, node):  NOT SUPPORTED AT THE MOMENT
            def visit_ConditionalLiteral(self, node):
                self.possibly_has_local_variables = True
                self.visit_children(node)
                return node

        transformer = Transformer()
        transformer.visit(self.__value)
        fmt = self.__parsed_string or str(self.__value)
        for location, replacement in reversed(transformer.locations):
            fmt = utils.replace_in_parsed_string(fmt, location, replacement)

        pattern = f"{SUBSTITUTE_VARIABLE_PREFIX}({'|'.join(var for var in the_variables)}){SUBSTITUTE_VARIABLE_SUFFIX}"
        var_to_index = {var: index for index, var in enumerate(the_variables)}

        def apply(substitution):
            return re.sub(pattern, lambda m: substitution[var_to_index[m.group(1)]], fmt)

        if expand_also_local_variables and transformer.possibly_has_local_variables:
            return tuple(
                SymbolicRule.parse(apply([str(s) for s in substitution]), self.disabled)
                .__expand_local_variables(herbrand_base=herbrand_base)
                for substitution in substitutions
            )
        else:
            return tuple(
                SymbolicRule.parse(apply([str(s) for s in substitution]), self.disabled)
                for substitution in substitutions
            )

    def __expand_local_variables(self, *, herbrand_base: Model) -> "SymbolicRule":
        def variables_of(nodes) -> list[str]:
            res: list[str] = []

            class Collector(clingo.ast.Transformer):
                def visit_Variable(self, variable):
                    if variable.name != "_" and variable.name not in res:
                        res.append(variable.name)
                    return variable

            for node in nodes:
                Collector().visit(node)
            return res

        def substituted(node, substitution: dict[str, clingo.Symbol]):
            class Substitution(clingo.ast.Transformer):
                def visit_Variable(self, variable):
                    if variable.name in substitution:
                        return clingo.ast.SymbolicTerm(variable.location, substitution[variable.name])
                    return variable
            return Substitution().visit(node)

        class Transformer(clingo.ast.Transformer):
            def __init__(self):
                super().__init__()
                self.substitutions = []

            # aggregates are not expanded (choices are)
            def visit_BodyAggregate(self, node):
                return node

            def visit_HeadAggregate(self, node):
                return node

            def visit_ConditionalLiteral(self, node):
                query = ', '.join(str(condition) for condition in node.condition)
                literal = node.literal
                sign = "not " if literal.sign == clingo.ast.Sign.Negation else \
                    "not not " if literal.sign == clingo.ast.Sign.DoubleNegation else ""
                function = literal.atom.symbol if literal.atom.ast_type == clingo.ast.ASTType.SymbolicAtom else None
                minus = ""
                if function is not None and function.ast_type == clingo.ast.ASTType.UnaryOperation:
                    function, minus = function.argument, "-"
                if function is not None and function.ast_type == clingo.ast.ASTType.Function:
                    # the arguments of the atom are computed, so that intervals and arithmetic are evaluated
                    substitutions = herbrand_base.compute_substitutions(
                        arguments=','.join(str(argument) for argument in function.arguments),
                        number_of_arguments=len(function.arguments),
                        conjunctive_query=query,
                    )
                    atoms = [
                        f"{sign}{minus}{function.name}({','.join(str(argument) for argument in arguments)})"
                        if arguments else f"{sign}{minus}{function.name}"
                        for arguments in substitutions
                    ]
                else:
                    variables = variables_of(node.condition)
                    substitutions = herbrand_base.compute_substitutions(
                        arguments=','.join(variables),
                        number_of_arguments=len(variables),
                        conjunctive_query=query,
                    )
                    atoms = [str(substituted(literal, dict(zip(variables, arguments, strict=True))))
                             for arguments in substitutions]
                self.substitutions.append(
                    (
                        Location(
                            begin=node.location.begin,
                            end=node.condition[-1].location.end if node.condition else node.location.end
                        ),
                        atoms
                    )
                )
                return node

        transformer = Transformer()
        transformer.visit(self.__value)
        rule = self.__parsed_string or str(self.__value)
        for location, atoms in reversed(transformer.substitutions):
            rule = utils.replace_in_parsed_string(rule, location, '; '.join(atoms) if atoms else "#true")
        return SymbolicRule.parse(rule, disabled=self.disabled)

    def expand_global_safe_variables(
            self,
            *,
            variables: Iterable[str],
            herbrand_base: Model,
    ) -> tuple["SymbolicRule", ...]:
        """The instances of the rule obtained by replacing the given global safe variables with their values.

        The values are computed by evaluating the body on `herbrand_base`, so that rules with false bodies are not
        produced; the other variables are kept. Raise `ValueError` if a variable is not in `global_safe_variables`.
        """
        return self.__expand_global_safe_variables(variables=variables, herbrand_base=herbrand_base,
                                                   expand_also_local_variables=False)

    def expand_global_and_local_variables(self, *, herbrand_base: Model) -> tuple["SymbolicRule", ...]:
        """The ground instances of the rule over `herbrand_base`, with also conditional literals expanded.

        All global safe variables are replaced (see `expand_global_safe_variables`), and each conditional literal of the
        body is replaced by its instances whose condition is true in `herbrand_base` (`#true` if there are none).
        Aggregates are not expanded.
        """
        return self.__expand_global_safe_variables(variables=self.global_safe_variables, herbrand_base=herbrand_base,
                                                   expand_also_local_variables=True)

    def match(self, *pattern: SymbolicAtom) -> bool:
        """True if some atom of the statement (in head, body, aggregates or directives) matches one of the patterns."""
        matched = False

        class Transformer(clingo.ast.Transformer):
            def visit_SymbolicAtom(self, node):
                nonlocal matched
                if SymbolicAtom.of(node.symbol).match(*pattern):
                    matched = True
                return node

        Transformer().visit(self.__value)
        return matched

    def to_zero_simplification_version(self, *, compact=False) -> "SymbolicRule":
        """Rule extended with a `__false__` atom in the head, so that it is not simplified away by the grounder.

        The atom is added to choices, as a new head of constraints, and as a disjunct otherwise; raise `ValueError` on
        head aggregates (as `#sum{X: p(X)} = 2 :- q.`). Unless `compact` is
        true, the atom has the base64 encoding of the rule, the names and the values of its global safe variables as
        arguments.
        Raise `ValueError` if the statement is not a rule.
        """
        self.__require_rule("to_zero_simplification_version")
        if self.disabled:
            enabled = SymbolicRule(self.__value, self.__parsed_string, False, key=SymbolicRule.__key)
            return enabled.to_zero_simplification_version(compact=compact).disable()
        if compact:
            atom = Predicate.false().name
        else:
            variables = self.global_safe_variables
            comma = "," if len(variables) == 1 else ""  # a tuple of one element: (X,)
            rule_vars_as_strings = ','.join(f'"{var}"' for var in variables)
            rule_id = f'("{base64.b64encode(str(self).encode()).decode()}", ({rule_vars_as_strings}{comma}))'
            rule_vars = ','.join(variables)

            atom = f'{Predicate.false().name}({rule_id}, ({rule_vars}{comma}))'

        if self.is_choice_rule:
            if self.__value.head.elements:
                _, line, column = self.__value.head.elements[0].location.begin
                return SymbolicRule.parse(
                    utils.insert_in_parsed_string(f"{atom};\n{' ' * (column-1)}", str(self), line, column)
                )
            s = str(self)
            index = 0
            while True:
                if s[index] == '%':
                    index += 1
                    if s[index] == '*':
                        index += 1
                        while s[index] != '*' or s[index + 1] != '%':
                            index += 1
                        index += 1
                    else:
                        index += 1
                        while s[index] != '\n':
                            index += 1
                if s[index] == '{':
                    break
                index += 1
            return SymbolicRule.parse(s[:index + 1] + f"{atom}" + s[index + 1:])
        if self.is_constraint:
            the_rule = SymbolicRule.parse(str(self.__value)) if self.__parsed_string is None else self
            text = str(the_rule)
            head = the_rule.__value.head.location
            if extract_parsed_string(text, head).strip() == "#false":
                return SymbolicRule.parse(utils.replace_in_parsed_string(text, head, atom))  # `#false :- a.`
            return SymbolicRule.parse(f'{atom}\n{text}')
        validate("head", self.is_normal_rule or self.is_disjunctive_rule or self.is_fact, equals=True,
                 help_msg="{message}", message=f"Head aggregates are not supported: {self}")
        return SymbolicRule.parse(f'{atom} |\n{self}')
