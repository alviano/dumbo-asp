import pytest

from dumbo_asp.primitives.scripts import SandboxedPython, scripts_of, unsafe_reason, unsafe_scripts

HARMLESS = [
    "from clingo import Number, String, Function, SymbolType\n"
    "def double(x):\n    return Number(x.number * 2)\n"
    "def name(x):\n    return String(x.name.upper()) if x.type == SymbolType.Function else x\n",
    "from math import gcd, isqrt\nfrom functools import lru_cache\n"
    "@lru_cache(maxsize=None)\ndef fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n",
    "from itertools import combinations\n"
    "def pairs(xs):\n    return [Tuple_(list(p)) for p in combinations(xs.arguments, 2)]\nfrom clingo import Tuple_\n",
    "def f(x):\n    try:\n        return x.number // 0\n    except ZeroDivisionError as e:\n        return x\n",
    "def g(xs):\n    d = {}\n    for k, v in zip(range(3), 'abc'):\n        d.setdefault(k, []).append(v)\n"
    "    return sorted(d.items(), key=lambda kv: -kv[0])\n",
    "def h(x):\n    return f'{x.number:>5}'\n",
]

ESCAPES = [
    "import os\nos.system('id')\n",
    "from os import system\nsystem('id')\n",
    "from subprocess import run\n",
    "import math\n",
    "from math import *\n",
    "from functools import update_wrapper\n",
    "from clingo import Control\n",
    "__import__('os').system('id')\n",
    "eval('1')\n",
    "exec('1')\n",
    "open('/etc/passwd')\n",
    "getattr(1, 'real')\n",
    "().__class__.__base__.__subclasses__()\n",
    "x = (y for y in ())\nx.gi_frame.f_builtins['eval']('1')\n",
    "def f():\n    yield 1\nf().gi_frame\n",
    "'{0.__globals__}'.format(len)\n",
    "type(1).mro()\n",
    "breakpoint()\n",
    "globals()['x'] = 1\n",
    "vars()\n",
    "class C:\n    pass\n",
    "match 1:\n    case int(real=r):\n        pass\n",
    "def f():\n    global x\n",
    "_x = 1\n",
    "from math import gcd as _g\n",
    "from .x import y\n",
    "compile('1', 'x', 'eval')\n",
    "print(1)\n",
    "def f(x):\n    return x.__class__\n",
    "def f(e):\n    try:\n        pass\n    except Exception as e:\n        return e.with_traceback\n",
    "open = open\n",
    "def f(eval=eval):\n    return eval\n",
    "for getattr in [getattr]:\n    pass\n",
    "from math import gcd as open\n",
    "len = 1\n",
]


@pytest.mark.parametrize("code", HARMLESS)
def test_harmless_scripts(code):
    assert unsafe_reason("python", code) is None


@pytest.mark.parametrize("code", ESCAPES)
def test_scripts_that_may_not_be_harmless(code):
    assert unsafe_reason("python", code) is not None


def test_other_languages_and_syntax_errors():
    assert unsafe_reason("lua", "function f() end") == "lua scripts are not supported"
    assert unsafe_reason("python", "def (:") is not None


def test_scripts_of_programs():
    program = "#script (python)\nx = 1\n#end.\np.\n#script (python)\nimport os\n#end.\n"
    assert [language for language, _ in scripts_of(program)] == ["python", "python"]
    assert unsafe_scripts(program) == ["import of os (only `from module import name` of clingo, clingo.symbol, math, "
                                       "itertools, functools, fractions)"]
    assert scripts_of("p :- q.") == []
    assert [language for language, _ in scripts_of("#script (python)\nx = 1\n#end.\np :- .")] == ["python"]


def test_sandbox_namespace_and_builtins():
    sandbox = SandboxedPython()
    sandbox.execute(None, "from math import gcd\nfrom clingo.symbol import Number\ndef f(x):\n    return gcd(x, 6)\n")
    assert sandbox.callable("f") and sandbox.call(None, "f", [4]) == 2
    for code in ["open('/dev/null')", "import os", "from os import system", "from math import _x",
                 "x = pytest", "from clingo import Control"]:
        with pytest.raises((NameError, ImportError)):
            sandbox.execute(None, code)
    sandbox.reset(trusted=False)
    assert not sandbox.callable("f")
    sandbox.reset(trusted=True)
    sandbox.execute(None, "import os\nx = os.sep")
    assert sandbox.namespace["x"]


def test_a_conditional_definition_does_not_reach_the_globals_of_main():
    code = "if False:\n    pytest = 0\nx = pytest\n"
    assert unsafe_reason("python", code) is None  # the check alone accepts it...
    with pytest.raises(NameError):  # ...but scripts do not see the namespace of __main__
        SandboxedPython().execute(None, code)
