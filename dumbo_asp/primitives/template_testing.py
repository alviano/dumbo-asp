"""Tests and lint of templates: the `__test__` and `__example__` blocks, and their expectations."""
import collections
import dataclasses
import multiprocessing
import multiprocessing.connection
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, NoReturn, cast

import clingo
import clingo.ast

from dumbo_asp.primitives.clingo_options import resolve
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.rules import SymbolicRule
from dumbo_asp.primitives.scripts import SandboxedPython, scripts_of, unsafe_scripts
from dumbo_asp.primitives.theories import (
    VALUE_PREDICATE,
    TheoryNotInstalled,
    add_program,
    configure,
    load_theory,
    value_atoms,
)
from dumbo_asp.utils import typechecked


@dataclasses.dataclass(frozen=True)
class TestCase:
    """A test of a template: a program that applies the template, and states what it expects with the facts in
    `Template.EXPECTATIONS` (written in the template as `__test__("name"). ... __end_test__.`, with optional
    name)."""
    program: str
    name: str = ""


class TestFailure(AssertionError):
    """A failed test: the message, and the same failure as data (see `TestOutcome` for `kind`, `expected`, `found`
    and `sample`)."""

    def __init__(self, message: str, *, kind: str = "", expected: tuple[str, ...] = (), found: tuple[str, ...] = (),
                 sample: tuple[str, ...] | None = None):
        super().__init__(message)
        self.kind = kind
        self.expected = expected
        self.found = found
        self.sample = sample


@dataclasses.dataclass(frozen=True)
class TestOutcome:
    """The outcome of a test, or of the lint of a template (see `Template.test_program`).

    A failure is described by `failure` (a message), and also as data, so that a tool can show a diff:

    - `kind`: the expectation that failed (as `__expect_model__`), or `__timeout__`, `__input_file__`, `__theory__`,
      `__script__`, `malformed` (a test that cannot be run as written), `lint`, or `error` (an exception while running the test);
    - `expected` and `found`: atoms for the expectations over atoms, and otherwise the expected and found values as
      text (`sat`/`unsat`, a number of models such as `3` or `2..#sup`, a cost such as `[1, 0]`);
    - `sample`: an answer set related to the failure (the one that differs, or else the first one), restricted to the
      compared predicates; None if there is no answer set or none is relevant.
    """
    template: str  # empty for the tests of the program
    test: str  # "example", "lint", the name of the test, or "#<position>" if it has no name
    failure: str = ""  # empty if the test passed
    kind: str = ""
    expected: tuple[str, ...] = ()
    found: tuple[str, ...] = ()
    sample: tuple[str, ...] | None = None

    @property
    def passed(self) -> bool:
        return not self.failure

    def __str__(self):
        where = f"{self.template}, {self.test}" if self.template else f"program, {self.test}"
        return f"PASS {where}" if self.passed else f"FAIL {where}: {self.failure}"


@dataclasses.dataclass(frozen=True)
class ParsedTest:
    """A test block split into its rules, its expectations and its settings (see `TemplateTesting.EXPECTATIONS`)."""
    rules: SymbolicProgram
    expectations: tuple[tuple[str, tuple[clingo.Symbol, ...]], ...]
    projection: frozenset[str] | None  # None if there is no __project__
    timeout: int | None = None
    input_files: tuple[str, ...] = ()
    max_steps: int | None = None
    constants: tuple[tuple[str, str], ...] = ()  # __const__(name, value)
    preferred: bool = False  # __preferred__


