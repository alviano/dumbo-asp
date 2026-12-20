"""External theories (clingo-dl, clingcon, clingo-lpx): the solvers of theory atoms such as `&diff{...}` and
`&sum{...}`, optional dependencies of dumbo-asp."""
import importlib
import re
from collections.abc import Iterable
from typing import Any

import clingo
import clingo.ast

THEORIES = {
    "dl": ("clingodl", "ClingoDLTheory", "clingo-dl"),
    "clingcon": ("clingcon", "ClingconTheory", "clingcon"),
    "lpx": ("clingolpx", "ClingoLPXTheory", "clingo-lpx"),
}
"""The theories by name (as in `__theory__(name)`): module, class and package."""

VALUE_PREDICATE = "__value__"
"""The atoms `__value__(Variable, Value)` give the values of the theory variables in a model."""


class TheoryNotInstalled(RuntimeError):
    """The package of a theory is not installed."""


def load_theory(name: str) -> Any:
    """A new instance of the theory `name` (see `THEORIES`); raise `TheoryNotInstalled` if its package is missing."""
    module_name, class_name, package = THEORIES[name]
    try:
        module = importlib.import_module(module_name)
    except ImportError:
        raise TheoryNotInstalled(f"the theory {name} needs the package {package}: install it, or dumbo-asp[{name}]") \
            from None
    return getattr(module, class_name)()


OPTION_PATTERN = r"--[a-z][a-z0-9-]*(=.*)?"
"""The options of a theory, as on the command line of its solver: `--flag` or `--key=value`."""


def theory_options(options: Iterable[str]) -> tuple[str, ...]:
    """The options, sorted and without repetitions; raise ValueError for a malformed option, or for two values of
    the same key."""
    options = sorted(set(options))
    values: dict[str, str] = {}
    for option in options:
        if re.fullmatch(OPTION_PATTERN, option) is None:
            raise ValueError(f"malformed theory option {option}: expected --flag or --key=value")
        key, value = parse_option(option)
        if values.setdefault(key, value) != value:
            raise ValueError(f"conflicting theory options --{key}={values[key]} and {option}")
    return tuple(options)


def parse_option(option: str) -> tuple[str, str]:
    """The key and value of an option: `--key=value`, or `--flag` (value 1)."""
    key, _, value = option[2:].partition("=")
    return key, value if "=" in option else "1"


def configure(theory: Any, name: str, options: Iterable[str]) -> None:
    """Configure `theory` (named `name`) with `options`, before it is registered; raise ValueError for an option
    the theory does not accept."""
    for option in options:
        try:
            theory.configure(*parse_option(option))
        except RuntimeError as error:
            raise ValueError(f"the theory {name} does not accept the option {option}: {error}") from None


def add_program(control: clingo.Control, theory: Any, program: str) -> None:
    """Add `program` to `control`, rewritten for `theory` (if not None)."""
    if theory is None:
        control.add("base", [], program)
        return
    with clingo.ast.ProgramBuilder(control) as builder:
        clingo.ast.parse_string(program, lambda statement: theory.rewrite_ast(statement, builder.add))


def value_atoms(theory: Any, model: clingo.Model) -> frozenset[clingo.Symbol]:
    """The atoms `__value__(Variable, Value)` of the theory variables in `model`: integers as numbers, and other
    values (the rationals of clingo-lpx) as strings."""
    theory.on_model(model)
    return frozenset(clingo.Function(VALUE_PREDICATE, [variable, _value_symbol(value)])
                     for variable, value in theory.assignment(model.thread_id))


def _value_symbol(value: Any) -> clingo.Symbol:
    if isinstance(value, int):
        return clingo.Number(value)
    text = value.string if isinstance(value, clingo.Symbol) and value.type == clingo.SymbolType.String else str(value)
    try:
        return clingo.Number(int(text))
    except ValueError:
        return clingo.String(text)


def theory_names(names: Iterable[str]) -> tuple[str, ...]:
    """The known theory names among `names`, sorted; raise ValueError for an unknown one."""
    names = list(names)
    for name in names:
        if name not in THEORIES:
            raise ValueError(f"unknown theory {name}: expected one of {', '.join(THEORIES)}")
    return tuple(sorted(set(names)))

