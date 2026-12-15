import pytest

from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template


def test_spanning_tree():
    program = SymbolicProgram.parse("""
link(2,1).  
link(2,3).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/symmetric closure", (relation, link), (closure, link)).
__apply_template__("@dumbo/spanning tree of undirected graph").
    """)
    program = Template.expand_program(program)
    assert Model.of_program(program).filter(when=lambda atom: atom.predicate_name == "tree") == \
           Model.of_atoms("tree(1,2) tree(2,3)".split())


def test_all_simple_directed_paths():
    program = SymbolicProgram.parse("""
link(1,2).
link(2,3).
link(2,4).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/all simple directed paths").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "path")) == 9


def test_all_simple_directed_paths_of_given_max_length():
    program = SymbolicProgram.parse("""
link(1,2).
link(2,3).
link(2,4).
max_length(2).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/all simple directed paths").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "path")) == 9


def test_all_simple_directed_paths_of_given_length():
    program = SymbolicProgram.parse("""
link(1,2).
link(2,3).
link(2,4).
length(2).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/all simple directed paths of given length").
    """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "path")) == 2


def test_cycle_detection():
    program = SymbolicProgram.parse("""
link(1,2).
link(2,3).
link(2,4).
link(3,1).
__apply_template__("@dumbo/cycle detection").
        """)
    program = Template.expand_program(program)
    model = Model.of_program(program)
    assert len(model.filter(when=lambda atom: atom.predicate_name == "cycle")) == 3


def test_scc():
    program = SymbolicProgram.parse("""
link(1,2).
link(2,3).
link(2,4).
link(3,1).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/strongly connected components").
        """)
    program = Template.expand_program(program)
    model = [str(atom) for atom in Model.of_program(program) if not str(atom).startswith('__')]
    assert "in_scc(1,1)" in model
    assert "in_scc(2,1)" in model
    assert "in_scc(3,1)" in model
    assert "in_scc(4,4)" in model


def test_condensation_graph():
    program = SymbolicProgram.parse("""
link(1,2).
link(2,3).
link(2,4).
link(3,1).
__apply_template__("@dumbo/collect arguments (arity 2)", (input, link), (output, node)).
__apply_template__("@dumbo/condensation graph").
        """)
    program = Template.expand_program(program)
    model = [str(atom) for atom in Model.of_program(program) if not str(atom).startswith('__')]
    assert "scc_link(1,4)" in model


def test_connected_graph_on_grid_coordinates():
    program = SymbolicProgram.parse("""
cell(1,1). cell(1,2). cell(2,2).
node((R,C)) :- cell(R,C).
link((R1,C1),(R2,C2)) :- cell(R1,C1), cell(R2,C2), |R1-R2| + |C1-C2| = 1.
__apply_template__("@dumbo/connected graph").
    """)
    program = Template.expand_program(program)
    assert Model.of_program(program)


def test_connected_graph_checks_reachability_from_the_smallest_node_only():
    # documented behavior: 1 reaches 2 and 3, although the directed graph is not strongly connected
    program = Template.expand_program(SymbolicProgram.parse("""
node(1). node(2). node(3). link(1,2). link(1,3). link(3,2).
__apply_template__("@dumbo/connected graph").
    """))
    assert Model.of_program(program)


def test_connected_undirected_graph_with_links_in_one_direction():
    program = Template.expand_program(SymbolicProgram.parse("""
node(1). node(2). node(3). link(2,1). link(3,2).
__apply_template__("@dumbo/connected undirected graph").
    """))
    assert Model.of_program(program)
    program = Template.expand_program(SymbolicProgram.parse("""
node(1). node(2). node(3). link(2,1). link(3,2).
__apply_template__("@dumbo/connected graph").
    """))
    with pytest.raises(Model.NoModelError):
        Model.of_program(program)
