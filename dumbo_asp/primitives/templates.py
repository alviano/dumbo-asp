import dataclasses
import hashlib
import json
import os
import re
import tempfile
from dataclasses import InitVar
from pathlib import Path
from typing import Optional

import clingo
import clingo.ast
from clingo.ast import Sign
from dumbo_utils.primitives import PrivateKey
from dumbo_utils.validation import validate

from dumbo_asp import utils
from dumbo_asp.primitives.predicates import Predicate
from dumbo_asp.primitives.atoms import SymbolicAtom
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.terms import SymbolicTerm
from dumbo_asp.utils import typechecked


class ApplicationIds:
    """Source of the ids of template applications (and of template definitions, for static predicates).

    Without a prefix, every id is a fresh uuid. With a prefix, ids are `<prefix>_1`, `<prefix>_2`, ... in order.
    """

    def __init__(self, prefix: Optional[str] = None):
        if prefix is not None:
            validate("prefix", re.fullmatch(r"[A-Za-z0-9_]+", prefix) is not None, equals=True,
                     help_msg=f"The prefix must contain only letters, digits and underscores: {prefix!r}")
        self.prefix = prefix
        self.counter = 0

    def next(self) -> str:
        if self.prefix is None:
            return utils.uuid()
        self.counter += 1
        return f"{self.prefix}_{self.counter}"


