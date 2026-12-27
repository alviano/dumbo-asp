import asyncio
import subprocess
import sys

import pytest

from dumbo_asp import cli, mcp_tasks
from dumbo_asp.mcp_tasks import TASKS, TaskError, run_task

pytest.importorskip("mcp")

LINKS = 'link(a,b). link(b,c). __apply_template__("@dumbo/transitive closure", (relation, link), (closure, reach)).'
TOO_HARD = "1 {p(X,Y) : Y = 1..12} 1 :- X = 1..13. :- p(X,Y), p(Z,Y), X < Z."


def task(name, program, time_limit=20, **arguments):
    return TASKS[name](program, time_limit, **arguments)


def call(tool, **arguments):
    from mcp import Client

    from dumbo_asp.mcp_server import server

    async def the_call():
        async with Client(server) as client:
            result = await client.call_tool(tool, arguments)
            return ("ERROR " if result.is_error else "") + result.content[0].text
    return asyncio.run(the_call())


def test_search_and_describe_templates():
    assert "@dumbo/connected undirected graph" in call("search_templates", query="connected undirected")
    assert "# closures" in call("search_templates")
    assert "topics are: graphs" in call("search_templates", topic="nope")
    assert call("search_templates", query="xyzxyz").startswith("No template")
    assert "Example:" in call("describe_template", name="@dumbo/transitive closure")
    assert "Similar ones: @dumbo/transitive closure" in call("describe_template", name="@dumbo/transitiv closure")


def test_tools_run_tasks_in_a_process():
    assert "reach(X,Y) :- link(X,Y)." in call("expand_program", program=LINKS)
    assert call("solve_program", program="a.") == "1 answer set (there may be others):\na."
    assert "1 passed, 0 failed" in call("test_program", program="a. __test__. __expect_true__(a). __end_test__.")
    assert "b is true: derived by b :- a." in call("explain_atoms", program="a. b :- a.", atoms="b.")
    assert ":- a." in call("why_incoherent", program="a. :- a.")
    assert call("solve_program", program="a :- .b").startswith("ERROR")


def test_solve():
    assert task("solve", LINKS + "#show reach/2.", models=0) == \
        "1 answer set (all of them):\nreach(a,b). reach(a,c). reach(b,c)."
    assert task("solve", "{a}.", models=0) == "2 answer sets (all of them):\n(no atoms)\n§\na."
    assert task("solve", "a. :- a.").startswith("No answer sets")
    assert task("solve", TOO_HARD, time_limit=1) == "Unknown: no answer set found in 1 seconds."
    assert "Warnings:" in task("solve", "a :- b.")


@pytest.mark.parametrize("models, expected", [(1, "Optimal cost: 1:\na."), (0, "Optimal cost: 1:\na.")])
def test_solve_gives_the_best_answer_sets(models, expected):
    assert task("solve", "1 {a; b; c}. #minimize {1,a : a; 3,b : b; 2,c : c}.", models=models) == expected


def test_solve_gives_the_best_answer_set_found_in_time():
    program = "1 {p(X,Y) : Y = 1..9} 1 :- X = 1..40. :~ p(X,Y), p(Z,Y), X < Z. [1,X,Z]"
    assert task("solve", program, time_limit=1).startswith("Best found, not proven optimal, cost: ")


@pytest.mark.parametrize("name", ["solve", "expand", "test"])
@pytest.mark.parametrize("program", ['#include "secret.lp".', "a. __test__. __input_file__(\"secret.lp\"). __end_test__."])
def test_programs_cannot_read_files(name, program):
    with pytest.raises(TaskError, match="is not available here"):
        task(name, program)


def test_scripts_do_not_run():
    script = "#script (python)\nimport os\ndef f(): return os.getcwd()\n#end.\n"
    with pytest.raises(TaskError, match="scripts"):
        task("solve", script + "a(@f()).")
    assert "0 passed, 1 failed" in task("test", script + "a(@f()). __test__. __expect_true__(a(1)). __end_test__.")


