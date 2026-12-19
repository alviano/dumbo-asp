"""Tests and lint of templates: the `__test__` and `__example__` blocks, and their expectations."""
import dataclasses
from typing import TYPE_CHECKING, Any, ClassVar

import clingo

from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.utils import typechecked


@dataclasses.dataclass(frozen=True)
class TestCase:
    """A test of a template: a program that applies the template, and states what it expects with the facts in
    `Template.EXPECTATIONS` (written in the template as `__test__("name"). ... __end_test__.`, with optional
    name)."""
    program: str
    name: str = ""


class TestFailure(AssertionError):
    pass


@dataclasses.dataclass(frozen=True)
class TestOutcome:
    """The outcome of a test, or of the lint of a template (see `Template.test_program`)."""
    template: str  # empty for the tests of the program
    test: str  # "example", "lint", the name of the test, or "#<position>" if it has no name
    failure: str = ""  # empty if the test passed

    @property
    def passed(self) -> bool:
        return not self.failure

    def __str__(self):
        where = f"{self.template}, {self.test}" if self.template else f"program, {self.test}"
        return f"PASS {where}" if self.passed else f"FAIL {where}: {self.failure}"


@typechecked
class TemplateTesting:
    """Tests and lint of a template (a base class of `Template`)."""

    if TYPE_CHECKING:  # provided by Template
        name: Any
        metadata: Any
        documentation: str
        TOPICS: ClassVar[tuple[str, ...]]

        @staticmethod
        def is_core_template(name: str) -> bool: ...

        @staticmethod
        def expand_program(program: SymbolicProgram) -> SymbolicProgram: ...

        def predicates(self) -> tuple[Predicate, ...]: ...

    EXPECTATIONS = ("__expect__", "__expect_model__", "__expect_models__", "__expect_true__", "__expect_false__",
                    "__expect_possible__", "__expect_cost__")
    """The facts stating the expectations of a test block. A model is an answer set (an optimal one, if the program
    has weak constraints) restricted to the projected predicates: the names in `__project__(name, ...)` facts, or
    all predicates not starting with `__` if there is no `__project__`.

    - `__expect__(sat)`, `__expect__(unsat)`: there is some answer set, or none;
    - `__expect_model__(atom, ...)`: in every answer set, the atoms of the predicates in `__project__` and in the
      arguments are exactly the arguments (if neither names a predicate, all predicates not starting with `__` are
      compared, so `__expect_model__.` expects an empty model), and there is some answer set;
    - `__expect_models__(n)`: there are exactly `n` models;
    - `__expect_true__(atom, ...)`, `__expect_false__(atom, ...)`: the atoms are true (false) in every answer set,
      and there is some answer set;
    - `__expect_possible__(atom, ...)`: each atom is true in some answer set;
    - `__expect_cost__(cost, ...)`: the cost of the optimal answer sets, one integer per priority level (highest
      first), and there is some answer set.
    """
    MAX_TEST_ANSWER_SETS = 10_000

    @classmethod
    def _parse_test(cls, program: str) -> tuple[SymbolicProgram, tuple[tuple[str, tuple[clingo.Symbol, ...]], ...],
                                            frozenset[str] | None]:
        """The rules of a test, its expectations, and the projected predicates (None if there is no __project__)."""
        rules, expectations, projection = [], [], None
        for rule in SymbolicProgram.parse(program):
            name = rule.head_atom.predicate_name if not rule.disabled and rule.is_normal_rule else ""
            if not (name.startswith("__expect") and name.endswith("__")) and name != "__project__":
                rules.append(rule)
                continue
            if name not in cls.EXPECTATIONS and name != "__project__":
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

            if name == "__project__":
                check(all(argument.type == clingo.SymbolType.Function and not argument.arguments and
                          argument.positive for argument in arguments), "predicate names")
                projection = (projection or frozenset()) | frozenset(argument.name for argument in arguments)
                continue
            if name == "__expect__":
                check(len(arguments) == 1 and str(arguments[0]) in ("sat", "unsat"), "sat or unsat")
            elif name == "__expect_models__":
                check(len(arguments) == 1 and arguments[0].type == clingo.SymbolType.Number and
                      arguments[0].number >= 0, "one non-negative integer")
            elif name == "__expect_cost__":
                check(all(argument.type == clingo.SymbolType.Number for argument in arguments), "integers")
            else:
                check(all(argument.type == clingo.SymbolType.Function and argument.name for argument in arguments),
                      "atoms")
            expectations.append((name, arguments))
        return SymbolicProgram.of(rules), tuple(expectations), projection

    def run_test(self, test: "TestCase", *, expect_sat_by_default: bool = False, prefix: str | None = None) -> None:
        """Run a test (see `Template.TestCase`); raise `Template.TestFailure` if it fails.

        A test without expectations fails, unless `expect_sat_by_default` (used for the example of the template).
        The test program is preceded by `prefix`: by default nothing for core templates, and the template otherwise.
        """
        if prefix is None:
            prefix = "" if type(self).is_core_template(str(self.name)) else str(self)
        title = f"{self.name}, test {test.name!r}" if test.name else f"{self.name}, unnamed test"
        type(self).run_test_program(test.program, title=title, prefix=prefix,
                                    expect_sat_by_default=expect_sat_by_default)

    @classmethod
    def run_test_program(cls, text: str, *, title: str = "test", prefix: str = "",
                         expect_sat_by_default: bool = False) -> None:
        """Run the test program `text` (rules and expectations), preceded by `prefix` (rules and templates, without
        expectations); raise `Template.TestFailure` with `title` if it fails."""
        def fail(message: str):
            raise TestFailure(f"{title}: {message}\n--- program ---\n{text}")

        try:
            rules, expectations, projection = cls._parse_test(text)
        except ValueError as error:
            fail(str(error))
        if not expectations:
            if not expect_sat_by_default:
                fail("no expectation: add some " + ", ".join(cls.EXPECTATIONS))
            expectations = (("__expect__", (clingo.Function("sat"),)),)
        program = cls.expand_program(SymbolicProgram.parse(prefix + "\n" + str(rules)))

        def projected(atoms, names) -> frozenset[clingo.Symbol]:
            if names is None:
                return frozenset(atom for atom in atoms if not atom.name.startswith("__"))
            return frozenset(atom for atom in atoms if atom.name in names)

        # answer sets are enumerated until the expectations are decided, up to MAX_TEST_ANSWER_SETS
        kinds = set(name for name, _ in expectations)
        enough = None if kinds & {"__expect_model__", "__expect_true__", "__expect_false__",
                                  "__expect_possible__"} else \
            max([1] + [arguments[0].number + 1 for name, arguments in expectations if name == "__expect_models__"])
        answer_sets: list[frozenset[clingo.Symbol]] = []
        models: set[frozenset[clingo.Symbol]] = set()
        costs: set[tuple[int, ...]] = set()
        truncated = False

        def on_model(model: clingo.Model) -> bool:
            nonlocal truncated
            if model.cost and not model.optimality_proven:
                return True  # with weak constraints, only optimal models count
            if len(answer_sets) == cls.MAX_TEST_ANSWER_SETS:
                truncated = True
                return False
            atoms = frozenset(model.symbols(atoms=True))
            answer_sets.append(atoms)
            models.add(projected(atoms, projection))
            costs.add(tuple(model.cost))
            return enough is None or len(models) < enough

        control = clingo.Control(["--models=0", "--opt-mode=optN", "--warn=none"])
        control.add("base", [], str(program))
        control.ground([("base", [])])
        control.solve(on_model=on_model)
        if truncated:
            fail(f"more than {cls.MAX_TEST_ANSWER_SETS} answer sets: restrict the test")

        def facts(atoms) -> str:
            return ' '.join(sorted(str(atom) + '.' for atom in atoms)) or "(none)"

        for name, arguments in expectations:
            if name == "__expect__" and str(arguments[0]) == "unsat":
                if answer_sets:
                    fail(f"expected UNSAT, found {facts(projected(answer_sets[0], projection))}")
                continue
            if name == "__expect_models__":
                if len(models) != arguments[0].number:
                    count = f"at least {len(models)}" if enough is not None and len(models) == enough else \
                        str(len(models))
                    fail(f"expected {arguments[0].number} models, found {count}")
                continue
            if not answer_sets:
                fail(f"expected SAT, found UNSAT ({name})")
            if name == "__expect_model__":
                names = (projection or frozenset()) | frozenset(argument.name for argument in arguments)
                expected = frozenset(arguments)
                for answer_set in answer_sets:
                    found = projected(answer_set, names or None)
                    if found != expected:
                        fail(f"expected {facts(expected)}\nfound    {facts(found)}")
            elif name == "__expect_true__":
                for atom in arguments:
                    if any(atom not in answer_set for answer_set in answer_sets):
                        fail(f"expected {atom} in every answer set")
            elif name == "__expect_false__":
                for atom in arguments:
                    if any(atom in answer_set for answer_set in answer_sets):
                        fail(f"expected {atom} in no answer set")
            elif name == "__expect_possible__":
                for atom in arguments:
                    if all(atom not in answer_set for answer_set in answer_sets):
                        fail(f"expected {atom} in some answer set")
            elif name == "__expect_cost__":
                expected_cost = tuple(argument.number for argument in arguments)
                if costs != {expected_cost}:
                    fail(f"expected cost {list(expected_cost)}, found {', '.join(str(list(cost)) for cost in costs)}")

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
                has_expectations = bool(self._parse_test(test.program)[1])
                tested = tested or has_expectations
                if not has_expectations and index > 0:
                    res.append(f"{label} has no expectation")
            except ValueError as error:
                res.append(f"{label}: {error}")
        if not tested:
            res.append("missing tests: add expectations to __example__, or a __test__ block")
        declared = set((predicate.name, predicate.arity) for predicate in self.metadata.interface
                       if not predicate.name.startswith('__'))
        actual = set((predicate.name, predicate.arity) for predicate in self.predicates())
        for name, arity in sorted(actual - declared):
            res.append(f"{name}/{arity} is used but not declared by __input__ or __output__")
        for name, arity in sorted(declared - actual):
            res.append(f"{name}/{arity} is declared but not used")
        return tuple(res)