@typechecked
class TemplateTesting:
    """Tests and lint of a template (a base class of `Template`)."""

    if TYPE_CHECKING:  # provided by Template
        name: Any
        metadata: Any
        documentation: str
        program: SymbolicProgram
        theories: tuple[str, ...]
        TOPICS: ClassVar[tuple[str, ...]]

        @staticmethod
        def is_core_template(name: str) -> bool: ...

        @staticmethod
        def expand_program(program: SymbolicProgram) -> SymbolicProgram: ...

        @staticmethod
        def expand_program_with_theories(program: SymbolicProgram) \
                -> tuple[SymbolicProgram, tuple[str, ...], tuple[str, ...]]: ...

        @staticmethod
        def expand(program: SymbolicProgram) -> Any: ...

        clingo_options: tuple[tuple[str, str, int, int], ...]

        def predicates(self) -> tuple[Predicate, ...]: ...

    EXPECTATIONS = ("__expect__", "__expect_model__", "__expect_models__", "__expect_true__", "__expect_false__",
                    "__expect_possible__", "__expect_cost__", "__expect_answer_set__", "__expect_no_answer_set__",
                    "__expect_horizon__", "__expect_value__")
    """The facts stating the expectations of a test block. A model is an answer set (an optimal one, if the program
    has weak constraints) restricted to the projected predicates: the names in `__project__(name, ...)` facts, or
    all predicates not starting with `__` if there is no `__project__`.

    - `__expect__(sat)`, `__expect__(unsat)`: there is some answer set, or none;
    - `__expect_model__(atom, ...)`: in every answer set, the atoms of the predicates in `__project__` and in the
      arguments are exactly the arguments (if neither names a predicate, all predicates not starting with `__` are
      compared, so `__expect_model__.` expects an empty model), and there is some answer set;
    - `__expect_models__(n)`: there are exactly `n` models; `__expect_models__(min, max)`: there are between `min`
      and `max` models (both included), and `__expect_models__(min, #sup)` at least `min`;
    - `__expect_true__(atom, ...)`, `__expect_false__(atom, ...)`: the atoms are true (false) in every answer set,
      and there is some answer set;
    - `__expect_possible__(atom, ...)`: each atom is true in some answer set;
    - `__expect_cost__(cost, ...)`: the cost of the optimal answer sets, one integer per priority level (highest
      first), and there is some answer set; a program whose weak constraints have no ground instance has cost 0 at
      every level;
    - `__expect_answer_set__(atom, ...)`: some answer set, restricted to the compared predicates (as for
      `__expect_model__`), is exactly the arguments; `__expect_no_answer_set__(atom, ...)`: no answer set is. Several
      `__expect_answer_set__` with `__expect_models__(n)` state the whole set of answer sets. They are checked with
      one solve that forces the atoms (not by enumeration), so they also work on programs with many answer sets;
    - `__expect_horizon__(n)`: an incremental program (see below) has its first answer set at horizon `n`;
    - `__expect_value__(variable, value)`: with a theory (see below), the theory variable has the value in every
      answer set (a shortcut for `__expect_true__(__value__(variable, value))`).

    The settings of a test block are:

    - `__project__(name, ...)`: the projected predicates;
    - `__timeout__(seconds)`: the test fails if it does not finish in time (it runs in a worker process, stopped if
      grounding takes longer; solving stops by itself, with the best cost found); it overrides the default timeout
      of `test_program`;
    - `__input_file__("path")`: the facts (and rules) of a file are added to the test, as they are (no template is
      expanded in them); a relative path is relative to the file of the test (with `dumbo-asp test`), or to the
      `base_path` of `test_program`;
    - `__max_steps__(n)`: the largest horizon of an incremental program (default `MAX_TEST_STEPS`);
    - `__const__(name, value)`: the value of a constant, overriding its `#const` definition (as clingo's
      `-c name=value`);
    - `__preferred__`: the answer sets are the preferred ones according to the `#heuristic` directives of the
      program, as with clingo's `--heuristic=Domain --enum-mode=domRec` (for example, `#heuristic p(X). [1,false]`
      keeps the answer sets whose `p` atoms are subset-minimal; see `@dumbo/subset-minimal (arity N)`). Unlike clingo,
      which gives one answer set for each preferred assignment of the atoms in `#heuristic`, the test sees all the
      answer sets with a preferred assignment. Not for programs with weak constraints, theories or incremental parts.

    A program with `#program step(t).` or `#program check(t).` parts is incremental, and is solved as by clingo's
    `incmode`: horizon 0 grounds `base` and `check(0)`, horizon n > 0 grounds `step(n)` and `check(n)`, and the
    external `query(n)` is true at horizon n only. The expectations are checked at the first horizon with an answer
    set (`query/1` is not part of the models), and `__expect__(unsat)` means no answer set up to `__max_steps__`.
    The rules of a test block are in the `base` part, unless they start another part.

    A program with theory atoms is solved with the theory declared by `__theory__(name)` (in the program, or in the
    templates it applies; see `theories.THEORIES`): the values of the theory variables in an answer set are the atoms
    `__value__(Variable, Value)`, which are not part of the models unless projected or named. Options of the theory
    follow its name, as in `__theory__(lpx, "--strict")` (see `theories.configure`).

    Python scripts (`#script (python) ... #end.`) can define the functions of `@f(...)` terms. Scripts could run
    arbitrary code, so a test runs only harmless scripts (see `scripts`: a small subset of Python) unless
    `TRUST_SCRIPTS` is true (`dumbo-asp test --trust-scripts`); tests with scripts run in a worker process. Lua
    scripts are not supported by the clingo package.

    Enumeration stops at `MAX_TEST_ANSWER_SETS` answer sets: an expectation that cannot be decided by them fails,
    saying so.
    """
    SETTINGS = ("__project__", "__timeout__", "__input_file__", "__max_steps__", "__const__", "__preferred__")
    MAX_TEST_ANSWER_SETS = 10_000
    MAX_TEST_STEPS = 100
    TRUST_SCRIPTS = False
    """Whether tests run any Python script (`#script (python)`), not only the harmless ones (see `scripts`): only
    for trusted programs, as scripts can run arbitrary code."""

    @classmethod
    def _parse_test(cls, program: str) -> ParsedTest:
        """The rules of a test, its expectations, and its settings."""
        rules, expectations = [], []
        projection: frozenset[str] | None = None
        timeout: int | None = None
        input_files: list[str] = []
        max_steps: int | None = None
        constants: dict[str, str] = {}
        preferred = False
        for rule in SymbolicProgram.parse(program):
            name = rule.head_atom.predicate_name if not rule.disabled and rule.is_normal_rule else ""
            if not (name.startswith("__expect") and name.endswith("__")) and name not in cls.SETTINGS:
                rules.append(rule)
                continue
            if name not in cls.EXPECTATIONS and name not in cls.SETTINGS:
                raise ValueError(f"unknown expectation {name}, expected one of {', '.join(cls.EXPECTATIONS)}")
            if not rule.is_fact:
                raise ValueError(f"{name} must be a fact: {rule}")
            try:
                arguments = tuple(clingo.parse_term(str(rule.head_atom)).arguments)
            except RuntimeError:
                raise ValueError(f"the arguments of {name} must be ground: {rule}") from None

            def check(condition: bool, expected: str, name: str = name, rule=rule):
                if not condition:
                    raise ValueError(f"{name} expects {expected}: {rule}")

            def is_count(argument: clingo.Symbol) -> bool:
                return argument.type == clingo.SymbolType.Number and argument.number >= 0

            if name == "__project__":
                check(all(argument.type == clingo.SymbolType.Function and not argument.arguments and
                          argument.positive for argument in arguments), "predicate names")
                projection = (projection or frozenset()) | frozenset(argument.name for argument in arguments)
                continue
            if name == "__timeout__":
                check(len(arguments) == 1 and arguments[0].type == clingo.SymbolType.Number and
                      arguments[0].number > 0, "one positive integer (seconds)")
                check(timeout is None, "to be given once")
                timeout = arguments[0].number
                continue
            if name == "__input_file__":
                check(len(arguments) == 1 and arguments[0].type == clingo.SymbolType.String, "one string (a path)")
                input_files.append(arguments[0].string)
                continue
            if name == "__max_steps__":
                check(len(arguments) == 1 and is_count(arguments[0]), "one non-negative integer")
                check(max_steps is None, "to be given once")
                max_steps = arguments[0].number
                continue
            if name == "__preferred__":
                check(not arguments, "no arguments")
                preferred = True
                continue
            if name == "__const__":
                check(len(arguments) == 2 and arguments[0].type == clingo.SymbolType.Function and
                      not arguments[0].arguments and arguments[0].positive, "a constant name and a value")
                check(arguments[0].name not in constants, f"to be given once for {arguments[0]}")
                constants[arguments[0].name] = str(arguments[1])
                continue
            if name == "__expect__":
                check(len(arguments) == 1 and str(arguments[0]) in ("sat", "unsat"), "sat or unsat")
            elif name == "__expect_models__":
                check(len(arguments) == 1 and is_count(arguments[0]) or
                      len(arguments) == 2 and is_count(arguments[0]) and (
                          arguments[1].type == clingo.SymbolType.Supremum or
                          is_count(arguments[1]) and arguments[1].number >= arguments[0].number
                      ), "one non-negative integer, or a range min, max (or min, #sup)")
            elif name == "__expect_cost__":
                check(all(argument.type == clingo.SymbolType.Number for argument in arguments), "integers")
            elif name == "__expect_horizon__":
                check(len(arguments) == 1 and is_count(arguments[0]), "one non-negative integer")
            elif name == "__expect_value__":
                check(len(arguments) == 2, "a variable and a value")
                try:
                    written = str(rule.head_atom.arguments[1]).replace(" ", "")
                except Exception:  # an expression, as 1/3
                    written = None
                check(written == str(arguments[1]),
                      f"a value, not an expression evaluated to {arguments[1]} (write rationals as strings, as \"1/3\")")
            else:
                check(all(argument.type == clingo.SymbolType.Function and argument.name for argument in arguments),
                      "atoms")
            expectations.append((name, arguments))
        return ParsedTest(SymbolicProgram.of(rules), tuple(expectations), projection, timeout, tuple(input_files),
                          max_steps, tuple(sorted(constants.items())), preferred)

    def run_test(self, test: "TestCase", *, expect_sat_by_default: bool = False, prefix: str | None = None,
                 timeout: float | None = None, base_path: Path | None = None) -> None:
        """Run a test (see `Template.TestCase`); raise `Template.TestFailure` if it fails.

        A test without expectations fails, unless `expect_sat_by_default` (used for the example of the template).
        The test program is preceded by `prefix`: by default nothing for core templates, and the template otherwise.
        See `run_test_program` for `timeout` and `base_path`.
        """
        type(self).run_test_program(test.program, title=self.__test_title(test),
                                    prefix=self.__test_prefix(prefix), expect_sat_by_default=expect_sat_by_default,
                                    timeout=timeout, base_path=base_path)

    def prepare_template_test(self, test: "TestCase", *, expect_sat_by_default: bool = False,
                              prefix: str | None = None, timeout: float | None = None,
                              base_path: Path | None = None) -> "TestJob":
        """The test ready to be checked (see `run_test` and `prepare_test`)."""
        return type(self).prepare_test(test.program, title=self.__test_title(test),
                                       prefix=self.__test_prefix(prefix),
                                       expect_sat_by_default=expect_sat_by_default, timeout=timeout,
                                       base_path=base_path)

    def __test_title(self, test: "TestCase") -> str:
        return f"{self.name}, test {test.name!r}" if test.name else f"{self.name}, unnamed test"

    def __test_prefix(self, prefix: str | None) -> str:
        if prefix is not None:
            return prefix
        return "" if type(self).is_core_template(str(self.name)) else str(self)

    @classmethod
    def run_test_program(cls, text: str, *, title: str = "test", prefix: str = "",
                         expect_sat_by_default: bool = False, timeout: float | None = None,
                         base_path: Path | None = None) -> None:
        """Run the test program `text` (rules and expectations), preceded by `prefix` (rules and templates, without
        expectations); raise `Template.TestFailure` with `title` if it fails.

        `timeout` (in seconds, None for no limit) applies unless the test has `__timeout__`: a test with a time limit
        runs in a worker process, which is stopped if the test does not finish in time (also while grounding).
        Relative paths of `__input_file__` are relative to `base_path` (by default, the current directory).
        """
        job = cls.prepare_test(text, title=title, prefix=prefix, expect_sat_by_default=expect_sat_by_default,
                               timeout=timeout, base_path=base_path)
        if job.timeout is None and not job.scripts:
            check_test(job)
            return
        failure = run_tests_in_workers([job], workers=1)[0]
        if failure is not None:
            raise failure

    @classmethod
    def prepare_test(cls, text: str, *, title: str = "test", prefix: str = "", expect_sat_by_default: bool = False,
                     timeout: float | None = None, base_path: Path | None = None) -> "TestJob":
        """The test program `text` ready to be checked (see `run_test_program`): parsed, with its input files read
        and its templates expanded; raise `Template.TestFailure` if it is malformed or an input file is missing."""
        def fail(message: str, kind: str, expected=()) -> NoReturn:
            raise TestFailure(f"{title}: {message}\n--- program ---\n{text}", kind=kind,
                              expected=tuple(str(x) for x in expected))

        try:
            parsed = cls._parse_test(text)
        except ValueError as error:
            fail(str(error), "malformed")
        expectations = parsed.expectations
        if not expectations:
            if not expect_sat_by_default:
                fail("no expectation: add some " + ", ".join(cls.EXPECTATIONS), "malformed")
            expectations = (("__expect__", (clingo.Function("sat"),)),)
        if parsed.timeout is not None:
            timeout = parsed.timeout
        inputs = []
        for path in parsed.input_files:
            file = Path(path) if Path(path).is_absolute() else (base_path or Path.cwd()) / path
            try:
                inputs.append((path, file.read_text()))
            except OSError as error:
                fail(f"cannot read the input file {file}: {error.strerror or error}", "__input_file__", [file])
        # the rules of the test start in the base part, wherever the prefix ends
        expansion = cls.expand(SymbolicProgram.parse(prefix + "\n#program base.\n" + str(parsed.rules)))
        program, theories, options = expansion.program, expansion.theories, expansion.theory_options
        statements = list(program)
        for _, content in inputs:  # input files are checked by clingo, when they cannot be parsed here
            try:
                statements.extend(SymbolicProgram.parse(content))
            except Exception:
                pass
        statements = [rule for rule in statements if not rule.disabled]
        if len(theories) > 1:
            fail(f"a test can use one theory, but it needs {', '.join(theories)}", "__theory__", theories)
        if not theories and any(rule.has_theory_atoms for rule in statements) and \
                not any(rule.ast_type == clingo.ast.ASTType.TheoryDefinition for rule in statements):
            fail("the program has theory atoms, but no theory: add __theory__(dl), __theory__(clingcon) or "
                 "__theory__(lpx)", "__theory__")
        incremental = any(rule.ast_type == clingo.ast.ASTType.Program and
                          str(rule).split()[1].split('(')[0] in ("step", "check") for rule in statements)
        max_steps = cls.MAX_TEST_STEPS if parsed.max_steps is None else parsed.max_steps
        if parsed.preferred:
            if not any(rule.ast_type == clingo.ast.ASTType.Heuristic for rule in statements):
                fail("__preferred__ needs #heuristic directives (as #heuristic p(X). [1,false], or "
                     "@dumbo/subset-minimal)", "malformed")
            for unsupported, found in (
                    ("weak constraints", any(rule.ast_type == clingo.ast.ASTType.Minimize or
                                             rule.is_weak_constraint for rule in statements)),
                    ("theories", bool(theories)), ("incremental programs", incremental)):
                if found:
                    fail(f"__preferred__ is not supported with {unsupported}", "malformed")
        if not incremental:
            for name, kind in (("__max_steps__", parsed.max_steps is not None),
                               ("__expect_horizon__", any(e == "__expect_horizon__" for e, _ in expectations))):
                if kind:
                    fail(f"{name} is for incremental programs (with #program step(t). or #program check(t).)",
                         "malformed")
        else:
            for name, arguments in expectations:
                if name == "__expect_horizon__" and arguments[0].number > max_steps:
                    fail(f"__expect_horizon__({arguments[0].number}) is beyond __max_steps__ ({max_steps})",
                         "malformed")
            uses_query = any(predicate.name == "query" and predicate.arity == 1
                             for rule in statements for predicate in rule.predicates)
            declares_query = any(rule.ast_type == clingo.ast.ASTType.External and
                                 str(rule).startswith("#external query(") for rule in statements)
            if uses_query and not declares_query:
                fail("query/1 is used, but not declared by #external query(t). in the check(t) part", "malformed")
        return TestJob(
            title=title,
            text=text,
            program=str(program),
            inputs=tuple(inputs),
            expectations=tuple((name, tuple(str(argument) for argument in arguments))
                               for name, arguments in expectations),
            projection=parsed.projection,
            timeout=timeout,
            max_answer_sets=cls.MAX_TEST_ANSWER_SETS,
            max_steps=max_steps if incremental else None,
            theory=theories[0] if theories else None,
            theory_options=options,
            constants=parsed.constants,
            preferred=parsed.preferred,
            # __preferred__ needs the domain heuristic
            clingo_options=tuple(option for option in expansion.clingo_options
                                 if not (parsed.preferred and option.startswith("--heuristic="))),
            scripts=any(scripts_of(content) for content in [str(program)] + [content for _, content in inputs]),
            trust_scripts=cls.TRUST_SCRIPTS,
        )

    @staticmethod
    def with_resolved_input_files(program: SymbolicProgram, base_path: Path) -> SymbolicProgram:
        """The program with the relative paths of its `__input_file__` facts made relative to `base_path` (e.g. the
        directory of the file of the program), so that it can be joined with programs from other directories."""
        def resolved(rule):
            if rule.disabled or not rule.is_normal_rule or not rule.is_fact or \
                    rule.head_atom.predicate_name != "__input_file__" or rule.head_atom.predicate_arity != 1:
                return rule
            argument = rule.head_atom.arguments[0]
            if not argument.is_string() or Path(argument.string_value()).is_absolute():
                return rule
            path = base_path / argument.string_value()
            return SymbolicRule.parse(f"__input_file__({clingo.String(str(path))}).")

        return SymbolicProgram.of(resolved(rule) for rule in program)

    @property
    def example_test(self) -> "TestCase":
        """The example of the template, as a test: it must have an answer set, and meet its expectations if any."""
        return TestCase(self.metadata.example, "example")

    def run_tests(self, *, prefix: str | None = None) -> None:
        """Run the example (see `example_test`) and the tests of the template (see `run_test` for `prefix`)."""
        self.run_test(self.example_test, expect_sat_by_default=True, prefix=prefix)
        for test in self.metadata.tests:
            self.run_test(test, prefix=prefix)

    def lint(self) -> tuple[str, ...]:
        """Problems with the metadata of the template (empty if none)."""
        res = []
        if not self.documentation:
            res.append("missing __doc__")
        if self.metadata.topic not in self.TOPICS:
            res.append(f"topic {self.metadata.topic!r} is not one of {self.TOPICS}")
        if not self.metadata.example:
            res.append("missing __example__")
        names = [test.name for test in self.metadata.tests if test.name]
        for name in sorted(set(name for name in names if names.count(name) > 1)):
            res.append(f"duplicate test {name!r}")
        tested = False
        for index, test in enumerate((self.example_test,) + self.metadata.tests):
            label = "__example__" if index == 0 else f"test {test.name!r}" if test.name else f"test #{index}"
            if index == 0 and not test.program:
                continue
            try:
                has_expectations = bool(self._parse_test(test.program).expectations)
                tested = tested or has_expectations
                if not has_expectations and index > 0:
                    res.append(f"{label} has no expectation")
            except ValueError as error:
                res.append(f"{label}: {error}")
        if not tested:
            res.append("missing tests: add expectations to __example__, or a __test__ block")
        declared = set((predicate.name, predicate.arity) for predicate in self.metadata.interface
                       if not predicate.name.startswith('__') and predicate.role != "variable")
        actual = set((predicate.name, predicate.arity) for predicate in self.predicates())
        if any(not rule.disabled and rule.ast_type == clingo.ast.ASTType.External and
               str(rule).startswith("#external query(") for rule in self.program):
            actual.discard(("query", 1))  # the external of incremental solving, set by the solver
        for name, arity in sorted(actual - declared):
            res.append(f"{name}/{arity} is used but not declared by __input__ or __output__")
        for name, arity in sorted(declared - actual):
            res.append(f"{name}/{arity} is declared but not used")
        roles = collections.Counter((predicate.name, predicate.arity, predicate.role)
                                    for predicate in self.metadata.interface)
        for (name, arity, role), count in sorted(roles.items()):
            if count > 1:
                res.append(f"{name}/{arity} is declared twice by __{role}__")
        inputs = set((name, arity) for name, arity, role in roles if role == "input")
        outputs = set((name, arity) for name, arity, role in roles if role == "output")
        derived = set((predicate.name, predicate.arity) for rule in self.program for predicate in rule.head_predicates)
        declared_variables = set((variable.name, variable.arity) for variable in self.metadata.variables)
        constants = set(name for rule in self.program for name in rule.constant_names)
        own_theory = any(rule.ast_type == clingo.ast.ASTType.TheoryDefinition for rule in self.program)
        variables = set((variable.name, variable.arity) for rule in self.program for variable in rule.theory_variables
                        if not variable.name.startswith('__') and not (variable.arity == 0 and variable.name in constants)
                        and not (own_theory and not self.theories))
        for name, arity in sorted(variables - declared_variables):
            res.append(f"{name}/{arity} is a theory variable not declared by __variable__")
        for name, arity in sorted(declared_variables - variables):
            res.append(f"{name}/{arity} is declared by __variable__ but not used in theory atoms")
        for conflict in resolve(self.clingo_options)[1]:
            res.append(f"conflicting clingo options, left to the default: {conflict}")
        if len(self.theories) > 1:
            res.append(f"the template needs the theories {', '.join(self.theories)}, but a test can use only one")
        if not self.theories and not own_theory and any(rule.has_theory_atoms for rule in self.program):
            res.append("theory atoms without a theory: add __theory__(dl), __theory__(clingcon) or __theory__(lpx)")
        for name, arity in sorted((outputs & actual) - derived):
            res.append(f"{name}/{arity} is declared by __output__ but the template never derives it")
        for name, arity in sorted((inputs & derived) - outputs):
            res.append(f"{name}/{arity} is declared by __input__ but the template derives it "
                       f"(declare it by __output__ too if the template extends it)")
        return tuple(res)


