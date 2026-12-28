import dataclasses
import difflib
import hashlib
import re
import threading
from dataclasses import InitVar
from pathlib import Path
from typing import Any, ClassVar, Literal, overload

import clingo
import clingo.ast
from clingo.ast import Sign
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp import utils
from dumbo_asp.primitives import template_cache
from dumbo_asp.primitives.atoms import SymbolicAtom
from dumbo_asp.primitives.clingo_options import Suggestion, resolve, suggestion
from dumbo_asp.primitives.core_template_families import register_families
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.rules import SymbolicRule
from dumbo_asp.primitives.template_catalogue import CatalogueEntry as _CatalogueEntry
from dumbo_asp.primitives.template_catalogue import TemplateCatalogue
from dumbo_asp.primitives.template_testing import TemplateTesting
from dumbo_asp.primitives.template_testing import TestCase as _TestCase
from dumbo_asp.primitives.template_testing import TestFailure as _TestFailure
from dumbo_asp.primitives.template_testing import TestJob as _TestJob
from dumbo_asp.primitives.template_testing import TestOutcome as _TestOutcome
from dumbo_asp.primitives.template_testing import check_test as _check_test
from dumbo_asp.primitives.template_testing import run_tests_in_workers as _run_tests_in_workers
from dumbo_asp.primitives.terms import SymbolicTerm
from dumbo_asp.primitives.theories import theory_names, theory_options
from dumbo_asp.utils import typechecked


class ApplicationIds:
    """Source of the ids of template applications (and of template definitions, for static predicates).

    Without a prefix, every id is a fresh uuid. With a prefix, ids are `<prefix>_1`, `<prefix>_2`, ... in order.
    """

    def __init__(self, prefix: str | None = None):
        if prefix is not None:
            validate("prefix", re.fullmatch(r"[A-Za-z0-9_]+", prefix) is not None, equals=True,
                     help_msg="{message}", message=f"The prefix must contain only letters, digits and underscores: {prefix!r}")
        self.prefix = prefix
        self.counter = 0

    def next(self) -> str:
        """The next id: a fresh uuid, or `<prefix>_<n>` with `n` incremented at each call."""
        if self.prefix is None:
            return utils.uuid()
        self.counter += 1
        return f"{self.prefix}_{self.counter}"


