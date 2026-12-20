"""The scripts of programs (`#script (python) ... #end.`), and a check that a Python script is harmless.

Scripts run arbitrary code, so tests run only the scripts in a small subset of Python, enough for the functions of
`@f(...)` terms: computing on numbers, strings, symbols and collections. The check is an allow list (a block list
cannot work: dangerous functions are reachable without naming them, as through the frames of generators):

- imports are `from module import name, ...` of `ALLOWED_IMPORTS`;
- names are those defined by the script, and the built-in functions in `ALLOWED_BUILTINS`;
- attributes are in `ALLOWED_ATTRIBUTES` (as `number` of symbols, `append` of lists);
- no name or attribute starts with `_`, and there are no classes, `match` statements, `global` or `nonlocal`.

The check is backed at run time by `SandboxedPython`, which runs the scripts in a namespace of their own (clingo
runs them in the namespace of `__main__`), with only the built-in functions in `ALLOWED_BUILTINS` and an import
function limited to `ALLOWED_IMPORTS`.

A harmless script can still take long or use much memory (as `while True: pass`): give the test a `__timeout__`.
"""
import ast
import builtins
import importlib
from typing import Any

import clingo
import clingo.ast
import clingo.script

ALLOWED_IMPORTS = {
    "clingo": {"Function", "Infimum", "Number", "String", "Supremum", "Symbol", "SymbolType", "Tuple_",
               "parse_term"},
    "clingo.symbol": {"Function", "Infimum", "Number", "String", "Supremum", "Symbol", "SymbolType", "Tuple_",
                      "parse_term"},
    "math": None,  # any public name
    "itertools": None,
    "functools": {"reduce", "lru_cache", "cache", "partial", "cmp_to_key"},
    "fractions": {"Fraction"},
}
"""The modules that scripts can import from, and their names (None for any public name)."""

ALLOWED_BUILTINS = frozenset({
    "True", "False", "None", "abs", "all", "any", "bool", "chr", "dict", "divmod", "enumerate", "filter", "float",
    "frozenset", "int", "isinstance", "len", "list", "map", "max", "min", "next", "iter", "ord", "pow", "range",
    "reversed", "round", "set", "sorted", "str", "sum", "tuple", "zip", "Exception", "ValueError", "TypeError",
    "KeyError", "IndexError", "ZeroDivisionError", "StopIteration", "ArithmeticError",
})
"""The built-in functions and constants that scripts can use."""

ALLOWED_ATTRIBUTES = frozenset({
    # symbols
    "arguments", "match", "name", "negative", "number", "positive", "string", "type",
    "Function", "Infimum", "Number", "String", "Supremum", "Tuple",  # SymbolType
    # numbers
    "numerator", "denominator", "real", "imag", "bit_length", "is_integer", "limit_denominator",
    # strings
    "capitalize", "casefold", "center", "count", "endswith", "find", "index", "isalnum", "isalpha", "isdigit",
    "islower", "isnumeric", "isspace", "isupper", "join", "ljust", "lower", "lstrip", "partition", "removeprefix",
    "removesuffix", "replace", "rfind", "rindex", "rjust", "rpartition", "rsplit", "rstrip", "split", "splitlines",
    "startswith", "strip", "swapcase", "title", "upper", "zfill",
    # lists, dicts and sets
    "append", "clear", "copy", "extend", "insert", "pop", "remove", "reverse", "sort", "get", "items", "keys",
    "values", "setdefault", "update", "popitem", "add", "discard", "difference", "intersection", "union",
    "issubset", "issuperset", "isdisjoint", "symmetric_difference",
})
"""The attributes that scripts can use."""


def scripts_of(program: str) -> list[tuple[str, str]]:
    """The scripts of `program` that clingo would reach, as (language, code): if the program has a syntax error,
    those before it (clingo processes the statements before the error)."""
    scripts: list[tuple[str, str]] = []

    def collect(statement) -> None:
        if statement.ast_type == clingo.ast.ASTType.Script:
            scripts.append((statement.name, statement.code))

    try:
        clingo.ast.parse_string(program, collect, logger=lambda code, message: None)
    except RuntimeError:
        pass
    return scripts


