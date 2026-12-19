import os
from pathlib import Path
from typing import Final
from uuid import uuid4

import clingo.ast
import typeguard


def typechecked(target):
    """`typeguard.typechecked` if the environment variable DUMBO_ASP_TYPECHECK is set (e.g. in tests), else no-op.

    Instrumenting classes with typeguard costs seconds at import time, and runtime checks slow down every call.
    """
    return typeguard.typechecked(target) if os.environ.get("DUMBO_ASP_TYPECHECK") else target


PROJECT_ROOT: Final = Path(__file__).parent.parent
NEW_LINE_SYMBOL: Final = '⏎'


@typechecked
def extract_parsed_string(string: str, location: clingo.ast.Location) -> str:
    """The part of `string` in the given location (lines and columns start from 1; the end column is excluded)."""
    lines = string.split('\n')
    res = []
    if location.begin.line == location.end.line:
        res.append(lines[location.begin.line - 1][location.begin.column - 1:location.end.column - 1])
    else:
        res.append(lines[location.begin.line - 1][location.begin.column - 1:])
        res.extend(lines[location.begin.line:location.end.line - 1])
        res.append(lines[location.end.line - 1][:location.end.column - 1])
    return '\n'.join(line for line in res)


@typechecked
def insert_in_parsed_string(addendum: str, string: str, line: int, column: int) -> str:
    """`string` with `addendum` inserted before the given line and column (both starting from 1)."""
    lines = string.split('\n')
    lines[line - 1] = lines[line - 1][:column - 1] + addendum + lines[line - 1][column - 1:]
    return '\n'.join(lines)


@typechecked
def replace_in_parsed_string(string: str, location: clingo.ast.Location, new_content: str) -> str:
    """`string` with the part in the given location replaced by `new_content`."""
    lines = string.split('\n')
    lines[location.begin.line - 1] = lines[location.begin.line - 1][:location.begin.column - 1] + \
                                     new_content + \
                                     lines[location.end.line - 1][location.end.column - 1:]
    lines = lines[:location.begin.line] + lines[location.end.line:]
    return '\n'.join(line for line in lines)


@typechecked
def one_line(string: str) -> str:
    """`string` on one line, with each newline replaced by `NEW_LINE_SYMBOL`."""
    return NEW_LINE_SYMBOL.join(string.split('\n'))


def uuid() -> str:
    """A random UUID with underscores instead of hyphens, usable in ASP identifiers (it may start with a digit)."""
    return str(uuid4()).replace('-', '_')
