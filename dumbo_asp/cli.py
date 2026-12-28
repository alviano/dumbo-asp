"""Command line of dumbo-asp: `dumbo-asp test|expand|search|describe|mcp ...` (also `python -m dumbo_asp ...`)."""
import argparse
import os
import sys
from pathlib import Path

from dumbo_asp import __version__


def _read_program(files: list[Path]):
    """The files as a single program; relative paths of `__input_file__` are made relative to their file."""
    from dumbo_asp.primitives.programs import SymbolicProgram
    from dumbo_asp.primitives.templates import Template
    def read(file: Path) -> str:
        text = file.read_text()
        if "__input_file__" not in text:
            return text
        return str(Template.with_resolved_input_files(SymbolicProgram.parse(text), file.resolve().parent))

    return SymbolicProgram.parse('\n'.join(read(file) for file in files))


def _test(args) -> int:
    from dumbo_asp.primitives.templates import Template
    failed = 0
    Template.TRUST_SCRIPTS = args.trust_scripts
    outcomes = Template.test_program(_read_program(args.files), lint=not args.no_lint, timeout=args.timeout,
                                     jobs=args.jobs or os.cpu_count() or 1)
    for outcome in outcomes:
        if not outcome.passed:
            failed += 1
            print(outcome)
        elif args.verbose:
            print(outcome)
    print(f"{len(outcomes) - failed} passed, {failed} failed")
    return 1 if failed else 0


def _expand(args) -> int:
    from dumbo_asp.primitives.templates import Template
    expansion = Template.expand(_read_program(args.files), prefix=args.prefix)
    header = expansion.header()
    if header:
        print(header)
    print(expansion.program)
    return 0


def _search(args) -> int:
    from dumbo_asp.primitives.templates import Template
    query = ' '.join(args.query)
    if not query and args.topic is None:
        print(Template.catalogue())
    else:
        print(Template.search(query, topic=args.topic, limit=args.limit, max_chars=args.max_chars))
    return 0


def _describe(args) -> int:
    from dumbo_asp.primitives.templates import Template
    print(Template.describe(args.name))
    return 0


def _mcp(args) -> int:
    try:
        from dumbo_asp.mcp_server import server
    except ModuleNotFoundError as error:
        if (error.name or "").split(".")[0] not in ("mcp", "pydantic"):
            raise
        raise ValueError('the MCP server needs the extra "mcp": install dumbo-asp[mcp]') from None
    server.run()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dumbo-asp", description="Utilities for Answer Set Programming.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    command = commands.add_parser("test", help="run the examples and tests of the templates of the files, and their "
                                               "test blocks outside templates")
    command.add_argument("files", nargs="+", type=Path, help="ASP files, read as a single program")
    command.add_argument("--no-lint", action="store_true", help="do not report the lint problems of the templates")
    command.add_argument("-v", "--verbose", action="store_true", help="list also the tests that pass")
    command.add_argument("--timeout", type=float, help="seconds for each test without __timeout__ (default: none)")
    command.add_argument("-j", "--jobs", type=int, default=1,
                         help="run the tests in parallel in this many processes (0: one per CPU; default: 1)")
    command.add_argument("--trust-scripts", action="store_true",
                         help="run any Python script (#script) of the programs, not only the harmless ones: only for "
                              "trusted files, as scripts can run arbitrary code")
    command.set_defaults(run=_test)

    command = commands.add_parser("expand", help="print the program with all templates expanded")
    command.add_argument("files", nargs="+", type=Path, help="ASP files, read as a single program")
    command.add_argument("--prefix", help='ids of the applications: <prefix>_1, <prefix>_2, ... ("auto" for a '
                                          'digest of the program; default: uuids)')
    command.set_defaults(run=_expand)

    command = commands.add_parser("search", help="search the core templates (all of them by topic, without query)")
    command.add_argument("query", nargs="*", help="words to search")
    command.add_argument("--topic", help="restrict to a topic")
    command.add_argument("--limit", type=int, default=10, help="maximum number of entries (default: 10)")
    command.add_argument("--max-chars", type=int, default=2000, help="maximum length of the output (default: 2000)")
    command.set_defaults(run=_search)

    command = commands.add_parser("describe", help="print the full metadata of a core template")
    command.add_argument("name", help='e.g. "@dumbo/transitive closure"')
    command.set_defaults(run=_describe)

    command = commands.add_parser("mcp", help="run a server of the Model Context Protocol, for AI assistants (it needs "
                                              "the extra `mcp`)")
    command.set_defaults(run=_mcp)

    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (OSError, ValueError) as error:
        print(f"dumbo-asp: error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