def test_theories_can_only_be_tested():
    with pytest.raises(TaskError, match="needs the theory dl"):
        task("solve", "__theory__(dl). &diff{x-y} <= 3.")


def test_test_without_tests():
    assert task("test", "a.").startswith("There are no tests")


def test_explain():
    program = "{a}. b :- a. c :- b, not d. e :- d."
    explanation = task("explain", program, atoms="c. e.", answer_set="a. b. c.")
    assert "c is true: derived by c :- b, not d. (because of b, d)" in explanation
    assert "d is false: no rule can derive it" in explanation
    for wrong in ("b.", "a.", "a. b. c. z."):
        with pytest.raises(TaskError, match="not an answer set"):
            task("explain", program, atoms="b.", answer_set=wrong)
    with pytest.raises(TaskError, match="no answer sets"):
        task("explain", "a. :- a.", atoms="a.")


def test_why_incoherent():
    answer = task("why_incoherent", "{a}. {z}. :- not a. b :- a. :- b. :- z.")
    assert "together, and without any of them they can" in answer
    assert ":- not a." in answer and ":- b." in answer and ":- z." not in answer
    assert task("why_incoherent", "{a}. :- a.") == "The program has answer sets."
    assert "also without its constraints" in task("why_incoherent", "a :- not a. {b}. :- b.")
    assert task("why_incoherent", TOO_HARD, time_limit=1).startswith("Unknown")


def test_a_task_that_does_not_end_is_stopped(monkeypatch):
    monkeypatch.setattr(mcp_tasks, "GRACE", 0)
    with pytest.raises(TaskError, match="did not end in 2 seconds"):
        run_task("solve", program="p(1..3000). q(X,Y,Z) :- p(X), p(Y), p(Z).", time_limit=2)


def test_a_task_that_crashes(monkeypatch):
    monkeypatch.setenv("PYTHONHOME", "/nowhere")  # Python does not start
    with pytest.raises(TaskError, match="The task ended with status 1. "):
        run_task("solve", program="a.", time_limit=1)


def test_tasks_do_not_import_from_the_current_directory(tmp_path, monkeypatch):
    (tmp_path / "json.py").write_text("raise SystemExit('planted')")
    monkeypatch.chdir(tmp_path)
    assert run_task("expand", program="a.", time_limit=20) == "a."


def test_main(monkeypatch, capsys):
    import io
    for program, status, out in [("a.", 0, "a.\n"), ("a", mcp_tasks.FAILED, None)]:
        monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(
            f'{{"time_limit": 5, "program": "{program}"}}'.encode())))
        monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(io.BytesIO(), encoding="utf-8"))
        monkeypatch.setattr(sys, "argv", ["mcp_tasks", "expand"])
        assert mcp_tasks.main() == status
        sys.stdout.flush()
        if out:
            assert sys.stdout.buffer.getvalue().decode() == out


def test_long_output_is_cut():
    assert mcp_tasks.shortened("x" * 30, 10) == "x" * 10 + "… [20 more characters]"


def test_the_command_speaks_the_protocol_on_the_standard_streams():
    from mcp import Client
    from mcp.client.stdio import StdioServerParameters, stdio_client

    async def the_call():
        parameters = StdioServerParameters(command=sys.executable, args=["-m", "dumbo_asp", "mcp"])
        async with Client(stdio_client(parameters)) as client:
            return (await client.call_tool("solve_program", {"program": "a."})).content[0].text
    assert asyncio.run(the_call()).endswith("a.")


def test_the_command_without_the_extra(monkeypatch, capsys):
    monkeypatch.setitem(sys.modules, "mcp", None)
    monkeypatch.delitem(sys.modules, "dumbo_asp.mcp_server", raising=False)
    monkeypatch.delitem(sys.modules, "mcp.server", raising=False)
    assert cli.main(["mcp"]) == 2
    assert "dumbo-asp[mcp]" in capsys.readouterr().err


def test_the_library_does_not_need_the_extra():
    code = "import sys, dumbo_asp.cli, dumbo_asp.mcp_tasks; sys.exit('mcp' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code]).returncode == 0
