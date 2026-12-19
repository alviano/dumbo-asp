import dataclasses
from collections.abc import Callable, Iterable
from dataclasses import InitVar
from functools import cached_property
from typing import Any, Final

import clingo
import clingo.ast
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp.primitives.atoms import GroundAtom
from dumbo_asp.primitives.parsers import Parser
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.utils import typechecked

COMPUTE_SUBSTITUTION_UUID: Final = "cace95f4_70b9_44e4_ab5d_9ca8063c798b"


@typechecked
@dataclasses.dataclass(frozen=True)
class Model:
    """An immutable sequence of ground atoms, numbers and strings, as a (shown) stable model computed by clingo.

    Create models with `Model.of_program`, `Model.of_control`, `Model.of_atoms`, `Model.of_elements` or `Model.empty`.
    Unless created with `sort=False`, elements are sorted: numbers first, then strings, then atoms.
    Models are totally ordered: elements are compared in sequence, with numbers before strings and strings before atoms.
    """
    value: tuple[GroundAtom | int | str, ...]
    is_sorted: bool

    key: InitVar[PrivateKey]
    __key = PrivateKey()

    __compute_substitutions_calls = 0

    class NoModelError(ValueError):
        def __init__(self, *args):
            super().__init__("no stable model", *args)

    class MultipleModelsError(ValueError):
        def __init__(self, *args):
            super().__init__("more than one stable model", *args)

    @staticmethod
    def empty():
        """The model with no elements."""
        return Model(key=Model.__key, value=(), is_sorted=True)

    @staticmethod
    def of_control(control: clingo.Control, *, sort: bool = True) -> "Model":
        """The unique (optimal) stable model of the grounded program in the control.

        Raise `Model.NoModelError` if there is no stable model, and `Model.MultipleModelsError` if there are several
        (optimal) stable models with different shown atoms. To detect them, the control must compute two models
        projected on the shown atoms (`--models=2 --project`) and, with optimization, enumerate optimal models
        (`--opt-mode=optN`), as `Model.of_program` does; otherwise, the first model (or the last, best model found by
        optimization) is returned.
        """
        models: list[tuple[tuple[int, ...], list[clingo.Symbol]]] = []
        optimal_models: list[tuple[tuple[int, ...], list[clingo.Symbol]]] = []

        def on_model(model):
            symbols = model.symbols(shown=True)
            if model.optimality_proven:
                if all(set(symbols) != set(other) for _, other in optimal_models):
                    optimal_models.append((tuple(model.cost), symbols))
            elif all(set(symbols) != set(other) for _, other in models):
                models.append((tuple(model.cost), symbols))

        control.solve(on_model=on_model)
        if optimal_models:
            if len(optimal_models) > 1:
                raise Model.MultipleModelsError
            symbols = optimal_models[0][1]
        elif not models:
            raise Model.NoModelError
        elif not models[-1][0]:  # no optimization
            if len(models) > 1:
                raise Model.MultipleModelsError
            symbols = models[0][1]
        else:  # optimization, without enumeration of optimal models: the last model is the best one found
            symbols = models[-1][1]
        return Model.of_elements(*symbols, sort=sort)

    @staticmethod
    def of_program(*args: Any | Iterable[Any], sort: bool = True) -> "Model":
        """The unique (optimal) stable model of the program.

        Raise `Model.NoModelError` if there is no stable model, and `Model.MultipleModelsError` if there are several
        (optimal) stable models with different shown atoms (models are projected on the shown atoms, or on the
        atoms of #project directives if any).
        """
        program = []

        for arg in args:
            if type(arg) is str:
                program.append(str(arg))
            else:
                try:
                    program.extend(str(elem) for elem in arg)
                except TypeError:
                    program.append(str(arg))
        messages: list[str] = []
        control = clingo.Control(["--models=2", "--opt-mode=optN", "--project"],
                                 logger=lambda _code, message: messages.append(message))
        try:
            control.add('\n'.join(program))
            control.ground([("base", [])])
        except RuntimeError as error:
            raise ValueError(f"Invalid program: {' '.join(messages).strip() or error}") from error
        return Model.of_control(control, sort=sort)

    @staticmethod
    def of_atoms(
            *args: str | clingo.Symbol | GroundAtom | Iterable[str | clingo.Symbol | GroundAtom],
            sort: bool = True,
    ) -> "Model":
        """The model of the given atoms (strings are parsed), and of the atoms in the given iterables.

        Raise `ValueError` if some element is not an atom (use `Model.of_elements` for numbers and strings).
        """
        res = Model.of_elements(*args, sort=sort)
        validate("only atoms", res.contains_only_ground_atoms, equals=True,
                 help_msg="Use Model.of_elements() to create a model with numbers and strings")
        return res

    @staticmethod
    def of_elements(
            *args: int | str | clingo.Symbol | GroundAtom | Iterable[int | str | clingo.Symbol | GroundAtom],
            sort: bool = True,
    ) -> "Model":
        """The model of the given elements, and of the elements in the given iterables.

        Python strings are parsed as atoms; other strings are taken as strings, without the enclosing double quotes
        if they form a valid clingo string literal (so `"1"` gives the string `1`, not a number, `hello world` the
        string `hello world`, and `say "hi"` or the empty string are taken verbatim). Clingo numbers and strings become
        `int` and `str`.
        """
        def build(the_atom):
            if type(the_atom) in [GroundAtom, int]:
                return the_atom
            if type(the_atom) is clingo.Symbol:
                if the_atom.type == clingo.SymbolType.Number:
                    return the_atom.number
                if the_atom.type == clingo.SymbolType.String:
                    return the_atom.string
                return GroundAtom(the_atom)
            if type(the_atom) is str:
                try:
                    return GroundAtom.parse(the_atom)
                except ValueError:  # not an atom (ValidationError), or not a term at all (Parser.Error)
                    pass
                if len(the_atom) >= 2 and the_atom[0] == '"' == the_atom[-1]:
                    try:
                        term = Parser.parse_ground_term(the_atom)
                        if term.type == clingo.SymbolType.String:
                            return term.string
                    except ValueError:
                        pass
                return the_atom
            return None

        flattened = []
        for element in args:
            built_element = build(element)
            if built_element is not None:
                flattened.append(built_element)
            else:
                assert isinstance(element, Iterable)
                for atom in element:
                    built_element = build(atom)
                    validate("is atom", built_element, help_msg="{message}", message=f"Failed to build atom from {element}")
                    flattened.append(built_element)

        model = Model(key=Model.__key, value=tuple(flattened), is_sorted=False)
        return model.sorted if sort else model

    @cached_property
    def sorted(self) -> "Model":
        return self if self.is_sorted else Model(
            key=Model.__key,
            value=
            tuple(sorted(x for x in self if type(x) is int)) +
            tuple(sorted(x for x in self if type(x) is str)) +
            tuple(sorted(x for x in self if type(x) is GroundAtom)),
            is_sorted=True,
        )

    def __post_init__(self, key: PrivateKey):
        self.__key.validate(key)

    @staticmethod
    def __element_key(element: GroundAtom | int | str) -> tuple[int, Any]:
        if type(element) is int:
            return 0, element
        if type(element) is str:
            return 1, element
        return 2, element

    def __order_key(self) -> tuple[tuple[tuple[int, Any], ...], bool]:
        return tuple(Model.__element_key(element) for element in self.value), self.is_sorted

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Model):
            return NotImplemented
        return self.__order_key() < other.__order_key()

    def __le__(self, other: object) -> bool:
        if not isinstance(other, Model):
            return NotImplemented
        return self.__order_key() <= other.__order_key()

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Model):
            return NotImplemented
        return self.__order_key() > other.__order_key()

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, Model):
            return NotImplemented
        return self.__order_key() >= other.__order_key()

    def __str__(self):
        return ' '.join(str(x) for x in self.value)

    def __len__(self):
        return len(self.value)

    def __getitem__(self, item):
        return self.value[item]

    def __iter__(self):
        return self.value.__iter__()

    @cached_property
    def contains_only_ground_atoms(self) -> bool:
        return all(type(element) is GroundAtom for element in self)

    @property
    def as_facts(self) -> str:
        """The model as facts, one per line; numbers and strings are wrapped as `__number(N)` and `__string("S")`."""
        def build(element):
            if type(element) is int:
                return f"__number({element})."
            if type(element) is str:
                return f"__string({clingo.String(element)})."
            return f"{element}."

        return '\n'.join(build(element) for element in self)

    @property
    def as_choice_rules(self) -> str:
        """The model as choice rules `{atom}.`, one per line; numbers and strings are wrapped as in `as_facts`."""
        def build(element):
            if type(element) is int:
                return f"{{__number({element})}}."
            if type(element) is str:
                return f"{{__string({clingo.String(element)})}}."
            return f"{{{element}}}."

        return '\n'.join(build(element) for element in self)

    def drop(self, predicate: Predicate | None = None, numbers: bool = False, strings: bool = False) -> "Model":
        """The model without the atoms of `predicate` (of any arity, if the predicate has no arity), and without
        numbers and strings if `numbers` and `strings` are True.

        With no `predicate`, no atom is dropped.
        """
        def when(element):
            if type(element) is GroundAtom:
                return predicate is None or not predicate.match(element.predicate)
            if type(element) is int:
                return not numbers
            assert type(element) is str
            return not strings

        return self.filter(when)

    def filter(self, when: Callable[[GroundAtom | int | str], bool]) -> "Model":
        """The model with the elements for which `when` is true (it is called on atoms, numbers and strings)."""
        return Model(key=self.__key, value=tuple(atom for atom in self if when(atom)), is_sorted=self.is_sorted)

    def map(self, fun: Callable[[GroundAtom], GroundAtom]) -> 'Model':
        """Apply `fun` to the atoms of the model; numbers and strings are kept as they are."""
        mapped = Model(key=self.__key, value=tuple(fun(element) if type(element) is GroundAtom else element
                                                   for element in self), is_sorted=False)
        return Model(key=self.__key, value=mapped.sorted.value, is_sorted=self.is_sorted)

    def rename(self, predicate: Predicate, new_name: Predicate) -> "Model":
        """The model with the atoms of `predicate` renamed to `new_name`.

        Raise `ValueError` if the two predicates have different arities (both can have no arity, to rename atoms of
        any arity).
        """
        validate("same arity", predicate.arity == new_name.arity, equals=True,
                 help_msg="Predicates must have the same arity")
        return self.map(lambda atom: atom if not predicate.match(atom.predicate) else GroundAtom(
            clingo.Function(new_name.name, atom.arguments, not atom.strongly_negated)
        ))

    def substitute(self, predicate: Predicate, argument: int, term: clingo.Symbol) -> "Model":
        """The model with the given `argument` (indexed from 1) of the atoms of `predicate` replaced by `term`.

        Raise `ValueError` if `argument` is not between 1 and the arity of `predicate`.
        """
        validate("argument", argument, min_value=1, max_value=predicate.arity, help_msg="Arguments are indexed from 1")

        def mapping(atom: GroundAtom) -> GroundAtom:
            if not predicate.match(atom.predicate):
                return atom
            return GroundAtom(clingo.Function(
                atom.predicate_name,
                [arg if index != argument else term for index, arg in enumerate(atom.arguments, start=1)],
                not atom.strongly_negated,
            ))

        return self.map(mapping)

    def project(self, predicate: Predicate, argument: int) -> "Model":
        """The model with the given `argument` (indexed from 1) removed from the atoms of `predicate`, which then have
        one argument less (e.g. projecting `p/2` on argument 2 maps `p(1,2)` to `p(1)`).

        Raise `ValueError` if `argument` is not between 1 and the arity of `predicate`.
        """
        validate("argument", argument, min_value=1, max_value=predicate.arity, help_msg="Arguments are indexed from 1")

        def mapping(atom: GroundAtom) -> GroundAtom:
            if not predicate.match(atom.predicate):
                return atom
            return GroundAtom(clingo.Function(
                atom.predicate_name,
                [arg for index, arg in enumerate(atom.arguments, start=1) if index != argument],
                not atom.strongly_negated,
            ))

        return self.map(mapping)

    @property
    def block_up(self) -> str:
        """A constraint discarding the models that contain all the atoms of this model (`:- .` for the empty model,
        which discards every model); raise `ValueError` if the model contains numbers or strings."""
        validate("atoms only", all(isinstance(element, GroundAtom) for element in self), equals=True,
                 help_msg="{message}", message=f"Only atoms can be blocked: {self}")
        return ":- " + ", ".join([f"{atom}" for atom in self]) + '.'

    @cached_property
    def __compute_substitutions_control(self) -> tuple[clingo.Control, list[str]]:
        messages: list[str] = []
        control = clingo.Control(logger=lambda _code, message: messages.append(message))
        control.add(self.as_choice_rules)
        control.ground([("base", [])])
        return control, messages

    def compute_substitutions(self, *, arguments: str, number_of_arguments: int,
                              conjunctive_query: str) -> tuple[list[clingo.Symbol], ...]:
        """The answers to `conjunctive_query` (the body of a rule) over the elements of the model: for each answer, the
        values of `arguments` (a comma-separated list of `number_of_arguments` terms, usually variables).

        For example, `arguments="X,Y", number_of_arguments=2, conjunctive_query="p(X), q(X,Y)"`. The query is grounded
        (not solved) over the model given as choice rules, so negative literals over atoms of the model are not
        evaluated (they do not exclude answers). Answers are in no particular order.

        Raise `ValueError` if the query is invalid (e.g. a syntax error or an unsafe variable); the model can still be
        queried afterwards.
        """
        Model.__compute_substitutions_calls += 1
        predicate: Final = f"__query_{COMPUTE_SUBSTITUTION_UUID}_{Model.__compute_substitutions_calls}__"
        control, messages = self.__compute_substitutions_control
        messages.clear()
        try:
            control.add(predicate, [], f"{predicate}({arguments}) :- {conjunctive_query}.")
            control.ground([(predicate, [])])
        except RuntimeError as error:
            # the control may be left in an unusable state: drop it, so that the next call builds a new one
            self.__dict__.pop("_Model__compute_substitutions_control", None)
            raise ValueError(
                f"Invalid query: {' '.join(messages).strip() or error}"
            ) from error
        return tuple(
            atom.symbol.arguments
            for atom in control.symbolic_atoms.by_signature(predicate, number_of_arguments)
        )
