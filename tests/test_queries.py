import shutil

import pytest
from dumbo_utils.primitives import PositiveIntegerOrUnbounded

from dumbo_asp.primitives.atoms import GroundAtom
from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template
from dumbo_asp.queries import (
    compute_minimal_unsatisfiable_subsets,
    enumerate_counter_models,
    enumerate_models,
    explanation_graph,
    validate_cannot_be_extended_to_stable_model,
    validate_cannot_be_true_in_any_stable_model,
    validate_in_all_models,
    validate_in_all_models_of_the_reduct,
)

requires_clingo_and_wasp = pytest.mark.skipif(
    shutil.which("clingo") is None or shutil.which("wasp") is None,
    reason="the clingo and wasp executables are required to compute minimal unsatisfiable subsets",
)


@requires_clingo_and_wasp
def test_compute_minimal_unsatisfiable_subsets():
    program = SymbolicProgram.parse("""
a.
b.
c.
:- a, b.
:- a, c.
:- b, c.
    """)
    res = compute_minimal_unsatisfiable_subsets(program, PositiveIntegerOrUnbounded.of_unbounded())
    assert len(res) == 3


@requires_clingo_and_wasp
def test_compute_minimal_unsatisfiable_subsets_over_ground_program():
    program = SymbolicProgram.parse("""
a(1..3).
:- a(X), a(Y), X < Y.
    """)
    res = compute_minimal_unsatisfiable_subsets(program, PositiveIntegerOrUnbounded.of_unbounded())
    assert len(res) == 1
    res = compute_minimal_unsatisfiable_subsets(program, PositiveIntegerOrUnbounded.of_unbounded(),
                                                over_the_ground_program=True)
    assert len(res) == 3


def test_enumerate_models():
    program = SymbolicProgram.parse("""
{a; b; c; d}.
:- c, d.
:- not c, not d.
    """)
    models = enumerate_models(program, true_atoms=Model.of_atoms("a"), false_atoms=Model.of_atoms("b"))
    assert len(models) == 2


def test_enumerate_models_2():
    program = SymbolicProgram.parse("""
a :- b.
    """)
    models = enumerate_models(program, unknown_atoms=Model.of_atoms("a b".split()))
    assert len(models) == 3


def test_enumerate_counter_models():
    program = SymbolicProgram.parse("""
a :- b.
    """)
    models = enumerate_counter_models(program, Model.of_atoms("a b".split()))
    assert len(models) == 2


def test_validate_in_all_models_transitive_closure():
    program = Template.expand_program(SymbolicProgram.parse("""
__apply_template__("@dumbo/transitive closure", (relation, link), (closure, link)).

link(a,b).
link(b,c).
    """))

    validate_in_all_models(
        program=program,
        true_atoms=Model.of_atoms("link(a,b) link(b,c) link(a,c)".split()),
    )

    with pytest.raises(ValueError):
        validate_in_all_models(program=program, true_atoms=Model.of_atoms("link(a,a)".split()))

    with pytest.raises(ValueError):
        validate_in_all_models(
            program=program,
            false_atoms=Model.of_atoms("link(a,a)".split()),
        )


def test_validate_in_all_models_of_the_reduct_transitive_closure():
    program = Template.expand_program(SymbolicProgram.parse("""
__apply_template__("@dumbo/transitive closure", (relation, link), (closure, link)).
    """))

    validate_in_all_models_of_the_reduct(
        program=program,
        model=Model.of_atoms("link(a,b) link(b,c)".split()),
        true_atoms=Model.of_atoms("link(a,c)".split()),
    )

    validate_in_all_models_of_the_reduct(
        program=program,
        model=Model.of_atoms("link(a,b) link(b,c)".split()),
        true_atoms=Model.of_atoms("link(a,b) link(b,c) link(a,c)".split()),
    )

    validate_in_all_models_of_the_reduct(
        program=program,
        model=Model.of_atoms("link(a,b) link(b,c) link(c,d)".split()),
        true_atoms=Model.of_atoms("link(a,b) link(b,c) link(a,c) link(a,d)".split()),
    )

    validate_in_all_models_of_the_reduct(
        program=program,
        model=Model.of_atoms("link(a,b) link(b,c) link(c,d) link(d,a)".split()),
        true_atoms=Model.of_atoms("link(b,a) link(c,a) link(a,a)".split()),
    )

    with pytest.raises(ValueError):
        validate_in_all_models_of_the_reduct(
            program=program,
            model=Model.of_atoms("link(a,b) link(b,c)".split()),
            true_atoms=Model.of_atoms("link(a,a)".split()),
        )

    with pytest.raises(ValueError):
        validate_in_all_models_of_the_reduct(
            program=program,
            model=Model.of_atoms("link(a,b) link(b,c) link(c,d)".split()),
            true_atoms=Model.of_atoms("link(b,b)".split()),
        )