@typechecked
@dataclasses.dataclass(frozen=True)
class Template:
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
        """A predicate of the interface of a template, declared by `__input__` or `__output__`."""
        name: str
        arity: int
        role: str
        description: str = ""

        def __post_init__(self):
            validate("role", self.role, is_in=["input", "output"])
            validate("arity", self.arity, min_value=0)

        def __str__(self):
            return f"{self.name}/{self.arity}"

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
    class Metadata:
        topic: str = ""
        interface: tuple["Template.PredicateInfo", ...] = ()
        example: str = ""
        tests: tuple["Template.TestCase", ...] = ()

        @property
        def inputs(self) -> tuple["Template.PredicateInfo", ...]:
            return tuple(predicate for predicate in self.interface if predicate.role == "input")

        @property
        def outputs(self) -> tuple["Template.PredicateInfo", ...]:
            return tuple(predicate for predicate in self.interface if predicate.role == "output")

    @dataclasses.dataclass(frozen=True)
    class CatalogueEntry:
        """One entry of the catalogue: a template, or a family of arity variants of a template."""
        name: str
        topic: str
        description: str
        interface: tuple["Template.PredicateInfo", ...]
        example: str
        templates: tuple[str, ...]
        guaranteed: Optional[str] = None
        family_arity: Optional[int] = None

        @property
        def summary(self) -> str:
            match = re.match(r"(.+?\.)(?=\s+[A-Z]|\s*$)", self.description, re.DOTALL)
            return (match.group(1) if match else self.description).replace('\n', ' ')

        def short_summary(self, max_length: int = 100) -> str:
            summary = self.summary
            if len(summary) <= max_length:
                return summary
            return summary[:max_length - 1].rsplit(' ', 1)[0].rstrip(',;:') + "…"

        def interface_str(self, role: str, *, with_descriptions: bool = False) -> str:
            res = []
            for predicate in self.interface:
                if predicate.role != role:
                    continue
                arity = "N" if self.family_arity is not None and predicate.arity == self.family_arity else \
                    str(predicate.arity)
                text = f"{predicate.name}/{arity}"
                if with_descriptions and predicate.description:
                    text += f" ({predicate.description})"
                res.append(text)
            return ', '.join(res) if res else "-"

    TOPICS = ("graphs", "closures", "sets and counting", "grids", "Latin squares", "ordering", "scheduling", "planning",
              "optimization", "symmetry breaking", "logic and constraints", "utilities", "debugging")

    name: "Template.Name"
    program: SymbolicProgram
    documentation: str = dataclasses.field(default="")
    metadata: "Template.Metadata" = dataclasses.field(default_factory=lambda: Template.Metadata())
    static_id: str = dataclasses.field(default_factory=lambda: utils.uuid())
    shared_costs: bool = False

    __core_templates = None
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
        "optimization",
        "symmetry_breaking",
        "constraints",
    ]]
    __METADATA_PREDICATES = ("__topic__", "__input__", "__output__", "__example__", "__test__")
    APPLICATION_TERM_PREFIX = "__application_"
    __core_digest = None

    # families of templates generated programmatically, shown as a single entry in the catalogue
    __FAMILIES = {
        "@dumbo/exact copy (arity N)":
            "Copy `input/N` into `output/N` (N = 0..9); "
            "`__debug__` atoms are derived if `output/N` is also derived outside the template.",
        "@dumbo/debug expected exactly one instance (arity N)":
            "Derive `__debug__` atoms unless `predicate/N` has exactly one instance (N = 1..9).",
        "@dumbo/debug expected some instances (arity N)":
            "Derive `__debug__` atoms if `predicate/N` has no instances (N = 1..9).",
        "@dumbo/collect arguments (arity N)":
            "Collect in `output/1` every argument of every `input/N` atom (N = 1..9), "
            "for example the nodes of the edges in `link/2`.",
        "@dumbo/key on first argument (arity N)":
            "Require the first argument of `predicate/N` to be a key (N = 2..9): no two instances share it, "
            "as in a database primary key.",
        "@dumbo/collect argument I of N":
            "Collect in `output/1` the I-th argument of every `input/N` atom (1 <= I <= N <= 9), "
            "for example the sources of the edges in `link/2`.",
    }
    __FAMILY_REPRESENTATIVE_ARITY = 2

    @staticmethod
    def __init_core_templates():
        if Template.__core_templates is not None:
            return
        if Template.__load_core_templates_cache():
            return
        Template.__core_templates = {}
        ids = ApplicationIds("dumbo")

        def register(template: str, documentation: str = "", *, topic: str, example: str,
                     interface: tuple[tuple[str, int, str, str], ...] = (), tests: tuple[str, ...] = ()):
            """Register a core template; `example` and `tests` are the programs of the blocks."""
            name, program = template.strip().split('\n', maxsplit=1)
            name = f"@dumbo/{name}"
            assert name not in Template.__core_templates
            Template.__core_templates[name] = Template(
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

        fail = '__apply_template__("@dumbo/fail if debug messages").'
        register(
            "fail if debug messages\n:- __debug__." +
            '\n'.join([f":- __debug__({','.join('X' + str(i) for i in range(arity))})." for arity in range(100)]) +
            '\n'.join([f"__debug__({','.join(str(i) for i in range(arity))}) :- #false." for arity in range(100)]),
            "Make the program inconsistent if some `__debug__/*` atom is derived (arity 0..99). "
            "Apply it during development, so that the checks of the `guaranteed` and `debug expected` templates "
            "become failures.",
            topic="debugging",
            example=f'__debug__("oops").\n{fail}\n__expect__(unsat).',
            tests=(f"__debug__(1,2,3,4,5,6,7).\n{fail}\n__expect__(unsat).", f"{fail}\n__expect__(sat)."),
        )

        def args(arity: int, start: int = 1) -> str:
            return f"({','.join(str(start + i) for i in range(arity))})" if arity > 0 else ""

        for arity in range(10):
            terms = ','.join('X' + str(i) for i in range(arity))
            apply = f'__apply_template__("@dumbo/exact copy (arity {arity})", (input, edge), (output, link)).'
            register(f"""
exact copy (arity {arity})
output({terms}) :- input({terms}).
__debug__("@dumbo/exact copy (arity {arity}): unexpected ", output({terms}), " without ", input({terms})) :- output({terms}), not input({terms}).
            """, f"Copy `input/{arity}` into `output/{arity}`, and generates `__debug__` atoms if `output/{arity}` is altered outside the template.",
                     topic="utilities",
                     interface=(("input", arity, "input", "the atoms to copy"),
                                ("output", arity, "output", "the copy")),
                     example=f"edge{args(arity)}.\n{apply}\n__expect_model__(link{args(arity)}).",
                     tests=(f"link{args(arity, 2)}.\n{apply}\n"
                            f'__expect_model__(link{args(arity, 2)}, __debug__("@dumbo/exact copy (arity {arity}): '
                            f'unexpected ", link{args(arity, 2)}, " without ", edge{args(arity, 2)})).',))
            if arity > 0:
                example_predicate = "size" if arity == 1 else "entry"
                apply = f'__apply_template__("@dumbo/debug expected exactly one instance (arity {arity})", ' \
                        f'(predicate, {example_predicate})).'
                register(f"""
debug expected exactly one instance (arity {arity})
__debug__("Expecting 1 instance of ", predicate({arity}), ", found ", Count) :- Count = #count{{ {terms} : predicate({terms})}}, Count != 1.
""", f"Derive __debug__/* atoms if `predicate/{arity}` does not contain exactly one instance.",
                         topic="debugging",
                         interface=(("predicate", arity, "input", "the predicate to check"),),
                         example=f"{example_predicate}{args(arity)}.\n{apply}\n{fail}\n__expect__(sat).",
                         tests=(f"{example_predicate}{args(arity)}. {example_predicate}{args(arity, 2)}.\n"
                                f"{apply}\n{fail}\n__expect__(unsat).",))
                apply = f'__apply_template__("@dumbo/debug expected some instances (arity {arity})", ' \
                        f'(predicate, {example_predicate})).'
                register(f"""
debug expected some instances (arity {arity})
__debug__("Expecting some instance of ", predicate({arity}), ", found none") :- #count{{ {terms} : predicate({terms})}} = 0.
""", f"Derive __debug__/* atoms if `predicate/{arity}` does not contain some instances.",
                         topic="debugging",
                         interface=(("predicate", arity, "input", "the predicate to check"),),
                         example=f"{example_predicate}{args(arity)}.\n{apply}\n{fail}\n__expect__(sat).",
                         tests=(f"{apply}\n{fail}\n__expect__(unsat).",))
                input_predicate, output_predicate = ("link", "node") if arity == 2 else ("entry", "value")
                apply = f'__apply_template__("@dumbo/collect arguments (arity {arity})", ' \
                        f'(input, {input_predicate}), (output, {output_predicate})).'
                expected = ', '.join(f"{output_predicate}({index + 1})" for index in range(arity))
                register(f"collect arguments (arity {arity})\n" +
                         '\n'.join(f"output(X{index}) :- input({terms})." for index in range(arity)),
                         f"Collect in `output/1` every argument of every `input/{arity}` atom.",
                         topic="utilities",
                         interface=(("input", arity, "input", "the atoms whose arguments are collected"),
                                    ("output", 1, "output", "the collected arguments")),
                         example=f"{input_predicate}{args(arity)}.\n{apply}\n__expect_model__({expected}).",
                         tests=(f"{input_predicate}{args(arity)}. {input_predicate}{args(arity, 2)}.\n{apply}\n"
                                f"__expect_model__({', '.join(f'{output_predicate}({index + 1})' for index in range(arity + 1))}).",))
                for other_arity in range(arity):
                    output_predicate = ("source" if other_arity == 0 else "target") if arity == 2 else "value"
                    apply = f'__apply_template__("@dumbo/collect argument {other_arity + 1} of {arity}", ' \
                            f'(input, {input_predicate}), (output, {output_predicate})).'
                    register(f"collect argument {other_arity + 1} of {arity}\n" +
                             f"output(X{other_arity}) :- input({terms}).",
                             f"Collect in `output/1` argument {other_arity + 1} of every `input/{arity}` atom.",
                             topic="utilities",
                             interface=(("input", arity, "input", "the atoms whose argument is collected"),
                                        ("output", 1, "output", "the collected arguments")),
                             example=f"{input_predicate}{args(arity)}.\n{apply}\n"
                                     f"__expect_model__({output_predicate}({other_arity + 1})).",
                             tests=(f"{input_predicate}{args(arity)}. {input_predicate}{args(arity, 2)}.\n{apply}\n"
                                    f"__expect_model__({output_predicate}({other_arity + 1}), "
                                    f"{output_predicate}({other_arity + 2})).",))

        for arity in range(2, 10):
            key_terms = ','.join(['K'] + [f'X{index}' for index in range(1, arity)])
            other_terms = ','.join(['K'] + [f'Y{index}' for index in range(1, arity)])
            rest = ','.join(f'X{index}' for index in range(1, arity))
            other_rest = ','.join(f'Y{index}' for index in range(1, arity))
            apply = f'__apply_template__("@dumbo/key on first argument (arity {arity})", (predicate, employee)).'
            register(f"key on first argument (arity {arity})\n"
                     f":- predicate({key_terms}), predicate({other_terms}), ({rest},) != ({other_rest},).",
                     f"Require the first argument of `predicate/{arity}` to be a key: no two instances share it.",
                     topic="closures",
                     interface=(("predicate", arity, "input", "the predicate whose first argument is a key"),),
                     example=f"employee(1{',a' * (arity - 1)}). employee(2{',a' * (arity - 1)}).\n{apply}\n"
                             f"__expect__(sat).",
                     tests=(f"employee(1{',a' * (arity - 1)}). employee(1{',b' * (arity - 1)}).\n{apply}\n"
                            f"__expect__(unsat).",
                            f"employee(1{',a' * (arity - 1)}). employee(1{',a' * (arity - 1)}).\n{apply}\n"
                            f"__expect__(sat)."))

        for file in Template.__core_templates_files:
            with open(Template.__core_templates_directory / file) as templates_file:
                Template.__expand_program(SymbolicProgram.parse(templates_file.read()), ids=ids,
                                          register_templates=True)
        Template.__save_core_templates_cache()

    # ------------------------------------------------------------------------------------------------------------
    # cache of the core templates
    # ------------------------------------------------------------------------------------------------------------

    __CACHE_FORMAT = 3

    @staticmethod
    def core_templates_cache_file() -> Optional[Path]:
        """The file caching the expanded core templates, or None if caching is disabled (`DUMBO_ASP_NO_CACHE`).

        The folder is `DUMBO_ASP_CACHE_DIR` if set, else `dumbo-asp` in the user cache folder. The name depends on a
        digest of the sources of the package, of the core template files and of the clingo version, so any change
        produces a new cache.
        """
        if os.environ.get("DUMBO_ASP_NO_CACHE"):
            return None
        folder = os.environ.get("DUMBO_ASP_CACHE_DIR")
        if not folder:
            base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_CACHE_HOME")
            folder = Path(base) if base else Path.home() / ".cache"
            folder = folder / "dumbo-asp"
        digest = hashlib.sha256(f"{Template.__CACHE_FORMAT} {clingo.__version__}".encode())
        package = Path(__file__).parent.parent
        for path in sorted(package.rglob("*.py")) + [Template.__core_templates_directory / file
                                                     for file in Template.__core_templates_files]:
            digest.update(str(path.relative_to(package)).encode())
            digest.update(path.read_bytes())
        return Path(folder) / f"core-templates-{digest.hexdigest()[:24]}.json"

    @staticmethod
    def __load_core_templates_cache() -> bool:
        try:
            path = Template.core_templates_cache_file()
            if path is None or not path.exists():
                return False
            data = json.loads(path.read_text())
            templates = {}
            for entry in data["templates"]:
                metadata = entry["metadata"]
                templates[entry["name"]] = Template(
                    Template.Name.parse(entry["name"]),
                    SymbolicProgram.parse(entry["program"]),
                    entry["documentation"],
                    Template.Metadata(
                        topic=metadata["topic"],
                        interface=tuple(Template.PredicateInfo(*predicate) for predicate in metadata["interface"]),
                        example=metadata["example"],
                        tests=tuple(Template.TestCase(*test) for test in metadata["tests"]),
                    ),
                    static_id=entry["static_id"],
                    shared_costs=entry["shared_costs"],
                )
        except Exception:  # a missing, stale or corrupted cache is rebuilt
            return False
        Template.__core_templates = templates
        return True

    @staticmethod
    def __save_core_templates_cache() -> None:
        try:
            path = Template.core_templates_cache_file()
            if path is None:
                return
            data = {"format": Template.__CACHE_FORMAT, "templates": [{
                "name": name,
                "program": str(template.program),
                "documentation": template.documentation,
                "metadata": {
                    "topic": template.metadata.topic,
                    "interface": [[predicate.name, predicate.arity, predicate.role, predicate.description]
                                  for predicate in template.metadata.interface],
                    "example": template.metadata.example,
                    "tests": [[test.program, test.name] for test in template.metadata.tests],
                },
                "static_id": template.static_id,
                "shared_costs": template.shared_costs,
            } for name, template in Template.__core_templates.items()]}
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile("w", dir=path.parent, suffix=".tmp", delete=False) as file:
                json.dump(data, file)
            os.replace(file.name, path)
            for stale in path.parent.glob("core-templates-*.json"):
                if stale != path:
                    stale.unlink(missing_ok=True)
        except OSError:  # caching is an optimization: a read-only or missing home is fine
            pass

    @staticmethod
    def core_template(name: str) -> "Template":
        Template.__init_core_templates()
        return Template.__core_templates[name]

    @staticmethod
    def is_core_template(name: str) -> bool:
        Template.__init_core_templates()
        return name in Template.__core_templates

    @staticmethod
    def core_templates() -> int:
        Template.__init_core_templates()
        return len(Template.__core_templates)

    @staticmethod
    def core_template_names() -> tuple[str, ...]:
        Template.__init_core_templates()
        return tuple(Template.__core_templates.keys())

    @staticmethod
    def core_templates_as_parsable_string() -> str:
        Template.__init_core_templates()
        res = []
        for value in Template.__core_templates.values():
            res.append(str(value))
        return '\n'.join(res)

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
        elif name in ("__input__", "__output__"):
            validate(f"{name} arity", len(arguments), min_value=2, max_value=3,
                     help_msg=f'Expected {name}("name", arity, "description").')
            validate(f"{name} name", arguments[0].is_string(), equals=True)
            validate(f"{name} arity", arguments[1].is_int(), equals=True)
            if len(arguments) == 3:
                validate(f"{name} description", arguments[2].is_string(), equals=True)
            metadata["interface"].append(Template.PredicateInfo(
                name=arguments[0].string_value(),
                arity=arguments[1].int_value(),
                role=name.strip('_'),
                description=arguments[2].string_value() if len(arguments) == 3 else "",
            ))
        elif name in ("__example__", "__test__"):
            raise ValueError(f"{name} is a block of rules: {name}. ... __end_{name.strip('_')}__."
                             if name == "__example__" else
                             f'{name} is a block of rules: {name}("name"). ... __end_{name.strip("_")}__.')
        else:
            raise ValueError(f"Unknown metadata predicate: {name}")

    @staticmethod
    def auto_prefix(program: SymbolicProgram) -> str:
        """A prefix for the local names of the expansion of the given program: a digest of the program text and of
        the core templates, so that the same program (and version of the core templates) gives the same expansion,
        and different programs give different names."""
        Template.__init_core_templates()
        if Template.__core_digest is None:
            Template.__core_digest = hashlib.sha256(
                Template.core_templates_as_parsable_string().encode()).hexdigest()
        digest = hashlib.sha256(f"{Template.__core_digest}\n{program}".encode()).hexdigest()
        return f"h{digest[:16]}"

    @staticmethod
    def expand_program(program: SymbolicProgram, *, limit: int = 100_000, register_templates: bool = False,
                       trace: bool = False, return_templates: bool = False,
                       prefix: Optional[str] = None) -> SymbolicProgram | tuple[SymbolicProgram, dict[str, "Template"]]:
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
    def __expand_program(program: SymbolicProgram, *, ids: ApplicationIds, limit: int = 100_000,
                         register_templates: bool = False, trace: bool = False, return_templates: bool = False):
        templates = {}
        template_under_read = None
        block_under_read = None
        res = []
        for rule in program:
            if block_under_read is not None:  # the rules of a block are kept as they are, until its end
                kind, block_name, block_lines = block_under_read
                if not rule.disabled and rule.is_normal_rule and rule.head_atom.predicate_name == f"__end_{kind}__":
                    validate("empty body", rule.is_fact, equals=True)
                    validate("arity 0", rule.head_atom.predicate_arity, equals=0)
                    if kind == "test":
                        template_under_read[3]["tests"].append(Template.TestCase('\n'.join(block_lines), block_name))
                    else:
                        validate("one __example__", template_under_read[3].get("has_example", False), equals=False)
                        template_under_read[3]["example"] = '\n'.join(block_lines)
                        template_under_read[3]["has_example"] = True
                    block_under_read = None
                else:
                    block_lines.append(str(rule))
                continue
            validate("avoid blow up", len(res) + (len(template_under_read[1]) if template_under_read else 0),
                     max_value=limit,
                     help_msg=f"The expansion takes more than {limit} rules. "
                              f"If you trust the code, try again by increasing the limit.")
            if rule.disabled or not rule.is_normal_rule:
                if template_under_read is not None:
                    template_under_read[1].append(rule)
                else:
                    res.append(rule)
            elif rule.head_atom.predicate_name == "__template__":
                validate("empty body", rule.is_fact, equals=True)
                validate("arity 1", rule.head_atom.predicate_arity, equals=1)
                validate("arg#0", rule.head_atom.arguments[0].is_string(), equals=True)
                validate("no nesting", template_under_read is None, equals=True)
                validate("not a core template", Template.is_core_template(rule.head_atom.arguments[0].string_value()), equals=False)
                validate("not seen", rule.head_atom.arguments[0].string_value() not in templates, equals=True)
                template_under_read = (rule.head_atom.arguments[0].string_value(), [], [],
                                       {"topic": "", "interface": [], "example": "", "tests": []}, [False])
            elif rule.head_atom.predicate_name == "__end__":
                validate("empty body", rule.is_fact, equals=True)
                validate("arity 0", rule.head_atom.predicate_arity, equals=0)
                validate("not in a template", template_under_read)
                if trace:
                    template_under_read[1].append(rule.disable())
                metadata = template_under_read[3]
                the_template = Template(name=Template.Name.parse(template_under_read[0]),
                                        program=SymbolicProgram.of(template_under_read[1]),
                                        documentation='\n'.join(template_under_read[2]),
                                        metadata=Template.Metadata(
                                            topic=metadata["topic"],
                                            interface=tuple(metadata["interface"]),
                                            example=metadata["example"],
                                            tests=tuple(metadata["tests"]),
                                        ),
                                        static_id=ids.next(),
                                        shared_costs=template_under_read[4][0])
                if register_templates:
                    Template.__core_templates[template_under_read[0]] = the_template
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
                             help_msg=f"Unknown template: {template_name}")
                    template = templates[template_name]
                mapping = Template.__mapping_of(rule.head_atom)
                if template_under_read is None:
                    if trace:
                        res.append(rule.disable())
                    res.extend(r for r in template.instantiate_application(ids.next(), mapping))
                else:
                    if trace:
                        template_under_read[1].append(rule.disable())
                    template_under_read[1].extend(r for r in template.instantiate_application(ids.next(), mapping))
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
                validate(f"{kind} blocks in templates only", template_under_read is not None, equals=True)
                validate("no name for __example__", kind == "test" or rule.head_atom.predicate_arity == 0, equals=True)
                if rule.head_atom.predicate_arity == 1:
                    validate("__test__ name", rule.head_atom.arguments[0].is_string(), equals=True,
                             help_msg='Expected __test__("name"). ... __end_test__.')
                block_under_read = (kind, rule.head_atom.arguments[0].string_value()
                                    if rule.head_atom.predicate_arity == 1 else "", [])
            elif rule.head_atom.predicate_name in ("__end_test__", "__end_example__"):
                raise ValueError(f"{rule.head_atom.predicate_name} without a block to close")
            elif rule.head_atom.predicate_name in Template.__METADATA_PREDICATES:
                validate("empty body", rule.is_fact, equals=True)
                validate("metadata for templates only", template_under_read is not None, equals=True)
                Template.__read_metadata(rule.head_atom, template_under_read[3])
            else:
                if rule.head_atom.predicate_name == "__debug__":
                    rule = rule.with_extended_body(SymbolicAtom.parse("__debug_off__"), Sign.Negation)
                if template_under_read is not None:
                    template_under_read[1].append(rule)
                else:
                    res.append(rule)

        validate("closed block", block_under_read is None, equals=True,
                 help_msg=f"Missing __end_{block_under_read[0] if block_under_read else ''}__")
        expanded_program = SymbolicProgram.of(res)
        if return_templates:
            return expanded_program, templates
        return expanded_program

    def __str__(self):
        return f"""__template__("{self.name}").\n{self.program}\n__end__."""

    def __repr__(self):
        return f"""Template(name="{self.name}", program={self.program})"""

    def instantiate(self, **kwargs: Predicate) -> SymbolicProgram:
        """Instantiate the template with the given renaming of its predicates, and a fresh uuid as application id."""
        return self.instantiate_application(utils.uuid(), kwargs)

    def instantiate_application(self, application_id: str, mapping: dict[str, Predicate]) -> SymbolicProgram:
        """Instantiate the template: rename predicates as in `mapping`, local predicates `__x` as
        `__x_<application_id>`, and static predicates `__static_x` as `_static_x_<static_id>`; weak constraints get the
        term `"__application_<application_id>"` at the end of their tuple (unless the template has shared costs)."""
        Template.__init_core_templates()
        for arg in mapping:
            validate("kwargs", arg.startswith('__'), equals=False,
                     help_msg="Local (or dunder) predicates cannot be renamed externally.")
        mapping = {**mapping}
        for predicate in self.program.predicates:
            if not predicate.name.endswith('__'):
                if predicate.name.startswith('__static_'):
                    mapping[predicate.name] = Predicate.parse(f"{predicate.name[1:]}_{self.static_id}")
                elif predicate.name.startswith('__'):
                    mapping[predicate.name] = Predicate.parse(f"{predicate.name}_{application_id}")
        program = self.program.apply_predicate_renaming(**mapping)
        if self.shared_costs or not any(rule.is_weak_constraint for rule in program):
            return program
        term = SymbolicTerm.of_string(f"{Template.APPLICATION_TERM_PREFIX}{application_id}")
        return SymbolicProgram.of(rule.with_cost_tuple_extended_by(term) if rule.is_weak_constraint else rule
                                  for rule in program)

    def predicates(self) -> tuple[Predicate, ...]:
        return tuple(predicate for predicate in self.program.predicates if not predicate.name.startswith('__'))

    # ------------------------------------------------------------------------------------------------------------
    # metadata: example, tests and lint
    # ------------------------------------------------------------------------------------------------------------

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

    @staticmethod
    def __parse_test(program: str) -> tuple[SymbolicProgram, tuple[tuple[str, tuple[clingo.Symbol, ...]], ...],
                                            Optional[frozenset[str]]]:
        """The rules of a test, its expectations, and the projected predicates (None if there is no __project__)."""
        rules, expectations, projection = [], [], None
        for rule in SymbolicProgram.parse(program):
            name = rule.head_atom.predicate_name if not rule.disabled and rule.is_normal_rule else ""
            if not name.startswith("__expect") and name != "__project__":
                rules.append(rule)
                continue
            if name not in Template.EXPECTATIONS and name != "__project__":
                raise ValueError(f"unknown expectation {name}, expected one of {', '.join(Template.EXPECTATIONS)}")
            if not rule.is_fact:
                raise ValueError(f"{name} must be a fact: {rule}")
            try:
                arguments = tuple(clingo.parse_term(str(rule.head_atom)).arguments)
            except RuntimeError:
                raise ValueError(f"the arguments of {name} must be ground: {rule}") from None

            def check(condition: bool, expected: str):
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

    def run_test(self, test: "Template.TestCase", *, expect_sat_by_default: bool = False) -> None:
        """Run a test (see `Template.TestCase`); raise `Template.TestFailure` if it fails.

        A test without expectations fails, unless `expect_sat_by_default` (used for the example of the template).
        """
        text = test.program

        def fail(message: str):
            title = f"{self.name}, test {test.name!r}" if test.name else f"{self.name}, unnamed test"
            raise Template.TestFailure(f"{title}: {message}\n--- program ---\n{text}")

        try:
            rules, expectations, projection = Template.__parse_test(text)
        except ValueError as error:
            fail(str(error))
        if not expectations:
            if not expect_sat_by_default:
                fail("no expectation: add some " + ", ".join(Template.EXPECTATIONS))
            expectations = (("__expect__", (clingo.Function("sat"),)),)
        prefix = "" if Template.is_core_template(str(self.name)) else str(self) + "\n"
        program = Template.expand_program(SymbolicProgram.parse(prefix + str(rules)))

        def projected(atoms, names) -> frozenset[clingo.Symbol]:
            if names is None:
                return frozenset(atom for atom in atoms if not atom.name.startswith("__"))
            return frozenset(atom for atom in atoms if atom.name in names)

        # answer sets are enumerated until the expectations are decided, up to MAX_TEST_ANSWER_SETS
        kinds = set(name for name, _ in expectations)
        enough = None if kinds & {"__expect_model__", "__expect_true__", "__expect_false__",
                                  "__expect_possible__"} else \
            max([1] + [arguments[0].number + 1 for name, arguments in expectations if name == "__expect_models__"])
        answer_sets, models, costs = [], set(), set()
        truncated = False

        def on_model(model: clingo.Model) -> bool:
            nonlocal truncated
            if model.cost and not model.optimality_proven:
                return True  # with weak constraints, only optimal models count
            if len(answer_sets) == Template.MAX_TEST_ANSWER_SETS:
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
            fail(f"more than {Template.MAX_TEST_ANSWER_SETS} answer sets: restrict the test")

        def facts(atoms) -> str:
            return ' '.join(sorted(str(atom) + '.' for atom in atoms)) or "(none)"

        for name, arguments in expectations:
            if name == "__expect__" and str(arguments[0]) == "unsat":
                if answer_sets:
                    fail(f"expected UNSAT, found {facts(projected(answer_sets[0], projection))}")
                continue
            if name == "__expect_models__":
                if len(models) != arguments[0].number:
                    found = f"at least {len(models)}" if enough is not None and len(models) == enough else \
                        str(len(models))
                    fail(f"expected {arguments[0].number} models, found {found}")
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
                expected = tuple(argument.number for argument in arguments)
                if costs != {expected}:
                    fail(f"expected cost {list(expected)}, found {', '.join(str(list(cost)) for cost in costs)}")

    @property
    def example_test(self) -> "Template.TestCase":
        """The example of the template, as a test: it must have an answer set, and meet its expectations if any."""
        return Template.TestCase(self.metadata.example, "example")

    def run_tests(self) -> None:
        """Run the example (see `example_test`) and the tests of the template."""
        self.run_test(self.example_test, expect_sat_by_default=True)
        for test in self.metadata.tests:
            self.run_test(test)

    def lint(self) -> tuple[str, ...]:
        """Problems with the metadata of the template (empty if none)."""
        res = []
        if not self.documentation:
            res.append("missing __doc__")
        if self.metadata.topic not in Template.TOPICS:
            res.append(f"topic {self.metadata.topic!r} is not one of {Template.TOPICS}")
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
                has_expectations = bool(Template.__parse_test(test.program)[1])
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

    # ------------------------------------------------------------------------------------------------------------
    # catalogue
    # ------------------------------------------------------------------------------------------------------------

    @staticmethod
    def __family_of(name: str) -> Optional[tuple[str, bool]]:
        """The family name of a template generated for several arities, and whether it is the representative."""
        match = re.fullmatch(r"@dumbo/collect argument (\d+) of (\d+)", name)
        if match:
            return "@dumbo/collect argument I of N", (match.group(1), match.group(2)) == (
                "1", str(Template.__FAMILY_REPRESENTATIVE_ARITY))
        match = re.fullmatch(r"(.*) \(arity (\d+)\)", name)
        if match and f"{match.group(1)} (arity N)" in Template.__FAMILIES:
            return f"{match.group(1)} (arity N)", match.group(2) == str(Template.__FAMILY_REPRESENTATIVE_ARITY)
        return None

    @staticmethod
    def catalogue_entries(topic: Optional[str] = None) -> tuple["Template.CatalogueEntry", ...]:
        """The core templates, grouped by topic: arity variants form one entry, and `guaranteed` variants are
        reported in the entry of their base template."""
        Template.__init_core_templates()
        names = Template.core_template_names()
        members = {}
        representatives = {}
        for name in names:
            if name.endswith(" guaranteed") and name[:-len(" guaranteed")] in Template.__core_templates:
                continue
            family = Template.__family_of(name)
            key = family[0] if family else name
            members.setdefault(key, []).append(name)
            if family is None or family[1]:
                representatives[key] = name

        entries = []
        for key, family_members in members.items():
            representative = Template.core_template(representatives[key])
            guaranteed = f"{key} guaranteed"
            entries.append(Template.CatalogueEntry(
                name=key,
                topic=representative.metadata.topic,
                description=Template.__FAMILIES.get(key, representative.documentation).replace('\n', ' '),
                interface=representative.metadata.interface,
                example=representative.metadata.example,
                templates=tuple(family_members),
                guaranteed=guaranteed if guaranteed in Template.__core_templates else None,
                family_arity=Template.__FAMILY_REPRESENTATIVE_ARITY if key in Template.__FAMILIES else None,
            ))
        order = {value: index for index, value in enumerate(Template.TOPICS)}
        entries.sort(key=lambda entry: order.get(entry.topic, len(order)))
        if topic is not None:
            entries = [entry for entry in entries if entry.topic.lower() == topic.lower()]
        return tuple(entries)

    @staticmethod
    def catalogue(topic: Optional[str] = None) -> str:
        """A compact listing of the core templates by topic: one line (name and summary) per entry."""
        res = []
        current_topic = None
        for entry in Template.catalogue_entries(topic):
            if entry.topic != current_topic:
                current_topic = entry.topic
                res.append(f"# {current_topic}")
            line = f"- {entry.name}: {entry.short_summary()}"
            if entry.guaranteed:
                line += " (also: guaranteed)"
            res.append(line)
        return '\n'.join(res)

    @staticmethod
    def __words(text: str) -> list[str]:
        return [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in Template.__STOP_WORDS]

    __STOP_WORDS = frozenset("a an and are as at be by e for from g i if in is it n of on or that the their this "
                             "to with".split())

    @staticmethod
    def __word_match(query_word: str, word: str) -> bool:
        if query_word == word:
            return True
        if len(query_word) >= 3 and word.startswith(query_word):
            return True
        if len(word) >= 4 and query_word.startswith(word):
            return True
        common = 0
        for a, b in zip(query_word, word):
            if a != b:
                break
            common += 1
        return common >= 6

    @staticmethod
    def search_entries(query: str = "", *, topic: Optional[str] = None,
                       limit: int = 10) -> tuple["Template.CatalogueEntry", ...]:
        """The best catalogue entries for the words of the query (and the topic, if given)."""
        entries = Template.catalogue_entries(topic)
        query_words = Template.__words(query)
        if not query_words:
            return entries[:limit]
        scored = []
        for index, entry in enumerate(entries):
            fields = (
                (4, Template.__words(entry.name.removeprefix("@dumbo/"))),
                (3, Template.__words(entry.topic)),
                (1, Template.__words(entry.description + " " + ' '.join(
                    f"{predicate.name} {predicate.description}" for predicate in entry.interface))),
            )
            score = 0
            for query_word in query_words:
                score += max((weight for weight, words in fields
                              if any(Template.__word_match(query_word, word) for word in words)), default=0)
            if score > 0:
                scored.append((-score, index, entry))
        scored.sort(key=lambda item: item[:2])
        return tuple(entry for _, _, entry in scored[:limit])

    @staticmethod
    def format_entry(entry: "Template.CatalogueEntry", *, with_descriptions: bool = False,
                     max_summary_length: int = 100) -> str:
        lines = [f"{entry.name}: {entry.short_summary(max_summary_length)}",
                 f"  in {entry.interface_str('input', with_descriptions=with_descriptions)}"
                 f"; out {entry.interface_str('output', with_descriptions=with_descriptions)}"]
        lines.extend(f"  {line}" for line in entry.example.split('\n') if line.startswith("__apply_template__"))
        if entry.guaranteed:
            lines.append("  also: guaranteed")
        return '\n'.join(lines)

    @staticmethod
    def search(query: str = "", *, topic: Optional[str] = None, limit: int = 10, max_chars: int = 2000) -> str:
        """The best catalogue entries for the query, with interface and example call, compact enough for a prompt.

        Entries are added in order of relevance while the text stays within `max_chars` (the first is always shown).
        Use `Template.describe(name)` for the full metadata of an entry.
        """
        res = []
        length = 0
        for entry in Template.search_entries(query, topic=topic, limit=limit):
            text = Template.format_entry(entry)
            if res and length + 1 + len(text) > max_chars:
                break
            res.append(text)
            length += len(text) + (1 if len(res) > 1 else 0)
        return '\n'.join(res)

    @staticmethod
    def describe(name: str) -> str:
        """Full metadata of a core template, or of a catalogue entry: description, interface, example and tests."""
        Template.__init_core_templates()
        entry = next((entry for entry in Template.catalogue_entries()
                      if name in (entry.name, entry.guaranteed) or name in entry.templates), None)
        if entry is None:
            raise ValueError(f"Unknown template: {name}")
        if Template.is_core_template(name):
            template = Template.core_template(name)
            lines = [f"{name} [{entry.topic}]", template.documentation.replace('\n', ' ')]
        else:
            template = Template.core_template(next(member for member in entry.templates
                                                   if Template.__family_of(member)[1]))
            lines = [f"{entry.name} [{entry.topic}]", entry.description,
                     f"Variants: {', '.join(entry.templates)}", f"Shown for: {template.name}"]
        if entry.guaranteed and name != entry.guaranteed:
            lines.append(f"Variant {entry.guaranteed!r}: same output, plus __debug__ atoms if the output is "
                         f"also derived outside the template.")
        lines.append("Interface:")
        for predicate in template.metadata.interface:
            lines.append(f"  {predicate.role:6} {predicate}: {predicate.description}")
        lines.append("Example:")
        lines.extend(f"  {line}" for line in template.metadata.example.split('\n'))
        for test in template.metadata.tests:
            lines.append(f"Test {test.name!r}:" if test.name else "Test:")
            lines.extend(f"  {line}" for line in test.program.split('\n'))
        return '\n'.join(lines)
