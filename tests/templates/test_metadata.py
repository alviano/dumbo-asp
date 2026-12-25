import re
from pathlib import Path

import pytest

from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template


@pytest.mark.parametrize("name", Template.core_template_names())
def test_core_template_has_complete_metadata(name):
    assert Template.core_template(name).lint() == ()


@pytest.mark.parametrize("name", Template.core_template_names())
def test_core_template_example_and_tests(name):
    Template.core_template(name).run_tests()


def test_run_test_detects_wrong_expectation():
    template = Template.core_template("@dumbo/transitive closure")
    with pytest.raises(Template.TestFailure):
        template.run_test(Template.TestCase(
            'parent(a,b). parent(b,c). __apply_template__("@dumbo/transitive closure", (relation, parent), '
            '(closure, ancestor)). __expect_model__(ancestor(a,b), ancestor(b,c)).'))
    with pytest.raises(Template.TestFailure):
        template.run_test(Template.TestCase(
            'parent(a,b). __apply_template__("@dumbo/transitive closure", (relation, parent)). __expect__(unsat).'))


def test_metadata_of_user_templates():
    program, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/double").
    __doc__("Double the numbers in `number/1`.").
    __topic__("utilities").
    __input__(number, 1, "the numbers").
    __output__(double, 1, "twice the numbers").
    __example__.
        n(1). n(3).
        __apply_template__("@test/double", (number, n), (double, d)).
        __expect_model__(d(2), d(6)).
    __end_example__.
    double(2*X) :- number(X).
__end__.
    """), return_templates=True)
    template = templates["@test/double"]
    assert len(program) == 0
    assert template.metadata.topic == "utilities"
    assert [str(predicate) for predicate in template.metadata.inputs] == ["number/1"]
    assert [str(predicate) for predicate in template.metadata.outputs] == ["double/1"]
    assert template.lint() == ()
    template.run_tests()
    with pytest.raises(Template.TestFailure):
        template.run_test(Template.TestCase('n(1). __apply_template__("@test/double", (number, n), (double, d)). '
                                            '__expect_model__(d(3)).'))


def test_metadata_atoms_are_not_part_of_the_instantiated_program():
    template = Template.core_template("@dumbo/transitive closure")
    assert "__topic__" not in str(template.program)
    assert "__example__" not in str(template.program)
    assert "__expect" not in str(template.program)


@pytest.mark.parametrize("old", ['__example__("a.").', '__test__("a.", "SAT").'])
def test_one_line_example_and_tests_are_rejected(old):
    with pytest.raises(ValueError, match="is a block of rules"):
        Template.expand_program(SymbolicProgram.parse(f'__template__("@test/old"). {old} __end__.'))


def test_example_runs_as_a_test():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/fails").
    __example__.
        __apply_template__("@test/fails").
    __end_example__.
    :- not a.
__end__.
    """), return_templates=True)
    with pytest.raises(Template.TestFailure, match="test 'example': expected SAT"):
        templates["@test/fails"].run_tests()
    assert "missing tests: add expectations to __example__, or a __test__ block" in templates["@test/fails"].lint()


def test_lint_reports_undeclared_predicates():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/undeclared").
    __doc__("Some doc.").
    __topic__("utilities").
    __input__(a, 1, "declared and used").
    __input__(c, 1, "declared, not used").
    __example__.
        __apply_template__("@test/undeclared").
        __expect__(sat).
    __end_example__.
    b(X) :- a(X).
__end__.
    """), return_templates=True)
    problems = templates["@test/undeclared"].lint()
    assert "b/1 is used but not declared by __input__ or __output__" in problems
    assert "c/1 is declared but not used" in problems



def test_lint_checks_the_role_of_predicates():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/roles").
    __doc__("Some doc.").
    __topic__("utilities").
    __input__(a, 1, "read").
    __input__(a, 1, "read again").
    __input__(c, 1, "derived, but declared as input").
    __output__(b, 1, "read, but declared as output").
    __example__.
        a(1).
        __apply_template__("@test/roles").
        __expect__(sat).
    __end_example__.
    c(X) :- a(X).
    :- b(X), c(X).
__end__.
    """), return_templates=True)
    assert templates["@test/roles"].lint() == (
        "a/1 is declared twice by __input__",
        "b/1 is declared by __output__ but the template never derives it",
        "c/1 is declared by __input__ but the template derives it (declare it by __output__ too if the template "
        "extends it)",
    )


def test_lint_accepts_a_predicate_both_input_and_output():
    _, templates = Template.expand_program(SymbolicProgram.parse("""
__template__("@test/extend").
    __doc__("Some doc.").
    __topic__("utilities").
    __input__(reach, 1, "the nodes reached at the start").
    __input__(link, 2, "the links").
    __output__(reach, 1, "the nodes reached").
    __example__.
        reach(1).
        link(1,2).
        __apply_template__("@test/extend").
        __expect_true__(reach(2)).
    __end_example__.
    reach(Y) :- reach(X), link(X,Y).
__end__.
    """), return_templates=True)
    assert templates["@test/extend"].lint() == ()

def test_catalogue_groups_variants():
    entries = Template.catalogue_entries()
    names = [entry.name for entry in entries]
    assert not any(name.endswith(" guaranteed") for name in names)
    assert not any(re.search(r"\(arity \d\)", name) for name in names)
    assert "@dumbo/exact copy (arity N)" in names
    assert "@dumbo/collect argument I of N" in names
    covered = set(name for entry in entries for name in entry.templates) | \
        set(entry.guaranteed for entry in entries if entry.guaranteed)
    assert covered == set(Template.core_template_names())
    assert [entry.guaranteed for entry in entries if entry.name == "@dumbo/transitive closure"] == \
           ["@dumbo/transitive closure guaranteed"]
    # the arity families fold 90 generated templates into 6 entries
    assert len(entries) + 80 < len(Template.core_template_names())


