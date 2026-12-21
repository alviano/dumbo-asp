import subprocess
import sys
from pathlib import Path

import pytest

from dumbo_asp import __version__
from dumbo_asp.cli import main

USER_PROGRAM = Path(__file__).parent / "templates/user_templates.asp"


def test_test_command_reports_failures_and_exit_code(capsys):
    assert main(["test", str(USER_PROGRAM)]) == 1
    out = capsys.readouterr().out
    assert "FAIL @my/quadruple, wrong on purpose" in out
    assert "PASS" not in out
    assert out.strip().endswith("4 passed, 1 failed")


def test_test_command_verbose(capsys):
    main(["test", "-v", str(USER_PROGRAM)])
    assert "PASS program, sizes are quadrupled" in capsys.readouterr().out


def test_test_command_passes(tmp_path, capsys):
    file = tmp_path / "ok.asp"
    file.write_text("a. __test__. __expect_true__(a). __end_test__.")
    assert main(["test", str(file)]) == 0
    assert capsys.readouterr().out.strip() == "1 passed, 0 failed"


def test_expand_command(capsys):
    assert main(["expand", str(USER_PROGRAM), "--prefix", "p"]) == 0
    out = capsys.readouterr().out
    assert "big((2*X)) :- __twice_p_" in out
    assert "__test__" not in out


def test_search_and_describe_commands(capsys):
    assert main(["search", "connected undirected"]) == 0
    assert "@dumbo/connected undirected graph" in capsys.readouterr().out
    assert main(["search"]) == 0
    assert "# graphs" in capsys.readouterr().out
    assert main(["describe", "@dumbo/transitive closure"]) == 0
    assert "Example:" in capsys.readouterr().out


def test_errors_exit_with_2(capsys):
    assert main(["describe", "@dumbo/no such template"]) == 2
    assert "Unknown template" in capsys.readouterr().err
    assert main(["test", "no/such/file.asp"]) == 2


def test_version_and_module_entry_point():
    with pytest.raises(SystemExit):
        main(["--version"])
    result = subprocess.run([sys.executable, "-m", "dumbo_asp", "--version"], capture_output=True, text=True)
    assert result.stdout.strip() == f"dumbo-asp {__version__}"