def test_validate_in_all_models_for_unseen_atoms():
    program = Template.expand_program(SymbolicProgram.parse("""
__apply_template__("@dumbo/transitive closure", (relation, link), (closure, link)).
link(a,b).
    """))

    with pytest.raises(ValueError):
        validate_in_all_models(program=program, false_atoms=Model.of_atoms("link(c,d)".split()))


def test_validate_cannot_be_true_in_any_stable_model():
    program = Template.expand_program(SymbolicProgram.parse("""
__fail :- a, not __fail.
    """))

    with pytest.raises(ValueError):
        validate_in_all_models(program=program, false_atoms=Model.of_atoms("a".split()))

    validate_cannot_be_true_in_any_stable_model(program, GroundAtom.parse("a"))


def test_validate_cannot_be_true_in_any_stable_model_2():
    program = Template.expand_program(SymbolicProgram.parse("""
__fail :- a, not __fail.
:- not a, b.

{a}.
    """))

    validate_cannot_be_true_in_any_stable_model(program, GroundAtom.parse("b"))


def test_validate_cannot_be_extended_to_stable_model():
    program = Template.expand_program(SymbolicProgram.parse("""
{a; b}.
__fail :- a, b, not __fail.
__fail :- not a, not b, not __fail.
    """))

    with pytest.raises(ValueError):
        validate_in_all_models(program=program, true_atoms=Model.of_atoms("a".split()))
        validate_in_all_models(program=program, true_atoms=Model.of_atoms("b".split()))
        validate_in_all_models(program=program, false_atoms=Model.of_atoms("a".split()))
        validate_in_all_models(program=program, false_atoms=Model.of_atoms("b".split()))

    validate_cannot_be_extended_to_stable_model(program=program, true_atoms=Model.of_atoms("a b".split()))
    validate_cannot_be_extended_to_stable_model(program=program, false_atoms=Model.of_atoms("a b".split()))