@dataclasses.dataclass(frozen=True)
class TestJob:
    """A test ready to be checked (see `TemplateTesting.prepare_test`): plain data, so that it can be sent to a worker
    process."""
    title: str
    text: str  # the test as written, for the messages
    program: str  # the expanded program
    inputs: tuple[tuple[str, str], ...]  # (path, content) of the input files
    expectations: tuple[tuple[str, tuple[str, ...]], ...]  # (name, arguments as text)
    projection: frozenset[str] | None
    timeout: float | None
    max_answer_sets: int
    max_steps: int | None = None  # None for a program that is not incremental
    theory: str | None = None  # the theory solving the theory atoms (see `theories.THEORIES`)
    theory_options: tuple[str, ...] = ()  # its options, as `--strict`
    constants: tuple[tuple[str, str], ...] = ()  # (name, value), as clingo's -c name=value
    preferred: bool = False  # whether only the preferred answer sets count (see `__preferred__`)
    clingo_options: tuple[str, ...] = ()  # the suggested options of the search (see `clingo_options`)
    scripts: bool = False  # whether the program or the input files have #script blocks (run in a worker process)
    trust_scripts: bool = False  # whether any script can run, not only the harmless ones (see `scripts`)


class _HeuristicAtoms(clingo.Observer):
    """The program atoms of the ground #heuristic directives."""

    def __init__(self) -> None:
        self.atoms: set[int] = set()

    def heuristic(self, atom: int, type_, bias: int, priority: int, condition) -> None:
        self.atoms.add(atom)