def test_catalogue_is_grouped_by_topic():
    topics = [entry.topic for entry in Template.catalogue_entries() if entry.name.startswith("@dumbo/")]
    assert set(topics) == set(Template.TOPICS)
    assert topics == sorted(topics, key=Template.TOPICS.index)
    text = Template.catalogue()
    for topic in Template.TOPICS:
        assert f"# {topic}" in text
    assert "@dumbo/Sudoku" in Template.catalogue(topic="Latin squares")
    assert "@dumbo/Sudoku" not in Template.catalogue(topic="graphs")


def test_search_grid_connected():
    entries = Template.search_entries("grid connected")
    assert entries[0].name == "@dumbo/connected grid cells"
    text = Template.search("grid connected")
    assert len(text) <= 2000
    assert "@dumbo/connected undirected graph" in text
    assert '__apply_template__("@dumbo/connected grid cells", (cell, sea)).' in text
    assert "in cell(Row,Col); out -" in text


@pytest.mark.parametrize("query,expected", [
    ("connected undirected", "@dumbo/connected undirected graph"),
    ("nonogram", "@dumbo/runs in line"),
    ("exactly one", "@dumbo/exactly one per group"),
    ("transpose", "@dumbo/transpose grid"),
    ("latin square", "@dumbo/Latin Square"),
    ("between cells", "@dumbo/cells between in line"),
    ("scc", "@dumbo/strongly connected components"),
])
def test_search_finds(query, expected):
    assert Template.search_entries(query)[0].name == expected


def test_search_by_topic():
    entries = Template.search_entries("", topic="grids")
    assert entries
    assert all(entry.topic == "grids" for entry in entries)


@pytest.mark.parametrize("query", ["graph", "set", "closure", "grid", "copy"])
def test_search_fits_in_a_prompt(query):
    assert len(Template.search(query)) <= 2000


def test_search_shows_family_arity():
    text = Template.search("exact copy")
    assert "@dumbo/exact copy (arity N)" in text
    assert "in input/N; out output/N" in text


def test_describe():
    text = Template.describe("@dumbo/runs in line")
    assert "Interface:" in text
    assert "output   run/4:" in text
    assert "Example:\n  filled(1,1).\n  filled(1,2).\n  filled(1,4).\n" in text
    assert "Test 'gaps and order':" in text
    assert "Variants: @dumbo/exact copy (arity 0)" in Template.describe("@dumbo/exact copy (arity N)")
    assert "guaranteed" in Template.describe("@dumbo/transitive closure")
    with pytest.raises(ValueError):
        Template.describe("@dumbo/no such template")


def test_pool_in_fact_head_is_expanded():
    program = Template.expand_program(SymbolicProgram.parse("""
set(s1;s2). in_set(1,s1). in_set(1,s2).
__apply_template__("@dumbo/equal sets").
    """))
    assert Model.of_program(program).filter(when=lambda atom: atom.predicate_name == "equals") == \
           Model.of_atoms("equals(s1,s2)")


def test_readme_tuple_packing_example():
    readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()
    match = re.search(r"<!-- tuple-packing-example:begin -->\n```\n(.*?)```\n<!-- tuple-packing-example:end -->",
                      readme, re.DOTALL)
    assert match
    example = match.group(1)
    program = Template.expand_program(SymbolicProgram.parse(example))
    assert Model.of_program(program)

    disconnected = example.replace("cable(1,3,3,3).", "")
    program = Template.expand_program(SymbolicProgram.parse(disconnected))
    with pytest.raises(Model.NoModelError):
        Model.of_program(program)


def test_readme_quick_start():
    readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()
    match = re.search(r"<!-- quick-start:begin -->\n```python\n(.*?)```\n<!-- quick-start:end -->", readme, re.DOTALL)
    assert match
    exec(match.group(1), {})


def test_readme_program_tests_example():
    readme = (Path(__file__).resolve().parents[2] / "README.md").read_text()
    match = re.search(r"of it \(its rules and templates\); they are dropped when the program is expanded\. For "
                      r"example:\n\n```\n(.*?)```", readme, re.DOTALL)
    assert match
    templates = (Path(__file__).parent / "user_templates.asp").read_text().split("% the program")[0]
    outcomes = Template.test_program(SymbolicProgram.parse(templates + match.group(1)), lint=False)
    program_outcomes = [outcome for outcome in outcomes if not outcome.template]
    assert [(outcome.test, outcome.passed) for outcome in program_outcomes] == [
        ("sizes are quadrupled", True), ("with more items", True)]


@pytest.mark.parametrize("name", ["()", '"p q"', '""', "1", "f(x)", "P"])
def test_invalid_metadata_names(name):
    with pytest.raises(ValueError, match="Expected a name"):
        Template.expand_program(SymbolicProgram.parse(f'__template__("t"). __input__({name}, 1). p(1). __end__.'))


def test_names_with_primes():
    _, templates = Template.expand_program(SymbolicProgram.parse('''__template__("t"). __input__(clue', 1). q :- clue'(1). __end__.'''), return_templates=True)
    assert templates["t"].metadata.interface[0].name == "clue'"
