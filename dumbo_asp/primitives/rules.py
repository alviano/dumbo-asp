import base64
import dataclasses
import re
from collections.abc import Iterable
from dataclasses import InitVar
from functools import cached_property
from typing import Final

import clingo
import clingo.ast
from clingo.ast import ComparisonOperator, Location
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
                 help_msg=f"Unexpected sequence of {len(program)} statements in {utils.one_line(string)}")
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

    def __str__(self):
        res = self.__parsed_string or str(self.__value)
        return f"%* {res} *%" if self.disabled else res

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

        Transformer().visit(self.__value.head)
        return tuple(sorted(res))

    @cached_property
    def body_variables(self) -> tuple[str, ...]:
        res = set()

        class Transformer(clingo.ast.Transformer):
            def visit_Variable(self, node):
                res.add(str(node))
                return node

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

        Transformer().visit_sequence(self.__value.body)
        return tuple(sorted(res))

    @cached_property
    def with_named_anonymous_variables(self) -> "SymbolicRule":
        string = self.__parsed_string or str(self.__value)

        class Transformer(clingo.ast.Transformer):
            def __init__(self):
                super().__init__()
                self.counter = 0
                self.res = string

            def visit_Variable(self, node):
                if node.name == "_":
                    self.counter += 1
                    self.res = utils.replace_in_parsed_string(self.res, node.location, f'{ANONYMOUS_VARIABLE_PREFIX}_{self.counter}')
                return node

            # def visit_BodyAggregateElement(self, node):  NOT SUPPORTED AT THE MOMENT
            def visit_ConditionalLiteral(self, node):
                self.visit_children(node)
                return node

        transformer = Transformer()
        transformer.visit(self.__value)
        return SymbolicRule.parse(transformer.res, self.disabled)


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

    def disable(self) -> "SymbolicRule":
        """Rule disabled (commented out): it keeps its structure, but it is printed as `%* ... *%`."""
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
        if self.__parsed_string is None:
            string = str(self)
            line = 1
            column = len(string) - 1
        else:
            string = self.__parsed_string
            line = self.__value.location.end.line
            column = self.__value.location.end.column - 1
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
        arities. Signatures in `#show`, `#project` and `#defined` are renamed too; terms are not, as `p` in `q(p)`.
        """
        def renamed(name: str, arity: int) -> str | None:
            for key in [f"{name}/{arity}", name]:
                if key in kwargs.keys():
                    return kwargs[key].name
            return None

        class Transformer(clingo.ast.Transformer):
            def visit_Function(self, node):
                if node.name == '__debug__':
                    return node.update(**self.visit_children(node))
                name = renamed(node.name, len(node.arguments))
                return node if name is None else node.update(name=name)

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
                 help_msg=f"Not a weak constraint: {self}")
        return SymbolicRule.of(self.__value.update(terms=[*self.__value.terms, term.make_copy_of_value()]),
                               self.disabled)

    def __expand_global_safe_variables(
            self,
            *,
            variables: Iterable[str],
            herbrand_base: Model,
            expand_also_local_variables=False,
    ) -> tuple["SymbolicRule", ...]:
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
        class Transformer(clingo.ast.Transformer):
            def __init__(self):
                super().__init__()
                self.substitutions = []

            # def visit_BodyAggregateElement(self, node):  NOT SUPPORTED AT THE MOMENT
            def visit_ConditionalLiteral(self, node):
                substitutions = herbrand_base.compute_substitutions(
                    arguments=','.join(str(arg) for arg in node.literal.atom.symbol.arguments),
                    number_of_arguments=len(node.literal.atom.symbol.arguments),
                    conjunctive_query=f"{', '.join(str(condition) for condition in node.condition)}",
                )
                self.substitutions.append(
                    (
                        Location(
                            begin=node.location.begin,
                            end=node.condition[-1].location.end if node.condition else node.location.end
                        ),
                        [
                            (
                                "not " if node.literal.sign == clingo.ast.Sign.Negation else
                                "not not " if node.literal.sign == clingo.ast.Sign.DoubleNegation
                                else ""
                            ) +
                            f"{node.literal.atom.symbol.name}({','.join(str(arg) for arg in arguments)})" if arguments
                            else f"{node.literal.atom.symbol.name}"
                            for arguments in substitutions
                        ]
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

        The atom is added to choices, as a new head of constraints, and as a disjunct otherwise. Unless `compact` is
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
            return SymbolicRule.parse(f'{atom}\n{self}')
        return SymbolicRule.parse(f'{atom} |\n{self}')