def test_explanation_graph_support():
    program = SymbolicProgram.parse("noo :- a. a :- b. b.")
    answer_set = Model.of_program("b. a.")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b", "noo"]]
    query = Model.of_program("a.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    assert len(graph) == 4
    assert '"a",true,(support,"a :- b' in graph.as_facts
    assert '"b",true,(support,"b :- ' in graph.as_facts
    assert 'link("a","b","a :- b' in graph.as_facts


def test_explanation_graph_head_upper_bound():
    program = SymbolicProgram.parse("{a; b} <= 1.")
    answer_set = Model.of_atoms("b")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b"]]
    query = Model.of_program("a.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    assert len(graph) == 5
    assert '"a",false,(head_upper_bound' in graph.as_facts
    assert '"b",true,(assumption' in graph.as_facts
    assert 'link("a","b"' in graph.as_facts


def test_explanation_graph_lack_of_support():
    program = SymbolicProgram.parse("a :- b.")
    answer_set = Model.empty()
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b"]]
    query = Model.of_program("a.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    assert len(graph) == 5
    assert '"a",false,(lack_of_support,' in graph.as_facts
    assert '"b",false,(lack_of_support,' in graph.as_facts
    assert 'link("a","b","a :- b' in graph.as_facts


def test_explanation_graph_lack_of_support_multiple_rules():
    program = SymbolicProgram.parse("a :- b.  a :- c.")
    answer_set = Model.empty()
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b", "c"]]
    query = Model.of_program("a.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    assert '"a",false,(lack_of_support,' in graph.as_facts
    assert '"b",false,(lack_of_support,' in graph.as_facts
    assert 'link("a","b","a :- b' in graph.as_facts
    assert 'link("a","c","a :- c' in graph.as_facts


def test_explanation_graph_last_support():
    program = SymbolicProgram.parse("a :- b. :- not a. {b}.")
    answer_set = Model.of_program("b.")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b"]]
    query = Model.of_program("b.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    assert len(graph) == 5
    assert '"a",true,(constraint,' in graph.as_facts
    assert '"b",true,(last_support,' in graph.as_facts
    assert 'link("b","a"' in graph.as_facts


def test_explanation_graph_constraint():
    program = SymbolicProgram.parse("a :- not b. :- a. {a; b}.")
    answer_set = Model.of_program("b.")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b"]]
    query = Model.of_program("b.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    # print(graph.as_facts)
    # open_graph_in_xasp_navigator(graph, with_chopped_body=True, with_backward_search=True,
    #                              backward_search_symbols=(';', ' :-'))
    assert len(graph) == 5
    assert '"a",false,(constraint,' in graph.as_facts
    assert '"b",true,(constraint,' in graph.as_facts
    assert 'link("b","a"' in graph.as_facts


def test_explanation_graph_last_support_multiple_rules():
    program = SymbolicProgram.parse("a :- b.  a :- c.  :- not a.  :- c.  {b}.")
    answer_set = Model.of_program("a. b.")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b", "c"]]
    query = Model.of_program("b.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    assert '"b",true,(last_support,' in graph.as_facts
    assert 'link("b","a"' in graph.as_facts
    assert 'link("b","c"' in graph.as_facts


def test_with_named_anonymous_variables():
    program = SymbolicProgram.parse("a :- b(_). {b(0)}.")
    answer_set = Model.of_program("a. b(0).")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b(0)"]]
    query = Model.of_program("a.")
    graph = explanation_graph(program, answer_set, herbrand_base, query)
    assert '"a",true,(support,' in graph.as_facts
    assert 'link("a","b(0)"' in graph.as_facts


@requires_clingo_and_wasp
def test_compute_minimal_unsatisfiable_subsets_ignores_directives():
    program = SymbolicProgram.parse("""
#const n = 2.
a(1..n).
b.
:- a(n).
#show a/1.
:~ b. [1@1]
    """)
    res = compute_minimal_unsatisfiable_subsets(program, PositiveIntegerOrUnbounded.of_unbounded())
    assert [[str(rule) for rule in mus] for mus in res] == [["#const n = 2.", "a(1..n).", ":- a(n)."]]


def test_validate_in_all_models_of_program_without_models():
    program = SymbolicProgram.parse("a. :- a.")
    validate_in_all_models(program, true_atoms=(GroundAtom.parse("a"),), false_atoms=(GroundAtom.parse("a"),))
    validate_cannot_be_true_in_any_stable_model(program, GroundAtom.parse("a"))


def test_validate_in_all_models_of_the_reduct_without_models():
    validate_in_all_models_of_the_reduct(SymbolicProgram.parse(":- a."), model=Model.of_atoms("a"),
                                         true_atoms=(GroundAtom.parse("a"),))


def test_explanation_graph_ignores_show_and_weak_constraints():
    program = SymbolicProgram.parse("noo :- a. a :- b. b.\n#show a/0.\n:~ a. [1@1]")
    answer_set = Model.of_program("b. a.")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b", "noo"]]
    graph = explanation_graph(program, answer_set, herbrand_base, Model.of_program("a."))
    assert 'link("a","b","a :- b' in graph.as_facts


def test_explanation_graph_rejects_unsupported_directives():
    program = SymbolicProgram.parse("a :- b. b.\n#external c.")
    with pytest.raises(ValueError):
        explanation_graph(program, Model.of_program("b. a."), [GroundAtom.parse("a")], Model.of_program("a."))


@pytest.mark.parametrize("recipe", [
    "https://asp-chef.alviano.net/#RECIPE",
    "https://asp-chef.alviano.net/#OLD_INPUT;RECIPE",
    "https://asp-chef.alviano.net/open#OLD_INPUT;RECIPE",
])
def test_pack_asp_chef_url_replaces_the_input(recipe):
    from dumbo_asp.queries import pack_asp_chef_url
    url = pack_asp_chef_url(recipe, "a.")
    assert url.startswith("https://asp-chef.alviano.net/open#")
    assert url.endswith(";RECIPE")
    assert "OLD_INPUT" not in url
    assert url.count(";") == 1


@requires_clingo_and_wasp
def test_compute_minimal_unsatisfiable_subsets_with_paths_containing_spaces(tmp_path):
    directory = tmp_path / "dir with spaces"
    directory.mkdir()
    for name in ["clingo", "wasp"]:
        (directory / name).symlink_to(shutil.which(name))
    program = SymbolicProgram.parse("a. :- a.")
    res = compute_minimal_unsatisfiable_subsets(program, clingo_path=directory / "clingo", wasp=directory / "wasp")
    assert len(res) == 1


def test_compute_minimal_unsatisfiable_subsets_reports_missing_executables(tmp_path):
    with pytest.raises(FileNotFoundError):
        compute_minimal_unsatisfiable_subsets(SymbolicProgram.parse("a. :- a."), clingo_path=tmp_path / "no-clingo")


def _decode_url_payload(payload: str):
    import base64
    import json
    import zlib
    return json.loads(base64.b64decode(zlib.decompress(base64.b64decode(payload))))


@pytest.mark.parametrize("the_input, expected", [
    (Model.of_atoms("a", "b(1)"), "a.\nb(1)."),
    ([Model.of_atoms("a"), Model.of_atoms("b")], "a.§b."),
    ((model for model in [Model.of_atoms("c")]), "c."),
])
def test_pack_asp_chef_url_packs_models(the_input, expected):
    from dumbo_asp.queries import pack_asp_chef_url
    url = pack_asp_chef_url("https://asp-chef.alviano.net/#RECIPE", the_input)
    payload = url.split("#", 1)[1].split(";")[0]
    assert _decode_url_payload(payload) == {"input": expected}


def _support_graph():
    program = SymbolicProgram.parse("noo :- a. a :- b. b.")
    herbrand_base = [GroundAtom.parse(atom) for atom in ["a", "b", "noo"]]
    return explanation_graph(program, Model.of_program("b. a."), herbrand_base, Model.of_program("a."))


def test_pack_xasp_navigator_url():
    from dumbo_asp.queries import pack_xasp_navigator_url
    url = pack_xasp_navigator_url(_support_graph())
    prefix = "https://xasp-navigator.alviano.net/#"
    assert url.startswith(prefix) and url.endswith("%21")
    graph = _decode_url_payload(url[len(prefix):-len("%21")])
    labels = {node["id"]: node["label"] for node in graph["nodes"]}
    # "None" is the sink of the leaves of the graph, as built by explanation_graph
    assert sorted(labels.values()) == ["None\ntrue assumption", "a\nsupport", "b\nsupport"]
    assert all(set(node) == {"id", "label", "x", "y"} for node in graph["nodes"])
    assert [(labels[link["source"]], labels[link["target"]]) for link in graph["links"]] == [
        ("a\nsupport", "b\nsupport")]
    assert graph["links"][0]["label"].startswith("a :- b")


def test_pack_xasp_navigator_url_as_forest_with_chopped_body():
    from dumbo_asp.queries import pack_xasp_navigator_url
    prefix = "https://xasp-navigator.alviano.net/#"
    url = pack_xasp_navigator_url(_support_graph(), as_forest_with_roots=Model.of_atoms("a"),
                                  with_chopped_body=True)
    graph = _decode_url_payload(url[len(prefix):-len("%21")])
    labels = {node["id"]: node["label"] for node in graph["nodes"]}
    assert sorted(labels.values()) == ["None\ntrue assumption", "a\nsupport", "b\nsupport"]
    assert [(labels[link["source"]], labels[link["target"]]) for link in graph["links"]] == [
        ("a\nsupport", "b\nsupport")]  # unfolded from the root a
    assert graph["links"][0]["label"] == "a :- b."  # chopped body
    with pytest.raises(ValueError):
        pack_xasp_navigator_url(_support_graph(), as_forest_with_roots=Model.empty())


def test_pack_xasp_navigator_url_opens_the_browser(monkeypatch):
    from dumbo_asp import queries
    opened = []
    monkeypatch.setattr(queries.webbrowser, "open", lambda url, **kwargs: opened.append(url))
    url = queries.pack_xasp_navigator_url(_support_graph(), open_in_browser=True)
    assert opened == [url]


@pytest.mark.parametrize("program,model", [
    ("{q}.", "q"),
    ("{q} :- p. p.", "p q"),
    ("a | b.", "a"),
    ("a | b. a :- b. b :- a.", "a b"),
    ("{a;b} = 1.", "a"),
    ("c :- #count{1:a; 2:b} >= 1. {a;b}.", "a c"),
])
def test_enumerate_counter_models_of_stable_models(program, model):
    assert enumerate_counter_models(SymbolicProgram.parse(program), Model.of_atoms(model.split())) == ()


@pytest.mark.parametrize("program,model,expected", [
    ("{q}. p :- q.", "p", [""]),
    ("a | b. c.", "a b c", ["a c", "b c"]),
    ("a :- b.", "a b", ["", "a"]),
    ("{a;b} >= 1. c :- a.", "a b c", []),
    ("{a;b} >= 1. c :- a.", "a c d", ["a c"]),
])
def test_enumerate_counter_models_are_proper_subsets_of_the_model(program, model, expected):
    models = enumerate_counter_models(SymbolicProgram.parse(program), Model.of_atoms(model.split()))
    assert sorted(str(model) for model in models) == expected


def test_enumerate_counter_models_ignores_show():
    models = enumerate_counter_models(SymbolicProgram.parse("a :- b. #show a/0."), Model.of_atoms("a", "b"))
    assert sorted(str(model) for model in models) == ["", "a"]


def test_validate_cannot_be_true_in_any_stable_model_with_choice_rules():
    with pytest.raises(ValueError):
        validate_cannot_be_true_in_any_stable_model(SymbolicProgram.parse("{__a}."), GroundAtom.parse("__a"))


def test_validate_cannot_be_extended_to_stable_model_with_disjunction():
    with pytest.raises(ValueError):
        validate_cannot_be_extended_to_stable_model(SymbolicProgram.parse("__a | __b."),
                                                    true_atoms=[GroundAtom.parse("__a")])


def test_validate_functions_accept_iterators():
    with pytest.raises(ValueError):
        validate_in_all_models(SymbolicProgram.parse("{a}."), true_atoms=(atom for atom in [GroundAtom.parse("a")]))
    with pytest.raises(ValueError):
        validate_in_all_models(SymbolicProgram.parse("a."), false_atoms=iter([GroundAtom.parse("a")]))
    with pytest.raises(ValueError):
        validate_cannot_be_extended_to_stable_model(SymbolicProgram.parse("{__a}."),
                                                    true_atoms=iter([GroundAtom.parse("__a")]))


def test_validate_functions_ignore_show():
    with pytest.raises(ValueError):
        validate_in_all_models(SymbolicProgram.parse("a. #show b/0."), false_atoms=[GroundAtom.parse("a")])
    validate_in_all_models_of_the_reduct(SymbolicProgram.parse("q :- not r. p :- q. #show q/0."),
                                         model=Model.of_atoms("q"), true_atoms=[GroundAtom.parse("p")])


def test_validate_in_all_models_of_the_reduct_with_choice_rules():
    validate_in_all_models_of_the_reduct(SymbolicProgram.parse("{b} :- a. c :- b."), model=Model.of_atoms("a", "b"),
                                         true_atoms=[GroundAtom.parse("c")])


@pytest.mark.parametrize("program,expected", [
    ("{a;b}. #show a/0.", ["", "a"]),
    ("{a}. #show 1 : a.", ["", "1 a"]),
    ("{a}. #show. #show 1 : a. #show \"s\" : not a.", ["1", "s"]),
    ("{a;b}=1.", ["a", "b"]),
    ("{p(1..2)}. -q :- p(1). #show -q/0.", ["", "-q"]),
])
def test_enumerate_models_with_show(program, expected):
    assert sorted(str(model) for model in enumerate_models(SymbolicProgram.parse(program))) == expected


def test_enumerate_models_up_to_counts_distinct_shown_models():
    assert len(enumerate_models(SymbolicProgram.parse("{a;b;c}. #show a/0."), up_to=2)) == 2
    assert len(enumerate_models(SymbolicProgram.parse("{a;b;c}. #show a/0."), up_to=3)) == 2


@pytest.mark.parametrize("program,answer_set,query", [
    ("p(1+1).", "p(2).", "p(2)."),
    ("p(1..2). q(X) :- p(X).", "p(1..2). q(1..2).", "q(1)."),
    ("p(1;2). q(X) :- p(X).", "p(1..2). q(1..2).", "q(2)."),
    ("{p(1..2)} = 1. :- p(2).", "p(1).", "p(1)."),
    ("q(X+1) :- p(X). p(1).", "p(1). q(2).", "q(2)."),
])
def test_explanation_graph_evaluates_arithmetic_intervals_and_pools(program, answer_set, query):
    answer_set_model = Model.of_program(answer_set)
    graph = explanation_graph(SymbolicProgram.parse(program), answer_set_model, [], Model.of_program(query))
    nodes = [element for element in graph if element.predicate_name == "node"]
    assert nodes
    for node in nodes:
        name = node.arguments[0].string
        if name != "None":
            assert (node.arguments[1].name == "true") == (GroundAtom.parse(name) in answer_set_model)


def test_explanation_graph_rejects_unsupported_intervals_and_aggregates():
    with pytest.raises(ValueError):
        explanation_graph(SymbolicProgram.parse("p(1..2) | q."), Model.of_program("p(1). p(2)."), [],
                          Model.of_program("p(1)."))
    with pytest.raises(ValueError):
        explanation_graph(SymbolicProgram.parse("{a}. c :- #count{1:a} >= 1."), Model.of_program("a. c."), [],
                          Model.of_program("c."))


def test_explanation_graph_takes_query_atoms_not_in_herbrand_base_from_the_answer_set():
    graph = explanation_graph(SymbolicProgram.parse("a :- b. b."), Model.of_atoms("a", "b"), [GroundAtom.parse("b")],
                              Model.of_atoms("a"))
    assert '"a",true,(support,' in graph.as_facts


@requires_clingo_and_wasp
@pytest.mark.parametrize("program,expected", [
    ("c. :- not a. a :- not c.", [[":- not a."]]),
    ("{a}. :- not a. :- a.", [[":- not a."]]),
    (":- . a.", [[":- ."]]),
])
def test_compute_minimal_unsatisfiable_subsets_are_minimal(program, expected):
    res = compute_minimal_unsatisfiable_subsets(SymbolicProgram.parse(program), PositiveIntegerOrUnbounded.of_unbounded())
    assert [[str(rule) for rule in mus] for mus in res] == expected


@requires_clingo_and_wasp
def test_compute_minimal_unsatisfiable_subsets_with_external():
    res = compute_minimal_unsatisfiable_subsets(SymbolicProgram.parse("#external e. a :- e. e. :- a."))
    assert [[str(rule) for rule in mus] for mus in res] == [["#external e. [false]", "a :- e.", "e.", ":- a."]]
    with pytest.raises(ValueError):
        compute_minimal_unsatisfiable_subsets(SymbolicProgram.parse("#external e. [true] :- e."))