def check_test(job: TestJob, progress: Callable[[str], None] | None = None) -> None:
    """Check a test (see `TemplateTesting.run_test_program`); raise `TestFailure` if it fails. `progress` is told
    when grounding starts ("grounding") and ends ("solving")."""
    title, text, projection, timeout = job.title, job.text, job.projection, job.timeout
    expectations = tuple((name, tuple(clingo.parse_term(argument) for argument in arguments))
                         for name, arguments in job.expectations)
    deadline = None if timeout is None else time.monotonic() + timeout

    def fail(message: str, kind: str, expected=(), found=(), sample: tuple[str, ...] | None = None) -> NoReturn:
        raise TestFailure(f"{title}: {message}\n--- program ---\n{text}", kind=kind,
                          expected=tuple(str(x) for x in expected), found=tuple(str(x) for x in found),
                          sample=sample)

    if not job.trust_scripts:
        for source, content in (("the program", job.program), *((f"the input file {path}", content)
                                                                  for path, content in job.inputs)):
            for reason in unsafe_scripts(content):
                fail(f"{source} has a #script that may not be harmless ({reason}): scripts run code, so tests run "
                     f"only those in a small subset of Python (see dumbo_asp.primitives.scripts), unless trusted "
                     f"with Template.TRUST_SCRIPTS = True (dumbo-asp test --trust-scripts)", "__script__", [reason])
    if job.scripts:  # in a worker process (see `scripts`)
        SandboxedPython.install(trusted=job.trust_scripts)
    try:
        control = clingo.Control(["--models=0", "--opt-mode=optN", "--warn=none", *job.clingo_options,
                                  *(["--heuristic=Domain"] if job.preferred else []),
                                  *(f"--const={name}={value}" for name, value in job.constants)])
    except RuntimeError as error:
        fail(f"clingo does not accept the options {' '.join(job.clingo_options)}: {error}", "__clingo_option__",
             job.clingo_options)
    heuristic_atoms = _HeuristicAtoms()
    if job.preferred:
        control.register_observer(heuristic_atoms)
    theory = None
    if job.theory is not None:
        try:
            theory = load_theory(job.theory)
            configure(theory, job.theory, job.theory_options)
        except (TheoryNotInstalled, ValueError) as error:
            fail(str(error), "__theory__", [job.theory, *job.theory_options])
        theory.register(control)
    add_program(control, theory, job.program)
    for path, content in job.inputs:
        try:
            add_program(control, theory, content)
        except RuntimeError:
            fail(f"the input file {path} is not a valid program", "__input_file__", [path])

    def solve(on_model, assumptions=()) -> None:
        """Solve within the deadline (failing with the best cost found otherwise)."""
        best: list[list[int]] = []

        def callback(model: clingo.Model) -> bool:
            if model.cost:
                best.append(list(model.cost))
            return on_model(model)

        if deadline is None:
            control.solve(on_model=callback, assumptions=list(assumptions))
            return
        with control.solve(on_model=callback, assumptions=list(assumptions), async_=True) as handle:
            if handle.wait(max(0.0, deadline - time.monotonic())):
                return
            handle.cancel()
        found = f" (best cost found: {best[-1]})" if best else ""
        fail(f"timeout: not finished in {timeout} seconds{found}", "__timeout__", [timeout],
             [best[-1]] if best else [])

    def ground(parts) -> None:
        if progress is not None:
            progress("grounding")
        control.ground(parts)
        if theory is not None:
            theory.prepare(control)
        if progress is not None:
            progress("solving")
        if deadline is not None and time.monotonic() > deadline:
            fail(f"timeout: grounding took more than {timeout} seconds", "__timeout__", [timeout])

    incremental = job.max_steps is not None
    horizon: int | None = None  # the first horizon with an answer set, for incremental programs
    if not incremental:
        ground([("base", [])])
    else:  # as clingo's incmode
        for step in range(cast(int, job.max_steps) + 1):
            if step == 0:
                ground([("base", []), ("check", [clingo.Number(0)])])
            else:
                control.release_external(clingo.Function("query", [clingo.Number(step - 1)]))
                ground([("step", [clingo.Number(step)]), ("check", [clingo.Number(step)])])
            control.assign_external(clingo.Function("query", [clingo.Number(step)]), True)
            satisfiable: list[bool] = []

            def probe(model: clingo.Model, satisfiable=satisfiable) -> bool:
                satisfiable.append(True)
                return False

            solve(probe)
            if satisfiable:
                horizon = step
                break
    at_horizon = f" at horizon {horizon}" if horizon is not None else ""
    up_to_horizon = f" up to horizon {job.max_steps}" if incremental else ""

    def hidden(symbol: clingo.Symbol) -> bool:
        """Whether the atom is not part of the models when there is no projection."""
        return symbol.name.startswith("__") or incremental and symbol.name == "query" and len(symbol.arguments) == 1

    def projected(atoms, names) -> frozenset[clingo.Symbol]:
        if names is None:
            return frozenset(atom for atom in atoms if not hidden(atom))
        return frozenset(atom for atom in atoms if atom.name in names)

    def compared(arguments) -> frozenset[str] | None:
        """The predicates compared by __expect_model__ and __expect_(no_)answer_set__."""
        return ((projection or frozenset()) | frozenset(argument.name for argument in arguments)) or None

    def as_text(atoms) -> tuple[str, ...]:
        return tuple(sorted(str(atom) for atom in atoms))

    def facts(atoms) -> str:
        return ' '.join(sorted(str(atom) + '.' for atom in atoms)) or "(none)"

    # with __preferred__, the preferred assignments of the atoms in #heuristic are computed by clingo (domRec), and
    # the answer sets with one of them are enumerated (clingo gives one answer set for each assignment)
    marked: list[clingo.Symbol] = []
    preferred: set[frozenset[clingo.Symbol]] = set()
    if job.preferred:
        marked = [atom.symbol for atom in control.symbolic_atoms if atom.literal in heuristic_atoms.atoms]
        solve_configuration = control.configuration.solve
        assert isinstance(solve_configuration, clingo.Configuration)
        solve_configuration.enum_mode = "domRec"

        def on_preferred_model(model: clingo.Model) -> bool:
            preferred.add(frozenset(atom for atom in marked if model.contains(atom)))
            return True

        solve(on_preferred_model)
        solve_configuration.enum_mode = "auto"  # the domain heuristic does not change the answer sets

    # answer sets are enumerated until the expectations are decided, up to MAX_TEST_ANSWER_SETS
    kinds = set(name for name, _ in expectations)
    # answer sets compared on the values of theory variables are checked on the enumerated answer sets
    # (also with __preferred__: a solve with assumptions finds the preferred answer sets among those with them)
    by_values = theory is not None and any(VALUE_PREDICATE in (compared(arguments) or ())
                                           for name, arguments in expectations
                                           if name in ("__expect_answer_set__", "__expect_no_answer_set__")) or \
        job.preferred and bool(kinds & {"__expect_answer_set__", "__expect_no_answer_set__"})
    # the objectives of clingcon (&minimize, &maximize) are optimized by branch and bound: each model improves the
    # previous one (its cost is the theory symbol __csp_cost), so all models are needed, and only the best count
    theory_objective = job.theory == "clingcon" and any(
        re.search(r"&(minimi[sz]e|maximi[sz]e)\b", text) for text in [job.program] + [c for _, c in job.inputs])
    # clingcon gives an answer set for each assignment: unless values are compared, enumerate one per Boolean part
    values_compared = VALUE_PREDICATE in (projection or ()) or any(
        name == "__expect_value__" or any(argument.type == clingo.SymbolType.Function and
                                          argument.name == VALUE_PREDICATE for argument in arguments)
        for name, arguments in expectations)
    project_on_atoms = job.theory == "clingcon" and not values_compared
    enough: int | None = None
    if not by_values and not theory_objective and not kinds & {
            "__expect_model__", "__expect_true__", "__expect_false__", "__expect_possible__", "__expect_value__"}:
        enough = 1
        for name, arguments in expectations:
            if name == "__expect_models__":
                if len(arguments) == 1:
                    enough = max(enough, arguments[0].number + 1)
                elif arguments[1].type == clingo.SymbolType.Supremum:
                    enough = max(enough, arguments[0].number)
                else:
                    enough = max(enough, arguments[1].number + 1)
    answer_sets: list[frozenset[clingo.Symbol]] = []
    models: set[frozenset[clingo.Symbol]] = set()
    costs: set[tuple[int, ...]] = set()
    truncated = False

    best_theory_cost: list[tuple[int, ...]] = []

    def on_model(model: clingo.Model) -> bool:
        nonlocal truncated
        if model.cost and not model.optimality_proven:
            return True  # with weak constraints, only optimal models count
        if job.preferred and frozenset(atom for atom in marked if model.contains(atom)) not in preferred:
            return True
        atoms = frozenset(model.symbols(atoms=True))
        if theory is not None:
            atoms |= value_atoms(theory, model)
        if theory_objective:
            cost = next((tuple(int(level) for level in symbol.arguments[0].string.split(','))
                         for symbol in model.symbols(theory=True) if symbol.name == "__csp_cost"), ())
            if best_theory_cost and cost > best_theory_cost[0]:
                return True
            if not best_theory_cost or cost < best_theory_cost[0]:
                best_theory_cost[:] = [cost]
                answer_sets.clear()
                models.clear()
        if len(answer_sets) == job.max_answer_sets:
            truncated = True
            return False
        answer_sets.append(atoms)
        models.add(projected(atoms, projection))
        costs.add(tuple(model.cost))
        return enough is None or len(models) < enough

    if project_on_atoms:
        with control.backend() as backend:
            backend.add_project([symbolic_atom.literal for symbolic_atom in control.symbolic_atoms])
        solve_configuration = control.configuration.solve
        assert isinstance(solve_configuration, clingo.Configuration)
        solve_configuration.project = "project"
    if not incremental or horizon is not None:
        solve(on_model)
    optimum = next(iter(costs)) if costs else None
    cap = f" (more than {job.max_answer_sets} answer sets: the enumeration stopped at " \
          f"MAX_TEST_ANSWER_SETS)" if truncated else ""

    def sample(atoms=None, names=projection) -> tuple[str, ...] | None:
        if atoms is None:
            atoms = answer_sets[0] if answer_sets else None
        return None if atoms is None else as_text(projected(atoms, names))

    def undecided(name: str, expected) -> NoReturn:
        fail(f"{name} cannot be decided{cap}: restrict the test", name, expected, (), sample())

    def same_cost(expected: tuple[int, ...], found: tuple[int, ...]) -> bool:
        if not expected or not found:  # no ground weak constraint: cost 0 at every level
            return all(level == 0 for level in expected + found)
        return expected == found

    def answer_set_with(atoms: frozenset[clingo.Symbol], names) -> tuple[str, tuple[int, ...]]:
        """Whether some optimal answer set restricted to `names` is exactly `atoms`: "yes", "no" or "worse" (an
        answer set exists, but it is not optimal; its cost is returned)."""
        ground = [symbolic_atom.symbol for symbolic_atom in control.symbolic_atoms
                  if (not hidden(symbolic_atom.symbol) if names is None else
                      symbolic_atom.symbol.name in names)]
        if not atoms <= set(ground):
            return "no", ()
        found: list[tuple[int, ...]] = []

        def on_forced_model(model: clingo.Model) -> bool:
            if model.cost and not model.optimality_proven:
                return True
            found.append(tuple(model.cost))
            return False

        solve_options = control.configuration.solve
        assert isinstance(solve_options, clingo.Configuration)
        solve_options.models = "1"
        solve(on_forced_model, [(atom, True) for atom in atoms] +
              [(atom, False) for atom in ground if atom not in atoms])
        if not found:
            return "no", ()
        if optimum is not None and found[0] != optimum:
            return "worse", found[0]
        return "yes", found[0]

    for name, arguments in expectations:
        if name == "__expect__" and str(arguments[0]) == "unsat":
            if answer_sets:
                fail(f"expected UNSAT, found {facts(projected(answer_sets[0], projection))}{at_horizon}", name,
                     ["unsat"], ["sat"], sample())
            continue
        if name == "__expect_models__":
            count = len(models)
            exact = not truncated and not (enough is not None and count >= enough)  # else a lower bound
            found_text = str(count) if exact else f"at least {count}"
            low = arguments[0].number
            high = None if len(arguments) == 2 and arguments[1].type == clingo.SymbolType.Supremum else \
                arguments[-1].number
            expected_text = str(low) if len(arguments) == 1 else f"{low}..{'#sup' if high is None else high}"
            if high is not None and count > high or exact and count < low:
                fail(f"expected {expected_text} models, found {found_text}{cap}", name, [expected_text],
                     [found_text], sample())
            if not exact and (count < low or high is not None):  # only after MAX_TEST_ANSWER_SETS
                undecided(name, [expected_text])
            continue
        if name == "__expect_no_answer_set__":
            names = compared(arguments)
            if by_values:
                if any(projected(answer_set, names) == frozenset(arguments) for answer_set in answer_sets):
                    fail(f"expected no answer set {facts(arguments)}, but there is one", name,
                         as_text(arguments), as_text(arguments), as_text(arguments))
                if truncated:
                    undecided(name, as_text(arguments))
                continue
            outcome, _ = answer_set_with(frozenset(arguments), names) if answer_sets else ("no", ())
            if outcome == "yes":
                fail(f"expected no answer set {facts(arguments)}, but there is one", name,
                     as_text(arguments), as_text(arguments), as_text(arguments))
            continue
        if name == "__expect_horizon__":
            if horizon != arguments[0].number:
                found_horizon = str(horizon) if horizon is not None else f"none up to {job.max_steps}"
                fail(f"expected horizon {arguments[0].number}, found {found_horizon}", name, [arguments[0]],
                     [found_horizon], sample())
            continue
        if not answer_sets:
            fail(f"expected SAT, found UNSAT{up_to_horizon} ({name})", name, ["sat"], ["unsat"])
        if name == "__expect_model__":
            names = compared(arguments)
            expected = frozenset(arguments)
            for answer_set in answer_sets:
                found = projected(answer_set, names)
                if found != expected:
                    fail(f"expected {facts(expected)}\nfound    {facts(found)}{cap}", name, as_text(expected),
                         as_text(found), as_text(found))
            if truncated:
                undecided(name, as_text(expected))
        elif name in ("__expect_true__", "__expect_value__"):
            if name == "__expect_value__":
                arguments = (clingo.Function(VALUE_PREDICATE, list(arguments)),)
            for atom in arguments:
                for answer_set in answer_sets:
                    if atom not in answer_set:
                        if name == "__expect_value__":
                            found_values = [value for value in answer_set if value.name == VALUE_PREDICATE and
                                            value.arguments[0] == atom.arguments[0]]
                            found_text = ', '.join(str(value) for value in found_values) or "no value"
                            fail(f"expected {atom} in every answer set{cap}, found {found_text}", name, [atom],
                                 found_values, sample(answer_set, (projection or frozenset()) | {VALUE_PREDICATE}))
                        fail(f"expected {atom} in every answer set{cap}", name, [atom], [], sample(answer_set))
            if truncated:
                undecided(name, as_text(arguments))
        elif name == "__expect_false__":
            for atom in arguments:
                for answer_set in answer_sets:
                    if atom in answer_set:
                        fail(f"expected {atom} in no answer set{cap}", name, [atom], [atom], sample(answer_set))
            if truncated:
                undecided(name, as_text(arguments))
        elif name == "__expect_possible__":
            for atom in arguments:
                if all(atom not in answer_set for answer_set in answer_sets):
                    if truncated:
                        undecided(name, [atom])
                    fail(f"expected {atom} in some answer set", name, [atom], [], sample())
        elif name == "__expect_cost__":
            expected_cost = tuple(argument.number for argument in arguments)
            if not all(same_cost(expected_cost, cost) for cost in costs):
                found_costs = [list(cost) for cost in sorted(costs)]
                fail(f"expected cost {list(expected_cost)}, found {', '.join(str(c) for c in found_costs)}",
                     name, [list(expected_cost)], found_costs, sample())
        elif name == "__expect_answer_set__":
            names = compared(arguments)
            if by_values:
                if not any(projected(answer_set, names) == frozenset(arguments) for answer_set in answer_sets):
                    if truncated:
                        undecided(name, as_text(arguments))
                    fail(f"expected an answer set {facts(arguments)}, found none\nfor example "
                         f"{facts(sample(names=names) or ())}", name, as_text(arguments), [], sample(names=names))
                continue
            outcome, cost = answer_set_with(frozenset(arguments), names)
            if outcome == "no":
                example = facts(sample(names=names) or ())
                fail(f"expected an answer set {facts(arguments)}, found none\nfor example {example}", name,
                     as_text(arguments), [], sample(names=names))
            if outcome == "worse":
                fail(f"expected an optimal answer set {facts(arguments)}, found one of cost {list(cost)} "
                     f"instead of {list(optimum or ())}", name, as_text(arguments), [], sample(names=names))