@typechecked
@dataclasses.dataclass(frozen=True)
class Template(TemplateTesting, TemplateCatalogue):
    """A template: a program whose predicates are renamed at each application (see the README)."""

    @dataclasses.dataclass(frozen=True)
    class Name:
        value: str
        key: InitVar[PrivateKey]
        __key = PrivateKey()

        def __post_init__(self, key: PrivateKey):
            self.__key.validate(key)

        @staticmethod
        def parse(name: str) -> "Template.Name":
            term = clingo.String(name)
            return Template.Name(
                value=term.string,
                key=Template.Name.__key,
            )

        def __str__(self):
            return self.value

    @dataclasses.dataclass(frozen=True)
    class PredicateInfo:
        """A predicate of the interface of a template, declared by `__input__` or `__output__`.

        The description is the text for the reader: it starts with `optional` for an optional input, and with the
        names of the arguments, if they are declared."""
        name: str
        arity: int
        role: str
        description: str = ""
        arguments: tuple[str, ...] = ()  # names, or tuples of names as "(Row,Col)"; empty if not declared
        optional: bool = False  # an input the template works without

        def __post_init__(self):
            validate("role", self.role, is_in=["input", "output", "variable"])
            validate("arity", self.arity, min_value=0)
            validate("arguments", len(self.arguments), is_in=[0, self.arity])
            validate("optional", self.optional and self.role != "input", equals=False,
                     help_msg="Only an input can be optional.")

        @property
        def signature(self) -> str:
            """The predicate with the names of its arguments, as `link(From,To)`; `link/2` if they are not declared."""
            return f"{self.name}({','.join(self.arguments)})" if self.arguments else str(self)

        def __str__(self):
            return f"{self.name}/{self.arity}"

    @dataclasses.dataclass(frozen=True)
    class Metadata:
        topic: str = ""
        interface: tuple["Template.PredicateInfo", ...] = ()
        example: str = ""
        tests: tuple[_TestCase, ...] = ()
        theories: tuple[str, ...] = ()  # declared by __theory__
        theory_options: tuple[str, ...] = ()  # declared by __theory__, after the name of the theory
        clingo_options: tuple[Suggestion, ...] = ()  # declared by __clingo_option__

        @property
        def variables(self) -> tuple["Template.PredicateInfo", ...]:
            """The families of theory variables, declared by `__variable__`."""
            return tuple(predicate for predicate in self.interface if predicate.role == "variable")

        @property
        def inputs(self) -> tuple["Template.PredicateInfo", ...]:
            return tuple(predicate for predicate in self.interface if predicate.role == "input")

        @property
        def outputs(self) -> tuple["Template.PredicateInfo", ...]:
            return tuple(predicate for predicate in self.interface if predicate.role == "output")

    TestCase = _TestCase
    TestFailure = _TestFailure
    TestOutcome = _TestOutcome
    CatalogueEntry = _CatalogueEntry

    TOPICS = ("graphs", "closures", "sets and counting", "grids", "Latin squares", "ordering", "scheduling", "planning",
              "optimization", "symmetry breaking", "logic and constraints", "utilities", "debugging")

    name: "Template.Name"
    program: SymbolicProgram
    documentation: str = dataclasses.field(default="")
    metadata: "Template.Metadata" = dataclasses.field(default_factory=lambda: Template.Metadata())
    static_id: str = dataclasses.field(default_factory=lambda: utils.uuid())
    shared_costs: bool = False
    theories: tuple[str, ...] = ()  # the theories needed: declared, and of the templates it applies
    theory_options: tuple[str, ...] = ()  # the options of the theory: declared, and of the templates it applies
    clingo_options: tuple[Suggestion, ...] = ()  # the suggested clingo options: declared, and of applied templates

    @dataclasses.dataclass(frozen=True)
    class Expansion:
        """An expanded program, and what it needs: theories (and their options), and the clingo options suggested
        by it and by the templates it applies (see `clingo_options`), with the conflicts among them."""
        program: SymbolicProgram
        theories: tuple[str, ...] = ()
        theory_options: tuple[str, ...] = ()
        clingo_options: tuple[str, ...] = ()
        clingo_option_conflicts: tuple[str, ...] = ()

        def header(self) -> str:
            """Comments with what the program needs, to run it with clingo (empty if nothing is needed)."""
            lines = [f"% theory: {', '.join(self.theories)}" + (f" ({' '.join(self.theory_options)})"
                                                                if self.theory_options else "")] \
                if self.theories else []
            if self.clingo_options:
                lines.append(f"% clingo options: {' '.join(self.clingo_options)}")
            lines.extend(f"% conflicting clingo options (left to the default): {conflict}"
                         for conflict in self.clingo_option_conflicts)
            return '\n'.join(lines)

    __core_templates: ClassVar[dict[str, "Template"] | None] = None
    __core_ready: ClassVar[bool] = False  # the table is complete
    __core_lock: ClassVar[threading.RLock] = threading.RLock()  # held while it is loaded or built
    __core_templates_directory = Path(__file__).parent.parent / "templates"
    __core_templates_files = [f"{name}.template.asp" for name in [
        "dumbo",
        "binary_relations",
        "sets",
        "ordering",
        "graphs",
        "grids",
        "scheduling",
        "planning",
        "symmetry_breaking",
        "optimization",
        "constraints",
        "theories",
    ]]
    __METADATA_PREDICATES = ("__topic__", "__input__", "__output__", "__variable__", "__theory__", "__clingo_option__",
                             "__example__",
                             "__test__")
    APPLICATION_TERM_PREFIX = "__application_"
    __core_digest: ClassVar[str | None] = None


    @staticmethod
    def __init_core_templates():
        """Load the core templates once: from the cache, else built. Safe from threads: while one thread builds them,
        the others wait for the whole table (the building thread itself sees the part already built: the templates of
        the files apply the earlier ones); a build that fails leaves no table, and the next call builds again."""
        if Template.__core_ready:
            return
        with Template.__core_lock:
            if Template.__core_ready or Template.__core_templates is not None:  # loaded, or being built by this thread
                return
            try:
                Template.__build_core_templates()
            except BaseException:
                Template.__core_templates = None
                raise
            Template.__core_ready = True

    @staticmethod
    def __build_core_templates():
        cached = template_cache.load(Template.core_templates_cache_file())
        if cached is not None:
            Template.__core_templates = cached
            return
        templates: dict[str, Template] = {}
        Template.__core_templates = templates
        ids = ApplicationIds("dumbo")

        def register(template: str, documentation: str = "", *, topic: str, example: str,
                     interface: tuple[tuple[str, int, str, str], ...] = (), tests: tuple[str, ...] = ()):
            """Register a core template; `example` and `tests` are the programs of the blocks."""
            name, program = template.strip().split('\n', maxsplit=1)
            name = f"@dumbo/{name}"
            assert name not in templates
            templates[name] = Template(
                Template.Name.parse(name),
                Template.expand_program(SymbolicProgram.parse(program.strip())),
                documentation,
                Template.Metadata(
                    topic=topic,
                    interface=tuple(Template.PredicateInfo(*predicate) for predicate in interface),
                    example=example,
                    tests=tuple(Template.TestCase(test) for test in tests),
                ),
                static_id=ids.next(),
            )

        register_families(register)

        for file in Template.__core_templates_files:
            with open(Template.__core_templates_directory / file) as templates_file:
                Template.__expand_program(SymbolicProgram.parse(templates_file.read()), ids=ids,
                                          register_templates=True)
        template_cache.save(Template.core_templates_cache_file(), templates)

    @staticmethod
    def __templates() -> dict[str, "Template"]:
        """The core templates, loaded if needed."""
        Template.__init_core_templates()
        assert Template.__core_templates is not None
        return Template.__core_templates

    @staticmethod
    def core_templates_cache_file() -> Path | None:
        """The file caching the expanded core templates, or None if caching is disabled (`DUMBO_ASP_NO_CACHE`).

        The folder is `DUMBO_ASP_CACHE_DIR` if set, else `dumbo-asp` in the user cache folder. The name depends on a
        digest of the sources of the package, of the core template files and of the clingo version, so any change
        produces a new cache.
        """
        return template_cache.cache_file([Template.__core_templates_directory / file
                                          for file in Template.__core_templates_files])

    @staticmethod
    def core_template(name: str) -> "Template":
        """The core template with the given name (e.g. `@dumbo/transitive closure`); raise `KeyError` if missing."""
        return Template.__templates()[name]

    @staticmethod
    def is_core_template(name: str) -> bool:
        """Whether there is a core template with the given name."""
        return name in Template.__templates()

    @staticmethod
    def core_templates() -> int:
        """The number of core templates."""
        return len(Template.__templates())

    @staticmethod
    def core_template_names() -> tuple[str, ...]:
        """The names of the core templates, in order of definition."""
        return tuple(Template.__templates().keys())

    @staticmethod
    def core_templates_as_parsable_string() -> str:
        """The core templates (already expanded) as `__template__(...)` blocks, in a string accepted by
        `SymbolicProgram.parse`."""
        return '\n'.join(str(value) for value in Template.__templates().values())

    @staticmethod
    def __mapping_of(atom: SymbolicAtom) -> dict[str, Predicate]:
        mapping = {}
        for argument in atom.arguments[1:]:
            validate("mapping args", argument.is_function(), equals=True)
            validate("mapping args", argument.function_name, equals='')
            validate("mapping args", argument.function_arity, equals=2)
            validate("mapping args", argument.arguments[0].is_function(), equals=True)
            validate("mapping args", argument.arguments[0].function_arity, max_value=1)
            validate("mapping args", argument.arguments[1].is_function(), equals=True)
            validate("mapping args", argument.arguments[1].function_arity, equals=0)
            key = str(argument.arguments[0].function_name)
            if argument.arguments[0].function_arity == 1:
                validate("mapping args", argument.arguments[0].arguments[0].is_int(), equals=True)
                key += "/" + str(argument.arguments[0].arguments[0])
            mapping[key] = Predicate.parse(argument.arguments[1].function_name)
        return mapping

    @staticmethod
    def __read_metadata(atom: SymbolicAtom, metadata: dict) -> None:
        name = atom.predicate_name
        arguments = atom.arguments
        if name == "__topic__":
            validate("__topic__ arity", len(arguments), equals=1)
            validate("__topic__ string", arguments[0].is_string(), equals=True)
            validate("one __topic__", metadata["topic"], equals="")
            metadata["topic"] = arguments[0].string_value()
        elif name in ("__input__", "__output__", "__variable__"):
            metadata["interface"].append(Template.__predicate_info_of(name, arguments))
        elif name == "__clingo_option__":
            metadata["clingo_options"].append(Template.__clingo_option_of(arguments))
        elif name == "__theory__":
            theory, options = Template.__theory_of(arguments)
            metadata["theories"].append(theory)
            metadata["theory_options"].extend(options)
        elif name in ("__example__", "__test__"):
            raise ValueError(f"{name} is a block of rules: {name}. ... __end_{name.strip('_')}__."
                             if name == "__example__" else
                             f'{name} is a block of rules: {name}("name"). ... __end_{name.strip("_")}__.')
        else:
            raise ValueError(f"Unknown metadata predicate: {name}")

    @staticmethod
    def __predicate_info_of(metadata: str, arguments) -> "Template.PredicateInfo":
        """The predicate declared by `__input__(link(From,To), "description", optional)`, or, without names for the
        arguments, `__input__(link, 2, "description", optional)`; the description and `optional` can be omitted."""
        def check(condition: bool) -> None:
            validate(metadata, condition, equals=True, help_msg="{message}",
                     message=f'Expected {metadata}(name(Argument,...), "description") or {metadata}(name, arity, '
                             f'"description"){", possibly with optional at the end" if metadata == "__input__" else ""}')

        check(len(arguments) >= 1)
        first, rest = arguments[0], list(arguments[1:])
        names: tuple[str, ...] = ()
        if first.is_function() and first.arguments and first.function_name:
            names = tuple(str(argument) for argument in first.arguments)
            for argument in names:
                validate(f"{metadata} arguments", re.fullmatch(r"[A-Z(][A-Za-z0-9_',()]*", argument) is not None and
                         all(re.fullmatch(r"[A-Z][A-Za-z0-9_']*", name) for name in re.split(r"[(),]+", argument)
                             if name), equals=True, help_msg="{message}",
                         message=f"Expected a name, and variables (or tuples of variables) for its arguments, in "
                                 f"{metadata}: {first}")
            name, arity = Template.__name_of(metadata, SymbolicTerm.parse(first.function_name)), len(names)
        else:
            check(len(rest) >= 1 and rest[0].is_int())
            name, arity = Template.__name_of(metadata, first), rest.pop(0).int_value()
        description = rest.pop(0).string_value() if rest and rest[0].is_string() else ""
        optional = metadata == "__input__" and bool(rest) and str(rest[0]) == "optional"
        check(len(rest) == int(optional))
        if metadata == "__input__" and re.match(r"optional\b", description):  # said in the text only
            return Template.PredicateInfo(name, arity, "input", description, names, True)
        text = f"({','.join(names)})" if names else ""
        text = f"{text}: {description}" if text and description else text or description
        return Template.PredicateInfo(name, arity, metadata.strip('_'), f"optional {text}".strip() if optional else text,
                                      names, optional)

    @staticmethod
    def __clingo_option_of(arguments) -> Suggestion:
        """The suggestion in `__clingo_option__("--option", "value", Weight, Priority)`: the value is omitted for a
        flag, and weight and priority are optional."""
        validate("__clingo_option__ arity", len(arguments), min_value=1, max_value=4)
        validate("__clingo_option__ option", arguments[0].is_string(), equals=True, help_msg="{message}",
                 message=f"Expected the option as a string, as \"--opt-strategy\": {arguments[0]}")
        value = arguments[1].string_value() if len(arguments) > 1 and arguments[1].is_string() else ""
        numbers = arguments[2:] if len(arguments) > 1 and arguments[1].is_string() else arguments[1:]
        validate("__clingo_option__ weight and priority", len(numbers), max_value=2, help_msg="{message}",
                 message="Expected __clingo_option__(\"--option\", \"value\", Weight, Priority)")
        for argument in numbers:
            validate("__clingo_option__ weight and priority", argument.is_int(), equals=True, help_msg="{message}",
                     message=f"Expected the value as a string, and integers for the weight and the priority: "
                             f"{argument}")
        return suggestion(arguments[0].string_value(), value, *(argument.int_value() for argument in numbers))

    @staticmethod
    def __theory_of(arguments) -> tuple[str, tuple[str, ...]]:
        """The theory and its options in `__theory__(name, "--option", ...)`."""
        validate("__theory__ arity", len(arguments), min_value=1)
        for argument in arguments[1:]:
            validate("__theory__ option", argument.is_string(), equals=True, help_msg="{message}",
                     message=f"Expected the options of the theory as strings, as \"--strict\": {argument}")
        theory = theory_names([Template.__name_of("__theory__", arguments[0])])[0]
        return theory, theory_options(argument.string_value() for argument in arguments[1:])

    @staticmethod
    def __name_of(metadata: str, argument: SymbolicTerm) -> str:
        """A name in metadata: a constant (as in `__input__(relation, 2)`), or a string with a name."""
        name = argument.string_value() if argument.is_string() else \
            argument.function_name if argument.is_function() and not argument.arguments else ""
        validate(f"{metadata} name", re.fullmatch(r"_*[a-z][A-Za-z0-9_']*", name) is not None, equals=True,
                 help_msg="{message}", message=f"Expected a name (a constant, or a string) in {metadata}: {argument}")
        return name

    @staticmethod
    def auto_prefix(program: SymbolicProgram) -> str:
        """A prefix for the local names of the expansion of the given program: a digest of the program text and of
        the core templates, so that the same program (and version of the core templates) gives the same expansion,
        and different programs give different names."""
        if Template.__core_digest is None:
            Template.__core_digest = hashlib.sha256(
                Template.core_templates_as_parsable_string().encode()).hexdigest()
        digest = hashlib.sha256(f"{Template.__core_digest}\n{program}".encode()).hexdigest()
        return f"h{digest[:16]}"

    @overload
    @staticmethod
    def expand_program(program: SymbolicProgram, *, limit: int = ..., register_templates: bool = ...,
                       trace: bool = ..., return_templates: Literal[False] = ...,
                       prefix: str | None = ...) -> SymbolicProgram: ...

    @overload
    @staticmethod
    def expand_program(program: SymbolicProgram, *, limit: int = ..., register_templates: bool = ...,
                       trace: bool = ..., return_templates: Literal[True],
                       prefix: str | None = ...) -> tuple[SymbolicProgram, dict[str, "Template"]]: ...

    @staticmethod
    def expand_program(program: SymbolicProgram, *, limit: int = 100_000, register_templates: bool = False,
                       trace: bool = False, return_templates: bool = False,
                       prefix: str | None = None) -> SymbolicProgram | tuple[SymbolicProgram, dict[str, "Template"]]:
        """Expand the applications of templates in the program.

        Local predicates (`__x`) of each application are renamed `__x_<id>`. By default ids are uuids, so the names
        are unique also across expansions, but different at every expansion. With `prefix`, ids are `<prefix>_1`,
        `<prefix>_2`, ... in order of appearance: the same program and prefix always give the same text, and
        expansions with different prefixes have disjoint local names. `prefix="auto"` uses `auto_prefix(program)`.

        Weak constraints (also from #minimize/#maximize) produced by an application get the term
        `"__application_<id>"` at the end of their tuple, so that applications do not share cost tuples, unless the
        template contains `__shared_costs__.`.
        """
        Template.__init_core_templates()
        if prefix == "auto":
            prefix = Template.auto_prefix(program)
        return Template.__expand_program(program, ids=ApplicationIds(prefix), limit=limit,
                                         register_templates=register_templates, trace=trace,
                                         return_templates=return_templates)

    @staticmethod
    def expand_program_with_theories(program: SymbolicProgram, *, limit: int = 100_000, prefix: str | None = None) \
            -> tuple[SymbolicProgram, tuple[str, ...], tuple[str, ...]]:
        """Expand the program (see `expand_program`), and give the theories it needs (see `theories.THEORIES`) and
        their options: those of its `__theory__` facts, and of the templates it applies."""
        Template.__init_core_templates()
        if prefix == "auto":
            prefix = Template.auto_prefix(program)
        expansion = Template.expand(program, limit=limit, prefix=prefix)
        return expansion.program, expansion.theories, expansion.theory_options

    @staticmethod
    def expand(program: SymbolicProgram, *, limit: int = 100_000, prefix: str | None = None) -> "Template.Expansion":
        """Expand the program (see `expand_program`), and give what it needs (see `Template.Expansion`)."""
        Template.__init_core_templates()
        if prefix == "auto":
            prefix = Template.auto_prefix(program)
        expanded, theories, options, suggestions = Template.__expand_program(
            program, ids=ApplicationIds(prefix), limit=limit, return_theories=True)
        chosen, conflicts = resolve(suggestions)
        return Template.Expansion(expanded, theories, options, chosen, conflicts)

    @staticmethod
    def test_program(program: SymbolicProgram, *, lint: bool = True, timeout: float | None = None,
                     base_path: Path | None = None, jobs: int = 1) -> tuple[_TestOutcome, ...]:
        """Run the tests of a program: the example and the tests of each template it defines (which can apply the
        other templates of the program), and its own test blocks outside templates, which run together with the
        rest of the program (its rules and templates). With `lint`, the problems of each template are failures too.

        `timeout` (in seconds) applies to each test without `__timeout__`; relative paths of `__input_file__` are
        relative to `base_path` (by default, the current directory; see also `with_resolved_input_files`).

        With `jobs` > 1, tests run in parallel in that many worker processes; tests with a time limit run in worker
        processes anyway, so that they are stopped also while grounding. Workers are started with the spawn method: a
        script calling this with `jobs` or timeouts must guard its main code with `if __name__ == "__main__":`.
        """
        validate("jobs", jobs, min_value=1)
        Template.__init_core_templates()
        _, templates, program_tests, source = Template.__expand_program(program, ids=ApplicationIds(),
                                                                         return_tests=True)
        definitions = '\n'.join(str(template) for template in templates.values())
        slots: list[_TestOutcome | tuple[str, str, int]] = []  # an outcome, or (template, test, index of the job)
        test_jobs: list[_TestJob] = []

        def outcome(template: str, test: str, result: BaseException | None) -> _TestOutcome:
            if result is None:
                return _TestOutcome(template, test)
            if isinstance(result, _TestFailure):
                return _TestOutcome(template, test, str(result), kind=result.kind, expected=result.expected,
                                    found=result.found, sample=result.sample)
            return _TestOutcome(template, test, str(result) or type(result).__name__, kind="error")

        def add(template: str, test: str, prepare, *args, **kwargs) -> None:
            try:
                test_jobs.append(prepare(*args, timeout=timeout, base_path=base_path, **kwargs))
                slots.append((template, test, len(test_jobs) - 1))
            except Exception as error:  # malformed tests, missing input files, errors in the expansion
                slots.append(outcome(template, test, error))

        for name, template in templates.items():
            if lint:
                slots.extend(_TestOutcome(name, "lint", problem, kind="lint") for problem in template.lint())
            add(name, "example", template.prepare_template_test, template.example_test, expect_sat_by_default=True,
                prefix=definitions)
            for index, test in enumerate(template.metadata.tests, start=1):
                add(name, test.name or f"#{index}", template.prepare_template_test, test, prefix=definitions)
        for index, test in enumerate(program_tests, start=1):
            label = test.name or f"#{index}"
            add("", label, Template.prepare_test, test.program, title=f"program, test {label!r}", prefix=str(source))

        results: list[Exception | None]
        if jobs == 1 and all(job.timeout is None and not job.scripts for job in test_jobs):
            results = []
            for job in test_jobs:
                try:
                    _check_test(job)
                    results.append(None)
                except Exception as error:
                    results.append(error)
        else:
            results = _run_tests_in_workers(test_jobs, workers=jobs)
        return tuple(slot if isinstance(slot, _TestOutcome) else outcome(slot[0], slot[1], results[slot[2]])
                     for slot in slots)

    @staticmethod
    def __check_head(rule: SymbolicRule) -> None:
        """In a choice, a disjunction or a pool, `__apply_template__` would be an atom like the others: the template
        would not be applied, silently."""
        class Transformer(clingo.ast.Transformer):
            def visit_Rule(self, node):
                self.visit(node.head)
                return node

            def visit_SymbolicAtom(self, node):
                symbol = node.symbol
                while symbol.ast_type == clingo.ast.ASTType.UnaryOperation:
                    symbol = symbol.argument
                functions = symbol.arguments if symbol.ast_type == clingo.ast.ASTType.Pool else [symbol]
                for name in (function.name for function in functions):
                    if name in ("__apply_template__", "__template__", "__end__"):
                        raise ValueError(f"{name} must be a fact, without alternatives: {rule}")
                return node

        if rule.is_rule:
            rule.transform(Transformer())

    @staticmethod
    def __expand_program(program: SymbolicProgram, *, ids: ApplicationIds, limit: int = 100_000,
                         register_templates: bool = False, trace: bool = False, return_templates: bool = False,
                         return_tests: bool = False, return_theories: bool = False):
        templates = {}
        # the template being read: name, rules, the line of __template__, metadata, and flags
        template_under_read: Any = None
        block_under_read: Any = None  # the block being read: kind, name and lines

        def check_limit():
            validate("avoid blow up", len(res) + (len(template_under_read[1]) if template_under_read else 0),
                     max_value=limit,
                     help_msg="{message}", message=f"The expansion takes more than {limit} rules. "
                                                   f"If you trust the code, try again by increasing the limit.")

        res: list[SymbolicRule] = []
        program_theories: set[str] = set()  # the theories of the program: __theory__ and the templates it applies
        program_theory_options: set[str] = set()
        program_clingo_options: set[Suggestion] = set()
        # the #program part of the rules read so far: in the program, base at the beginning; in a template, None
        # until its first #program statement (its rules go to the part where it is applied)
        program_part: SymbolicRule | None = Template.__BASE_PART
        template_part: SymbolicRule | None = None

        def with_parts_restored(rules: list[SymbolicRule]) -> list[SymbolicRule]:
            """The rules of an application, with the part where it is applied restored after its #program
            statements (as a placeholder in a template whose part is not known yet)."""
            current = template_part if template_under_read is not None else program_part
            if not any(Template.__is_program_part(rule) for rule in rules):
                return rules
            restore = current if current is not None else Template.__APPLICATION_PART
            res = [restore if Template.__is_program_part(rule, Template.__APPLICATION_PART_NAME) else rule
                   for rule in rules]
            last_part = [rule for rule in res if Template.__is_program_part(rule)][-1]
            return res if str(last_part) == str(restore) else res + [restore]

        program_tests = []  # test blocks outside templates: they test the rest of the program
        source = []  # the rules of the program, without its own test blocks
        # what is written in the program, and in the template being read: rules, and applications (see __check_arities)
        program_written: tuple[list, list] = ([], [])
        template_written: tuple[list, list] = ([], [])
        for rule in program:
            in_program_test = block_under_read is not None and template_under_read is None
            starts_program_test = block_under_read is None and template_under_read is None and \
                not rule.disabled and rule.is_normal_rule and rule.head_atom.predicate_name == "__test__"
            if not in_program_test and not starts_program_test:
                source.append(rule)
            if block_under_read is not None:  # the rules of a block are kept as they are, until its end
                kind, block_name, block_lines = block_under_read
                if not rule.disabled and rule.is_normal_rule and rule.head_atom.predicate_name == f"__end_{kind}__":
                    validate("empty body", rule.is_fact, equals=True)
                    validate("arity 0", rule.head_atom.predicate_arity, equals=0)
                    if template_under_read is None:
                        program_tests.append(Template.TestCase('\n'.join(block_lines), block_name))
                    elif kind == "test":
                        template_under_read[3]["tests"].append(Template.TestCase('\n'.join(block_lines), block_name))
                    else:
                        validate("one __example__", template_under_read[3].get("has_example", False), equals=False)
                        template_under_read[3]["example"] = '\n'.join(block_lines)
                        template_under_read[3]["has_example"] = True
                    block_under_read = None
                else:
                    block_lines.append(str(rule))
                continue
            check_limit()
            written = program_written if template_under_read is None else template_written
            if rule.disabled or not rule.is_normal_rule:
                if not rule.disabled:
                    Template.__check_head(rule)
                    written[0].append(rule)
                if template_under_read is not None:
                    template_under_read[1].append(rule)
                    if Template.__is_program_part(rule):
                        template_part = rule
                else:
                    res.append(rule)
                    if Template.__is_program_part(rule):
                        program_part = rule
            elif rule.head_atom.predicate_name == "__template__":
                validate("empty body", rule.is_fact, equals=True)
                validate("arity 1", rule.head_atom.predicate_arity, equals=1)
                validate("arg#0", rule.head_atom.arguments[0].is_string(), equals=True)
                validate("no nesting", template_under_read is None, equals=True)
                validate("not a core template", Template.is_core_template(rule.head_atom.arguments[0].string_value()), equals=False)
                validate("not seen", rule.head_atom.arguments[0].string_value() not in templates, equals=True)
                template_under_read = (rule.head_atom.arguments[0].string_value(), [], [],
                                       {"topic": "", "interface": [], "example": "", "tests": [], "theories": [],
                                        "theory_options": [], "clingo_options": []}, [False], set(), set(), set())
                template_part = None
                template_written = ([], [])
            elif rule.head_atom.predicate_name == "__end__":
                validate("empty body", rule.is_fact, equals=True)
                validate("arity 0", rule.head_atom.predicate_arity, equals=0)
                validate("in a template", template_under_read is not None, equals=True,
                         help_msg="__end__ without __template__")
                if trace:
                    template_under_read[1].append(rule.disable())
                metadata = template_under_read[3]
                Template.__check_names(template_written[1], where=f" (in template {template_under_read[0]})")
                Template.__check_arities(*template_written, interface=metadata["interface"],
                                         where=f" (in template {template_under_read[0]})")
                the_template = Template(name=Template.Name.parse(template_under_read[0]),
                                        program=SymbolicProgram.of(template_under_read[1]),
                                        documentation='\n'.join(template_under_read[2]),
                                        metadata=Template.Metadata(
                                            topic=metadata["topic"],
                                            interface=tuple(metadata["interface"]),
                                            example=metadata["example"],
                                            tests=tuple(metadata["tests"]),
                                            theories=theory_names(metadata["theories"]),
                                            theory_options=theory_options(metadata["theory_options"]),
                                            clingo_options=tuple(sorted(set(metadata["clingo_options"]))),
                                        ),
                                        static_id=ids.next(),
                                        shared_costs=template_under_read[4][0],
                                        theories=theory_names(template_under_read[5] | set(metadata["theories"])),
                                        theory_options=theory_options(template_under_read[6] |
                                                                      set(metadata["theory_options"])),
                                        clingo_options=tuple(sorted(template_under_read[7] |
                                                                    set(metadata["clingo_options"]))))
                if register_templates:
                    Template.__templates()[template_under_read[0]] = the_template
                else:
                    templates[template_under_read[0]] = the_template
                template_under_read = None
            elif rule.head_atom.predicate_name == "__apply_template__":
                validate("empty body", rule.is_fact, equals=True)
                validate("arity >= 1", rule.head_atom.predicate_arity, min_value=1)
                validate("arg#0", rule.head_atom.arguments[0].is_string(), equals=True)
                template_name = rule.head_atom.arguments[0].string_value()
                if Template.is_core_template(template_name):
                    template = Template.core_template(template_name)
                else:
                    validate("known template", template_name in templates, equals=True,
                             help_msg="{message}", message=f"Unknown template: {template_name}")
                    template = templates[template_name]
                mapping = Template.__mapping_of(rule.head_atom)
                written[1].append((template_name, template, mapping))
                if ("query" in mapping or "query/1" in mapping) and any(
                        not r.disabled and r.ast_type == clingo.ast.ASTType.External and
                        str(r).startswith("#external query(") for r in template.program):
                    raise ValueError(f"{template_name}: query/1 is the external of incremental solving, and cannot "
                                     f"be renamed")
                if template_under_read is None:
                    program_theories.update(template.theories)
                    program_theory_options.update(template.theory_options)
                    program_clingo_options.update(template.clingo_options)
                else:
                    template_under_read[5].update(template.theories)
                    template_under_read[6].update(template.theory_options)
                    template_under_read[7].update(template.clingo_options)
                if template_under_read is None:
                    if trace:
                        res.append(rule.disable())
                    res.extend(with_parts_restored(list(template.__instantiate(ids.next(), mapping))))
                else:
                    if trace:
                        template_under_read[1].append(rule.disable())
                    template_under_read[1].extend(
                        with_parts_restored(list(template.__instantiate(ids.next(), mapping))))
            elif rule.head_atom.predicate_name == "__doc__":
                validate("empty body", rule.is_fact, equals=True)
                validate("arg#0", all(argument.is_string() for argument in rule.head_atom.arguments), equals=True)
                validate("documentation for templates only", template_under_read is not None, equals=True)
                template_under_read[2].extend(argument.string_value() for argument in rule.head_atom.arguments)
            elif rule.head_atom.predicate_name == "__shared_costs__":
                validate("empty body", rule.is_fact, equals=True)
                validate("arity 0", rule.head_atom.predicate_arity, equals=0)
                validate("__shared_costs__ for templates only", template_under_read is not None, equals=True)
                template_under_read[4][0] = True
            elif (rule.head_atom.predicate_name == "__test__" and rule.head_atom.predicate_arity <= 1) or \
                    (rule.head_atom.predicate_name == "__example__" and rule.head_atom.predicate_arity == 0):
                kind = rule.head_atom.predicate_name.strip('_')
                validate("empty body", rule.is_fact, equals=True)
                validate("__example__ in templates only", kind == "test" or template_under_read is not None, equals=True)
                validate("no name for __example__", kind == "test" or rule.head_atom.predicate_arity == 0, equals=True)
                if rule.head_atom.predicate_arity == 1:
                    validate("__test__ name", rule.head_atom.arguments[0].is_string(), equals=True,
                             help_msg='Expected __test__("name"). ... __end_test__.')
                block_under_read = (kind, rule.head_atom.arguments[0].string_value()
                                    if rule.head_atom.predicate_arity == 1 else "", [])
            elif rule.head_atom.predicate_name in ("__end_test__", "__end_example__"):
                raise ValueError(f"{rule.head_atom.predicate_name} without a block to close")
            elif rule.head_atom.predicate_name == "__theory__" and template_under_read is None:
                validate("empty body", rule.is_fact, equals=True)
                theory, options = Template.__theory_of(rule.head_atom.arguments)
                program_theories.add(theory)
                program_theory_options.update(options)
            elif rule.head_atom.predicate_name == "__clingo_option__" and template_under_read is None:
                validate("empty body", rule.is_fact, equals=True)
                program_clingo_options.add(Template.__clingo_option_of(rule.head_atom.arguments))
            elif rule.head_atom.predicate_name in Template.__METADATA_PREDICATES:
                validate("empty body", rule.is_fact, equals=True)
                validate("metadata for templates only", template_under_read is not None, equals=True)
                Template.__read_metadata(rule.head_atom, template_under_read[3])
            else:
                if rule.head_atom.predicate_name == "__debug__":
                    rule = rule.with_extended_body(SymbolicAtom.parse("__debug_off__"), Sign.Negation)
                written[0].append(rule)
                if template_under_read is not None:
                    template_under_read[1].append(rule)
                else:
                    res.append(rule)

        validate("closed block", block_under_read is None, equals=True,
                 help_msg="{message}", message=f"Missing __end_{block_under_read[0] if block_under_read else ''}__")
        validate("closed template", template_under_read is None, equals=True,
                 help_msg="{message}", message=f"Missing __end__ for template "
                                               f"{template_under_read[0] if template_under_read else ''}")
        check_limit()
        Template.__check_names(program_written[1])
        Template.__check_arities(*program_written)
        res = Template.__without_repeated_constants(res)
        expanded_program = SymbolicProgram.of(res)
        if return_theories:
            return expanded_program, theory_names(program_theories), theory_options(program_theory_options), \
                tuple(sorted(program_clingo_options))
        if return_tests:
            return expanded_program, templates, tuple(program_tests), SymbolicProgram.of(source)
        if return_templates:
            return expanded_program, templates
        return expanded_program

    __APPLICATION_PART_NAME = "__application_part__"
    __APPLICATION_PART = SymbolicRule.parse(f"#program {__APPLICATION_PART_NAME}.")
    __BASE_PART = SymbolicRule.parse("#program base.")

    @staticmethod
    def __check_names(applications: list, *, where: str = "") -> None:
        """Raise `ValueError` if an application maps a predicate that the template does not have, as `(nodes, town)` for
        `node/1`: the pair would be ignored. The names a mapping can rename are those of the declared interface, and
        the predicates and theory variables of the rules of the template."""
        for template_name, template, mapping in applications:
            declared = [f"{predicate.name}/{predicate.arity}" for predicate in template.metadata.interface]
            names = {predicate.name for predicate in (*template.metadata.interface, *template.predicates())}
            names.update(variable.name for rule in template.program for variable in rule.theory_variables)
            for key, renamed in mapping.items():
                name = key.partition("/")[0]
                if name in names:
                    continue
                candidates = sorted(name for name in names if not name.startswith("__"))
                if renamed.name in candidates:
                    hint = f" In each pair the predicate of the template goes first: ({renamed.name}, {name})."
                else:
                    close = difflib.get_close_matches(name, candidates, n=1)
                    hint = f" Did you mean {close[0]}?" if close else ""
                has = ", ".join(declared or candidates) or "no predicate to rename"
                raise ValueError(f"{template_name}: the mapping renames {key}, which the template does not have{where}."
                                 f"{hint} It has: {has}.")

    @staticmethod
    def __check_arities(rules: list[SymbolicRule], applications: list, *, interface=(), where: str = "") -> None:
        """Raise `ValueError` if an application reads an input from a predicate that the program has only with other
        arities: `(link, road)` for `link/2`, in a program with `road/3` and no `road/2`.

        The predicates of the program are those of its rules (anywhere, also in `#defined`), of the declared
        `interface` (in a template), and those given by the applications: their outputs, or all their predicates if
        the template declares no interface. A predicate that the program does not have at all is not an error: it may
        come from another file. Nor is an optional input that is not in the mapping."""
        def name_in_program(mapping: dict[str, Predicate], name: str, arity: int) -> str:
            renamed = mapping.get(f"{name}/{arity}", mapping.get(name))
            return name if renamed is None else renamed.name

        if not any(template.metadata.interface for _, template, _ in applications):
            return
        known = {(predicate.name, predicate.arity) for rule in rules for predicate in rule.predicates}
        known.update((predicate.name, predicate.arity) for predicate in interface)
        for _, template, mapping in applications:
            given = template.metadata.outputs if template.metadata.interface else template.predicates()
            known.update((name_in_program(mapping, predicate.name, predicate.arity), predicate.arity)
                         for predicate in given)
        for template_name, template, mapping in applications:
            declared = {(predicate.name, predicate.arity) for predicate in template.metadata.interface}
            for key in mapping:
                name, slash, arity = key.partition("/")
                arities = sorted(a for n, a in declared if n == name)
                if slash and arities and int(arity) not in arities:
                    raise ValueError(f"{template_name}: the mapping renames {key}, but the template has "
                                     f"{', '.join(f'{name}/{a}' for a in arities)}{where}")
            for predicate in template.metadata.inputs:
                name = name_in_program(mapping, predicate.name, predicate.arity)
                mapped = predicate.name in mapping or str(predicate) in mapping
                if (name, predicate.arity) in known or (not mapped and predicate.optional):
                    continue
                others = sorted(a for n, a in known if n == name and a is not None)
                if others:
                    raise ValueError(
                        f"{template_name}: the input {predicate.signature} is read from {name}/{predicate.arity}, but the program "
                        f"has {', '.join(f'{name}/{a}' for a in others)}{where}. A tuple is one argument: p((R,C)) is "
                        f"p/1, p(R,C) is p/2. If {name}/{predicate.arity} comes from another file, declare it: "
                        f"#defined {name}/{predicate.arity}.")

    @staticmethod
    def __is_program_part(rule: SymbolicRule, name: str | None = None) -> bool:
        """Whether the rule is a `#program` statement (named `name`, if given)."""
        return not rule.disabled and rule.ast_type == clingo.ast.ASTType.Program and \
            (name is None or str(rule).split()[1].split('(')[0].rstrip('.') == name)

    def __str__(self):
        shared_costs = "\n__shared_costs__." if self.shared_costs else ""
        options = "".join(f", {clingo.String(option)}" for option in self.theory_options)
        theories = "".join(f"\n__theory__({theory}{options})." for theory in self.theories)
        theories += "".join(f"\n__clingo_option__({clingo.String(f'--{option}')}, "
                            + (f"{clingo.String(value)}, " if value else "") + f"{weight}, {priority})."
                            for option, value, weight, priority in self.clingo_options)
        return f"""__template__({clingo.String(str(self.name))}).{shared_costs}{theories}\n{self.program}\n__end__."""

    @staticmethod
    def __without_repeated_constants(rules: list[SymbolicRule]) -> list[SymbolicRule]:
        """The rules without repetitions of the same `#const` definition (e.g. from two applications of a template);
        different values for the same constant are left to clingo, which reports them."""
        seen = set()
        res = []
        for rule in rules:
            if not rule.disabled and rule.ast_type == clingo.ast.ASTType.Definition:
                key = str(rule).strip()
                if key in seen:
                    continue
                seen.add(key)
            res.append(rule)
        return res

    def __repr__(self):
        return f"""Template(name="{self.name}", program={self.program})"""

    def instantiate(self, **kwargs: Predicate) -> SymbolicProgram:
        """Instantiate the template with the given renaming of its predicates, and a fresh uuid as application id."""
        return self.instantiate_application(utils.uuid(), kwargs)

    def instantiate_application(self, application_id: str, mapping: dict[str, Predicate]) -> SymbolicProgram:
        """See `__instantiate`; the rules of the template that are not in a `#program` part of its own go to the
        `base` part."""
        return SymbolicProgram.of(Template.__BASE_PART
                                  if Template.__is_program_part(rule, Template.__APPLICATION_PART_NAME) else rule
                                  for rule in self.__instantiate(application_id, mapping))

    def __instantiate(self, application_id: str, mapping: dict[str, Predicate]) -> SymbolicProgram:
        """Instantiate the template: rename predicates as in `mapping`, local predicates `__x` (but not dunder
        predicates `__x__`, which are kept as they are) as `__x_<application_id>`, and static predicates `__static_x` as `_static_x_<static_id>`; theory variables (see `SymbolicRule.theory_variables`) are renamed in the same way inside theory atoms; weak constraints get the
        term `"__application_<application_id>"` at the end of their tuple (unless the template has shared costs)."""
        Template.__init_core_templates()
        for arg in mapping:
            validate("kwargs", arg.startswith('__'), equals=False,
                     help_msg="Local (or dunder) predicates cannot be renamed externally.")
        theory_mapping = {}  # theory variables are renamed as predicates, but only inside theory atoms
        constants = set(name for rule in self.program for name in rule.constant_names)
        for rule in self.program:
            for variable in rule.theory_variables:
                key = f"{variable.name}/{variable.arity}"
                if variable.arity == 0 and variable.name in constants:
                    continue
                if key in mapping or variable.name in mapping:
                    theory_mapping[key] = mapping[key if key in mapping else variable.name].name
                elif variable.name.startswith('__static_') and not variable.name.endswith('__'):
                    theory_mapping[key] = f"{variable.name[1:]}_{self.static_id}"
                elif variable.name.startswith('__') and not variable.name.endswith('__'):
                    theory_mapping[key] = f"{variable.name}_{application_id}"
        mapping = {**mapping}
        for predicate in self.program.predicates:
            if not predicate.name.endswith('__'):
                if predicate.name.startswith('__static_'):
                    mapping[predicate.name] = Predicate.parse(f"{predicate.name[1:]}_{self.static_id}")
                elif predicate.name.startswith('__'):
                    mapping[predicate.name] = Predicate.parse(f"{predicate.name}_{application_id}")
        program = self.program.apply_predicate_renaming(**mapping)
        if theory_mapping:
            program = SymbolicProgram.of(rule.apply_theory_variable_renaming(theory_mapping) for rule in program)
        if self.shared_costs or not any(rule.is_weak_constraint for rule in program):
            return program
        term = SymbolicTerm.of_string(f"{Template.APPLICATION_TERM_PREFIX}{application_id}")
        return SymbolicProgram.of(rule.with_cost_tuple_extended_by(term) if rule.is_weak_constraint else rule
                                  for rule in program)

    def predicates(self) -> tuple[Predicate, ...]:
        """The predicates of the template program that are not local (i.e. not starting with `__`), in no particular
        order."""
        return tuple(predicate for predicate in self.program.predicates if not predicate.name.startswith('__'))

