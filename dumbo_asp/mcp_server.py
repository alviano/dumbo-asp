"""A server of the Model Context Protocol (`dumbo-asp mcp`, with the extra `mcp`): an AI assistant finds the core
templates, and tests, solves and explains the programs it writes."""
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from dumbo_asp import __version__
from dumbo_asp.mcp_tasks import TaskError, run_task
from dumbo_asp.primitives.templates import Template

INSTRUCTIONS = """\
Tools to write programs of Answer Set Programming (clingo 5.8), with the templates of dumbo-asp: tested groups of rules, \
as the transitive closure of a relation or the connected regions of a grid.

- Look for a template (search_templates, describe_template) before writing rules for graphs, grids, orderings, scheduling \
or planning. A simple constraint needs no template.
- A template is applied with __apply_template__("@dumbo/transitive closure", (relation, link), (closure, reach)). \
Each pair is (predicate of the template, predicate of the program). Predicates must have the arity in the interface: \
node/1 takes one term, so a cell is node((X,Y)).
- Check each program: solve_program on a small instance, or test_program with tests as \
__test__. link(a,b). __expect_true__(reach(a,b)). __end_test__.
- If there are no answer sets, use why_incoherent; if an atom is unexpectedly true or false, use explain_atoms.
- Programs cannot read files, and only test_program runs scripts, if harmless."""

Program = Annotated[str, Field(description="an ASP program, also with templates")]
TimeLimit = Annotated[int, Field(description="seconds", ge=1, le=300)]

server = MCPServer("dumbo-asp", version=__version__, instructions=INSTRUCTIONS, log_level="WARNING")
READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False)


def _task(name: str, **arguments) -> str:
    try:
        return run_task(name, **arguments)
    except TaskError as error:
        raise ToolError(str(error)) from None


@server.tool(annotations=READ_ONLY)
def search_templates(
        query: Annotated[str, Field(description='words, e.g. "grid connected"; empty: all the templates')] = "",
        topic: Annotated[str | None, Field(description=f"one of: {', '.join(Template.TOPICS)}")] = None,
) -> str:
    """The core templates for the words of the query, with their predicates and an example of application."""
    if topic is not None and topic.lower() not in (known.lower() for known in Template.TOPICS):
        raise ToolError(f"There is no topic {topic!r}. The topics are: {', '.join(Template.TOPICS)}")
    found = Template.search(query, topic=topic, max_chars=6000) if query.strip() else Template.catalogue(topic)
    return found or f"No template for {query!r}: try other words, or an empty query to list all of them."


@server.tool(annotations=READ_ONLY)
def describe_template(
        name: Annotated[str, Field(description='the exact name, e.g. "@dumbo/transitive closure"')],
) -> str:
    """The full description of a core template: its predicates, an example, and its tests."""
    try:
        return Template.describe(name)
    except ValueError as error:
        similar = [entry.name for entry in Template.search_entries(name.removeprefix("@dumbo/"), limit=5)]
        raise ToolError(f"{error}. Similar ones: {', '.join(similar)}" if similar else str(error)) from None


@server.tool(annotations=READ_ONLY)
def expand_program(program: Program, time_limit: TimeLimit = 20) -> str:
    """The program with its templates replaced by plain rules, for clingo or ASP Chef, and the clingo options they suggest."""
    return _task("expand", program=program, time_limit=time_limit)


@server.tool(annotations=READ_ONLY)
def test_program(program: Program, time_limit: TimeLimit = 20) -> str:
    """Run the tests in the program (__test__. ... __end_test__. blocks), and those of the templates it defines."""
    return _task("test", program=program, time_limit=time_limit)


@server.tool(annotations=READ_ONLY)
def solve_program(
        program: Program,
        models: Annotated[int, Field(description="how many answer sets, or optimal ones; 0: all", ge=0)] = 1,
        time_limit: TimeLimit = 20,
) -> str:
    """The answer sets of the program (separated by §), or the optimal ones if it has weak constraints or #minimize."""
    return _task("solve", program=program, models=models, time_limit=time_limit)


@server.tool(annotations=READ_ONLY)
def explain_atoms(
        program: Program,
        atoms: Annotated[str, Field(description='the atoms to explain, as facts: "a. b(1)."; true or false ones')],
        answer_set: Annotated[str, Field(description="all the true atoms, as facts; default: the first answer set")] = "",
        time_limit: TimeLimit = 20,
) -> str:
    """Why some atoms are true or false in an answer set. For small programs, without aggregates (except in choices)."""
    return _task("explain", program=program, atoms=atoms, answer_set=answer_set, time_limit=time_limit)


@server.tool(annotations=READ_ONLY)
def why_incoherent(program: Program, time_limit: TimeLimit = 20) -> str:
    """For a program without answer sets: a minimal set of its constraints that cannot be satisfied together."""
    return _task("why_incoherent", program=program, time_limit=time_limit)