WORKER_GRACE_SECONDS = 1.0
"""How long after its timeout a worker is stopped: a test that overruns its timeout while solving fails by itself
(with the best cost found), so stopping the worker is needed only while grounding."""


WORKER_EXIT_SECONDS = 5.0
"""How long a worker with no more jobs is given to exit by itself, before it is stopped."""


def _worker_main(connection) -> None:
    """The loop of a worker process: check the jobs received, until None."""
    connection.send(("ready",))
    while True:
        job = connection.recv()
        if job is None:
            return
        try:
            check_test(job, progress=lambda phase: connection.send(("phase", phase)))
            connection.send(("done", None))
        except TestFailure as failure:
            connection.send(("done", ("failure", str(failure), failure.kind, failure.expected, failure.found,
                                      failure.sample)))
        except Exception as error:  # errors in the test programs
            connection.send(("done", ("error", str(error) or type(error).__name__)))


def run_tests_in_workers(jobs: list[TestJob], *, workers: int) -> list[Exception | None]:
    """Check the jobs in (at most) `workers` worker processes, in parallel: for each job, None if it passed, a
    `TestFailure`, or a `RuntimeError` for an error in the test program. A job with a timeout that is still running
    `WORKER_GRACE_SECONDS` after it (e.g. while grounding) is stopped, together with its worker.

    Workers are started with the spawn method: a script calling this (also through `Template.test_program` with
    `jobs` or timeouts) must guard its main code with `if __name__ == "__main__":`.
    """
    context = multiprocessing.get_context("spawn")
    results: list[Exception | None] = [None] * len(jobs)
    finished = [False] * len(jobs)
    pending = collections.deque(range(len(jobs)))
    active: dict[multiprocessing.connection.Connection, dict[str, Any]] = {}  # process, job, deadline, phase

    def start_worker() -> None:
        connection, child_connection = context.Pipe()
        process = context.Process(target=_worker_main, args=(child_connection,), daemon=True)
        process.start()
        child_connection.close()
        active[connection] = {"process": process, "job": None, "deadline": None, "phase": "", "ready": False}

    def stop_worker(connection, *, wait: float = 0.0) -> None:
        """Stop the worker, killing it if it is still alive after `wait` seconds (to exit by itself)."""
        worker = active.pop(connection)
        worker["process"].join(wait)
        if worker["process"].is_alive():
            worker["process"].kill()
        worker["process"].join()
        connection.close()

    def finish(index: int, result: Exception | None) -> None:
        results[index] = result
        finished[index] = True

    def failure(index: int, message: str, kind: str, expected=()) -> TestFailure:
        job = jobs[index]
        return TestFailure(f"{job.title}: {message}\n--- program ---\n{job.text}", kind=kind, expected=expected)

    for _ in range(min(workers, len(jobs))):
        start_worker()
    try:
        while not all(finished):
            now = time.monotonic()
            deadlines = [worker["deadline"] for worker in active.values() if worker["deadline"] is not None]
            wait_for = max(0.0, min(deadlines) - now) if deadlines else None
            for ready in multiprocessing.connection.wait(list(active), timeout=wait_for):
                connection = cast(multiprocessing.connection.Connection, ready)
                worker = active[connection]
                try:
                    message = connection.recv()
                except EOFError:  # the worker died
                    if not worker["ready"]:
                        raise RuntimeError("cannot start a worker process for the tests") from None
                    if worker["job"] is not None:
                        finish(worker["job"], RuntimeError(f"{jobs[worker['job']].title}: the worker process of the "
                                                           f"test stopped unexpectedly"))
                    stop_worker(connection)
                    if pending:
                        start_worker()
                    continue
                if message[0] == "ready":
                    worker["ready"] = True
                elif message[0] == "phase":
                    worker["phase"] = message[1]
                    continue
                elif message[0] == "done":
                    outcome = message[1]
                    if outcome is None:
                        finish(worker["job"], None)
                    elif outcome[0] == "failure":
                        finish(worker["job"], TestFailure(outcome[1], kind=outcome[2], expected=outcome[3],
                                                          found=outcome[4], sample=outcome[5]))
                    else:
                        finish(worker["job"], RuntimeError(outcome[1]))
                    worker["job"] = worker["deadline"] = None
                if pending:
                    index = pending.popleft()
                    connection.send(jobs[index])
                    worker["job"], worker["phase"] = index, "grounding"
                    timeout = jobs[index].timeout
                    worker["deadline"] = None if timeout is None else \
                        time.monotonic() + timeout + WORKER_GRACE_SECONDS
                else:
                    connection.send(None)
                    stop_worker(connection, wait=WORKER_EXIT_SECONDS)
            now = time.monotonic()
            for connection, worker in list(active.items()):
                if worker["deadline"] is not None and now >= worker["deadline"]:
                    timeout = jobs[worker["job"]].timeout
                    finish(worker["job"], failure(worker["job"], f"timeout: not finished in {timeout} seconds "
                                                                 f"(stopped while {worker['phase']})",
                                                  "__timeout__", (str(timeout),)))
                    stop_worker(connection)
                    if pending:
                        start_worker()
    finally:
        for connection in list(active):
            stop_worker(connection)
    return results
