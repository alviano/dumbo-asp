"""The documentation in docs/ is up to date, its programs run, and its links lead somewhere."""
import importlib.util
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from dumbo_asp.cli import main
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

DOCS = Path(__file__).resolve().parents[1] / "docs"
GUIDES = sorted((DOCS / "guides").glob("*.md"))
PROGRAMS = sorted((DOCS / "guides").glob("*.asp"))

spec = importlib.util.spec_from_file_location("build_reference", DOCS / "build_reference.py")
assert spec is not None and spec.loader is not None
build_reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_reference)


def ids(path: Path) -> str:
    return path.stem


def flat(text: str) -> str:
    return "\n".join(line.strip() for line in text.strip().splitlines())


def test_reference_is_up_to_date():
    pages = build_reference.pages()
    assert sorted(pages) == sorted(path.name for path in (DOCS / "reference").glob("*.md"))
    old = [name for name, text in pages.items() if (DOCS / "reference" / name).read_text() != text]
    assert not old, "run: python docs/build_reference.py"


def test_reference_has_every_template():
    text = "\n".join(build_reference.pages().values())
    for entry in Template.catalogue_entries():
        if entry.name.startswith("@dumbo/"):  # not those registered by other tests
            assert f"### `{entry.name}`\n" in text


@pytest.mark.parametrize("path", PROGRAMS, ids=ids)
def test_program(path):
    outcomes = Template.test_program(SymbolicProgram.parse(path.read_text()))
    assert len(outcomes) >= 2
    assert not [outcome.failure for outcome in outcomes if not outcome.passed]


@pytest.mark.parametrize("path", GUIDES, ids=ids)
def test_guide_shows_its_program(path):
    text = path.read_text()
    whole = re.search(r"<!-- program: (\S+) -->\n```prolog\n(.*?)```\n", text, re.DOTALL)
    assert whole
    assert whole.group(2) == (path.parent / whole.group(1)).read_text()
    fragments = re.findall(r"(?:<!-- from: (\S+) -->\n)?```prolog\n(.*?)```\n", text[:whole.start()], re.DOTALL)
    assert fragments
    for source, fragment in fragments:
        assert flat(fragment) in flat((path.parent / (source or whole.group(1))).read_text())


@pytest.mark.skipif(shutil.which("clingo") is None, reason="needs the clingo executable")
@pytest.mark.parametrize("path", GUIDES, ids=ids)
def test_guide_shows_the_output_of_clingo(path, tmp_path, capsys):
    text = path.read_text()
    output = re.search(r"\| clingo .*\n(.*\n(?:Optimization: (\d+)\n)?[A-Z ]+)\n```", text)
    assert output
    answer, cost = output.group(1).splitlines()[0], output.group(2)
    assert main(["expand", str(path.with_suffix(".asp"))]) == 0
    program = tmp_path / "program.lp"
    # the answer shown is one of the (optimal) answer sets: ask for its atoms
    shown = "".join(f"\n:- not {atom}." for atom in answer.split())
    program.write_text(capsys.readouterr().out + (shown if cost else "\n#include <incmode>.\n"))
    result = subprocess.run(["clingo", str(program), "--verbose=1"], capture_output=True, text=True, timeout=60).stdout
    assert output.group(1).splitlines()[-1] in result
    if cost:
        assert f"Optimization : {cost}\n" in result
        assert sorted(answer.split()) in [sorted(line.split()) for line in result.splitlines()]
    else:  # the number of actions
        steps = len(answer.split())
        assert any(line.startswith("do(") and len(line.split()) == steps for line in result.splitlines())


def test_links():
    def anchors(path: Path) -> set[str]:
        headings = re.findall(r"^#+ (.*)$", re.sub(r"```.*?```", "", path.read_text(), flags=re.DOTALL), re.MULTILINE)
        return {build_reference.anchor(re.sub(r"\[(.*?)\]\(.*?\)", r"\1", heading)) for heading in headings}

    known: dict[Path, set[str]] = {}
    broken = []
    for path in sorted(DOCS.rglob("*.md")):
        text = re.sub(r"```.*?```", "", path.read_text(), flags=re.DOTALL)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if target.startswith("https://"):
                continue
            file, _, fragment = target.partition("#")
            place = (path.parent / file).resolve() if file else path
            if not place.exists():
                broken.append((path.name, target))
            elif fragment and fragment not in known.setdefault(place, anchors(place)):
                broken.append((path.name, target))
    assert not broken


def test_template_names():
    """The templates named in the guides exist."""
    for path in [DOCS / "README.md", *GUIDES]:
        for name in re.findall(r"@dumbo/([^\"`]+)[\"`]", path.read_text()):
            assert Template.is_core_template(f"@dumbo/{name}"), f"{path.name}: {name}"
