import base64
import dataclasses
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import InitVar
from functools import cached_property

import clingo
import clingo.ast
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp import utils
from dumbo_asp.primitives.atoms import GroundAtom, SymbolicAtom
from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.rules import SymbolicRule
from dumbo_asp.primitives.terms import SymbolicTerm
from dumbo_asp.utils import typechecked


@typechecked
@dataclasses.dataclass(frozen=True)
class SymbolicProgram:
    """An immutable sequence of `SymbolicRule` (rules, but also weak constraints and directives).

    Create programs with `SymbolicProgram.parse` or `SymbolicProgram.of`; transformations return new programs.
    """
    __rules: tuple[SymbolicRule, ...]
    __parsed_string: str | None

    key: InitVar[PrivateKey]
    __key = PrivateKey()

    def __post_init__(self, key: PrivateKey):
        self.__key.validate(key)

    @staticmethod
    def of(*args: SymbolicRule | Iterable[SymbolicRule]) -> "SymbolicProgram":
        """The program made of the given rules and of the rules in the given iterables, in order.

        The string representation of the program has one rule per line.
        """
        rules: list[SymbolicRule] = []
        for arg in args:
            if isinstance(arg, SymbolicRule):
                rules.append(arg)
            else:
                rules.extend(arg)
        return SymbolicProgram(tuple(rules), None, key=SymbolicProgram.__key)

    @staticmethod
    def parse(string: str) -> "SymbolicProgram":
        """Parse a program: rules keep their source text; other statements (weak constraints, #minimize and
        #maximize elements, directives) are stored as clingo prints them."""
        rules = tuple(SymbolicRule.parse(utils.extract_parsed_string(string, statement.location))
                      if statement.ast_type == clingo.ast.ASTType.Rule else SymbolicRule.of(statement)
                      for statement in Parser.parse_program(string))
        return SymbolicProgram(rules, string, key=SymbolicProgram.__key)

    def __str__(self):
        return '\n'.join(str(rule) for rule in self.__rules) if self.__parsed_string is None else self.__parsed_string

    def __len__(self):
        return len(self.__rules)

    def __getitem__(self, item: int):
        return self.__rules[item]

    def __iter__(self):
        yield from self.__rules

    @cached_property
    def with_named_anonymous_variables(self) -> "SymbolicProgram":
        return SymbolicProgram.of(rule.with_named_anonymous_variables for rule in self)

    @cached_property
    def herbrand_universe(self) -> set[SymbolicTerm]:
        res = set()

        def get_arguments(term):
            for argument in term.arguments:
                if argument.type == clingo.SymbolType.Function and argument.arguments:
                    get_arguments(argument)
                else:
                    res.add(SymbolicTerm.parse(str(argument)))

        for atom in self.herbrand_base:
            get_arguments(atom)
        return res

    @cached_property
    def herbrand_base(self) -> Model:
        control = clingo.Control()
        control.add('\n'.join(
            [str(rule) for rule in self if not rule.disabled and rule.ast_type == clingo.ast.ASTType.Definition] +
            [f"{atom} :- {rule.body_as_string(drop_negative_literals=True)}."
             for rule in self if rule.is_rule and not rule.disabled for atom in rule.head_elements]
        ))
        control.ground([("base", [])])
        return Model.of_atoms(atom.symbol for atom in control.symbolic_atoms)

    @cached_property
    def herbrand_base_without_false_predicate(self) -> Model:
        return self.herbrand_base.drop(Predicate.false())

    @cached_property
    def herbrand_base_false_predicate_only(self) -> Model:
        return self.herbrand_base.filter(when=lambda at: isinstance(at, GroundAtom) and
                                         at.predicate == Predicate.false().with_arity(2))

    @cached_property
    def rules_grouped_by_false_predicate(self):
        atoms = self.herbrand_base_false_predicate_only
        res = defaultdict(list)
        variables = {}
        for atom in atoms:
            key = base64.b64decode(atom.arguments[0].arguments[0].string.encode()).decode()
            res[key].append(atom.arguments[1])
            variables[key] = {arg.string: index for index, arg in enumerate(atom.arguments[0].arguments[1].arguments)}
        return res, variables

    def serialize(self, *, base64_encode: bool = True) -> tuple[GroundAtom, ...]:
        """The program as ground atoms: see `serialize_as_strings`."""
        return tuple(GroundAtom.parse(atom) for atom in self.serialize_as_strings(base64_encode=base64_encode))

    def serialize_as_strings(self, *, base64_encode: bool = True) -> list[str]:
        """The program as ground atoms (strings, without final dot), rule by rule: `rule(R)`, `choice(R, LB, UB)` for
        choice rules, `head(R, A)`, `pos_body(R, A)` and `neg_body(R, A)`.

        Rules `R` and atoms `A` are strings, base64 encoded unless `base64_encode` is False. Ground comparisons in
        bodies are evaluated and dropped when they do not affect the rule. Raise `ValueError` if the program contains
        statements other than rules (e.g. directives) or unsupported constructs (conditional heads and literals,
        double negation).
        """
        res = []
        for rule in self:
            res.extend(rule.serialize_as_strings(base64_encode=base64_encode))
        return res

    @cached_property
    def predicates(self) -> tuple[Predicate, ...]:
        res = set()
        for rule in self:
            res.update(rule.predicates)
        return tuple(res)

    def process_constants(self) -> "SymbolicProgram":
        """The program with constants defined by facts `__const__(name, value)` replaced by their values.

        A definition applies to the rules that follow it, and is disabled (commented out). Raise `ValueError` if
        `__const__` has an arity other than 2.
        """
        return self.__processed_constants

    # cached in the instance (functools.cache on methods would keep every program alive)
    @cached_property
    def __processed_constants(self) -> "SymbolicProgram":
        rules = []
        constants: dict[str, SymbolicTerm] = {}
        for rule in self:
            if rule.is_fact and not rule.head_atom.strongly_negated:
                head_atom = rule.head_atom
                if head_atom.predicate_name == "__const__":
                    validate("arity", head_atom.predicate_arity, equals=2, help_msg="Error in defining constant")
                    name = head_atom.arguments[0]
                    value = rule.apply_term_substitution(**constants).head_atom.arguments[1]  # it may use constants
                    constants[str(name)] = value
                    rules.append(rule.disable())
                    continue
            rules.append(rule.apply_term_substitution(**constants))

        return SymbolicProgram.of(rules)

    def process_with_statements(self) -> "SymbolicProgram":
        """The program with the bodies of rules and weak constraints between a fact `__with__(atom1, ..., atomN)` and
        the matching `__end_with__` extended with the given atoms (blocks can be nested).

        The `__with__` and `__end_with__` facts are disabled (commented out). Raise `ValueError` if some `__with__` is
        not terminated, or if `__end_with__` has arguments.
        """
        return self.__processed_with_statements

    @cached_property
    def __processed_with_statements(self) -> "SymbolicProgram":
        rules = []
        statements_queue = []
        for rule in self:
            if rule.is_fact and not rule.head_atom.strongly_negated:
                head_atom = rule.head_atom
                if head_atom.predicate_name == "__with__":
                    statements_queue.append(tuple(SymbolicAtom.parse(str(argument))
                                                  for argument in head_atom.arguments))
                    rules.append(rule.disable())
                    continue
                if head_atom.predicate_name == "__end_with__":
                    validate("no arguments", head_atom.arguments, length=0)
                    validate("__with__ before __end_with__", statements_queue, min_len=1,
                             help_msg="__end_with__ without __with__")
                    statements_queue.pop()
                    rules.append(rule.disable())
                    continue
            if rule.is_rule or rule.is_weak_constraint:
                for statement in statements_queue:
                    for literal in statement:
                        rule = rule.with_extended_body(literal)
            rules.append(rule)
        validate("all __with__ are terminated", statements_queue, length=0,
                 help_msg="{message}", message=f"{len(statements_queue)} unterminated __with__ statements")

        return SymbolicProgram.of(rules)

    def apply_predicate_renaming(self, **kwargs: Predicate) -> "SymbolicProgram":
        """The program with predicates renamed: keys are `name` (any arity) or `name/arity`, values the new names.

        For example, `program.apply_predicate_renaming(a=Predicate.parse("b"), **{"c/1": Predicate.parse("d")})`.
        """
        return SymbolicProgram.of(rule.apply_predicate_renaming(**kwargs) for rule in self)

    def expand_global_safe_variables(self, *, rule: SymbolicRule, variables: Iterable[str],
                                     herbrand_base: Model | None = None) -> "SymbolicProgram":
        """The program with `rule` replaced by its instances obtained by grounding the given global safe `variables`.

        Instances are computed w.r.t. `herbrand_base`, by default the Herbrand base of the program (computed by
        ignoring negative literals, so an overapproximation of the derivable atoms). Raise `ValueError` if some of the
        variables is not a global safe variable of `rule`.
        """
        rules = []
        for __rule in self.__rules:
            if rule != __rule or not __rule.is_rule:
                rules.append(__rule)
            else:
                rules.extend(__rule.expand_global_safe_variables(
                    variables=variables,
                    herbrand_base=self.herbrand_base if herbrand_base is None else herbrand_base
                ))
        return SymbolicProgram.of(rules)

    def expand_global_safe_variables_in_rules(
            self,
            rules_to_variables: dict[SymbolicRule, Iterable[str]],
            herbrand_base: Model | None = None,
    ) -> "SymbolicProgram":
        """Like `expand_global_safe_variables`, for several rules at once: each rule in `rules_to_variables` is
        replaced by its instances obtained by grounding the associated variables."""
        if not rules_to_variables:
            return self
        rules: list[SymbolicRule] = []
        for __rule in self.__rules:
            if __rule in rules_to_variables.keys() and __rule.is_rule:
                rules.extend(__rule.expand_global_safe_variables(
                    variables=rules_to_variables[__rule],
                    herbrand_base=self.herbrand_base if herbrand_base is None else herbrand_base,
                ))
            else:
                rules.append(__rule)
        return SymbolicProgram.of(rules)

    def expand_global_and_local_variables(self, *, expand_also_disabled_rules: bool = False,
                                          herbrand_base: Model | None = None) -> "SymbolicProgram":
        """The program with every rule replaced by its ground instances, where also the local variables of
        conditional literals are expanded (aggregates are kept as they are).

        Instances are computed w.r.t. `herbrand_base`, by default the Herbrand base of the program. Disabled rules are
        kept as they are, unless `expand_also_disabled_rules` is True; other statements are kept as they are.
        """
        rules: list[SymbolicRule] = []
        for rule in self.__rules:
            if rule.is_rule and (not rule.disabled or expand_also_disabled_rules):
                rules.extend(
                    rule.expand_global_and_local_variables(
                        herbrand_base=self.herbrand_base if herbrand_base is None else herbrand_base
                    )
                )
            else:
                rules.append(rule)
        return SymbolicProgram.of(rules)

    def move_before(self, *pattern: SymbolicAtom) -> "SymbolicProgram":
        """The program with the rules containing an atom matching some of the `pattern` atoms moved to the top.

        The relative order of rules is otherwise preserved.
        """
        def key(rule: SymbolicRule):
            return 0 if rule.match(*pattern) else 1
        return SymbolicProgram.of(sorted([rule for rule in self.__rules], key=key))

    def to_zero_simplification_version(self, *, extra_atoms: Iterable[GroundAtom] = (), 
                                       compact=False) -> "SymbolicProgram":
        """A version of the program that clingo cannot simplify, for computing its (non-simplified) ground program.

        Each rule gets the extra head atom `__false__(RuleID, Substitution)`, or `__false__` if `compact` is True,
        which is then guessed and forbidden by a constraint, so the stable models are those of the original program.
        `extra_atoms` are added as choice rules (conditioned on `__false__`) to be part of the Herbrand base.
        """
        false_predicate = Predicate.false().name
        return SymbolicProgram.of(
            [rule.to_zero_simplification_version(compact=compact) if rule.is_rule else rule for rule in self],
            SymbolicRule.parse('{' + '; '.join(str(atom) for atom in extra_atoms) + f"}} :- {false_predicate}.")
            if extra_atoms else [],
            SymbolicRule.parse(f"{{{false_predicate}}}."),
            SymbolicRule.parse(f":- {false_predicate}.") if compact else
            SymbolicRule.parse(f":- #count{{0 : {false_predicate}; "
                               f"RuleID, Substitution "
                               f": {false_predicate}(RuleID, Substitution)}} > 0."),
        )