def unsafe_reason(language: str, code: str) -> str | None:
    """Why the script is not harmless (see the module), or None if it is."""
    if language != "python":
        return f"{language} scripts are not supported"
    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return f"syntax error: {error.msg}"
    defined = {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    defined.update(node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and
                   isinstance(node.ctx, (ast.Store, ast.Del)))
    defined.update(node.arg for node in ast.walk(tree) if isinstance(node, ast.arg))
    defined.update(node.name for node in ast.walk(tree) if isinstance(node, ast.ExceptHandler) and node.name)
    for name in sorted(defined):
        if hasattr(builtins, name):  # as `open = open`: the name would be looked up in the built-in functions
            return f"the name {name} (a built-in function)"
    for node in ast.walk(tree):
        if isinstance(node, (ast.ImportFrom, ast.Import)):
            if isinstance(node, ast.Import) or node.level != 0 or node.module not in ALLOWED_IMPORTS:
                module = node.module if isinstance(node, ast.ImportFrom) else node.names[0].name
                return f"import of {module} (only `from module import name` of {', '.join(ALLOWED_IMPORTS)})"
            importable = ALLOWED_IMPORTS[node.module]
            for alias in node.names:
                if alias.name == "*" or alias.name.startswith("_") or \
                        (importable is not None and alias.name not in importable):
                    return f"import of {alias.name} from {node.module}"
                if hasattr(builtins, alias.asname or alias.name):
                    return f"the name {alias.asname or alias.name} (a built-in function)"
                defined.add(alias.asname or alias.name)
        elif isinstance(node, (ast.ClassDef, ast.Match, ast.Global, ast.Nonlocal)):
            return f"{type(node).__name__.lower()} statements"
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr not in ALLOWED_ATTRIBUTES:
            return f"the attribute {node.attr}"
        names = [node.id] if isinstance(node, ast.Name) else [node.arg] if isinstance(node, ast.arg) else \
            [node.name] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else \
            [alias.asname or alias.name for alias in node.names] if isinstance(node, ast.ImportFrom) else []
        for name in names:
            if name.startswith("_"):
                return f"the name {name}"
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and \
                node.id not in defined and node.id not in ALLOWED_BUILTINS:
            return f"the name {node.id}"
    return None


def unsafe_scripts(program: str) -> list[str]:
    """The reasons why the scripts of `program` are not harmless (empty if there are no scripts, or they are)."""
    return [reason for language, code in scripts_of(program)
            if (reason := unsafe_reason(language, code)) is not None]


def _restricted_import(name, globals=None, locals=None, fromlist=(), level=0):  # noqa: A002 (the signature of import)
    importable = ALLOWED_IMPORTS.get(name, set()) if level == 0 else set()
    if not fromlist or name not in ALLOWED_IMPORTS or any(
            item.startswith("_") or (importable is not None and item not in importable) for item in fromlist):
        raise ImportError(f"import of {name} {list(fromlist or ())} is not allowed in harmless scripts")
    return importlib.import_module(name)


class SandboxedPython(clingo.script.Script):
    """The runner of Python scripts in tests: scripts run in a namespace of their own, reset by `reset`; unless
    trusted, with only the built-in functions in `ALLOWED_BUILTINS` and the imports in `ALLOWED_IMPORTS`."""

    __registered: "SandboxedPython | None" = None

    def __init__(self) -> None:
        self.namespace: dict[str, Any] = {}
        self.reset(trusted=False)

    @classmethod
    def install(cls, *, trusted: bool) -> None:
        """Run the Python scripts of the clingo of this process with a fresh namespace (see `reset`)."""
        if SandboxedPython.__registered is None:
            SandboxedPython.__registered = cls()
            clingo.script.register_script("python", SandboxedPython.__registered)
        SandboxedPython.__registered.reset(trusted=trusted)

    def reset(self, *, trusted: bool) -> None:
        """Forget the scripts run so far; then run them with all built-in functions if `trusted`."""
        allowed = dict(vars(builtins)) if trusted else \
            {name: getattr(builtins, name) for name in ALLOWED_BUILTINS} | {"__import__": _restricted_import}
        self.namespace = {"__builtins__": allowed, "__name__": "__script__"}

    def execute(self, location, code: str) -> None:
        exec(code, self.namespace, self.namespace)  # noqa: S102 (checked by unsafe_reason, unless trusted)

    def call(self, location, name: str, arguments):
        return self.namespace[name](*arguments)

    def callable(self, name: str) -> bool:
        return callable(self.namespace.get(name))

    def main(self, control) -> None:
        self.namespace["main"](control)
