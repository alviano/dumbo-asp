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


def _split(line: str, column: int) -> tuple[str, str]:
    """`line` split before the given column, which counts bytes of UTF-8 from 1 (as clingo locations do)."""
    data = line.encode()
    return data[:column - 1].decode(), data[column - 1:].decode()


@typechecked
def extract_parsed_string(string: str, location: clingo.ast.Location) -> str:
    """The part of `string` in the given location (lines and columns start from 1; the end column is excluded).

    Columns count bytes of the UTF-8 encoding of the line, as in clingo locations.
    """
    lines = string.split('\n')
    if location.begin.line == location.end.line:
        line = lines[location.begin.line - 1]
        return _split(_split(line, location.end.column)[0], location.begin.column)[1]
    res = [_split(lines[location.begin.line - 1], location.begin.column)[1]]
    res.extend(lines[location.begin.line:location.end.line - 1])
    res.append(_split(lines[location.end.line - 1], location.end.column)[0])
    return '\n'.join(res)


@typechecked
def insert_in_parsed_string(addendum: str, string: str, line: int, column: int) -> str:
    """`string` with `addendum` inserted before the given line and column (both starting from 1; columns count bytes
    of UTF-8, as in clingo locations)."""
    lines = string.split('\n')
    before, after = _split(lines[line - 1], column)
    lines[line - 1] = before + addendum + after
    return '\n'.join(lines)


@typechecked
def replace_in_parsed_string(string: str, location: clingo.ast.Location, new_content: str) -> str:
    """`string` with the part in the given location replaced by `new_content` (columns count bytes of UTF-8, as in
    clingo locations)."""
    lines = string.split('\n')
    lines[location.begin.line - 1] = _split(lines[location.begin.line - 1], location.begin.column)[0] + \
        new_content + _split(lines[location.end.line - 1], location.end.column)[1]
    lines = lines[:location.begin.line] + lines[location.end.line:]
    return '\n'.join(lines)


@typechecked
def one_line(string: str) -> str:
    """`string` on one line, with each newline replaced by `NEW_LINE_SYMBOL`."""
    return NEW_LINE_SYMBOL.join(string.split('\n'))


def uuid() -> str:
    """A random UUID with underscores instead of hyphens, usable in ASP identifiers (it may start with a digit)."""
    return str(uuid4()).replace('-', '_')
