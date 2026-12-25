"""An application that maps a predicate the template does not have."""
import pytest

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template


def expand(program: str) -> SymbolicProgram:
    return Template.expand_program(SymbolicProgram.parse(program))


def test_misspelt_name():
    with pytest.raises(ValueError, match=r"^@dumbo/connected graph: the mapping renames nodes, which the template does "
                                         r"not have\. Did you mean node\? It has: node/1, link/2\.$"):
        expand('__apply_template__("@dumbo/connected graph", (nodes, town), (link, road)).')


def test_misspelt_name_with_arity():
    with pytest.raises(ValueError, match=r"renames nodes/1, .* Did you mean node\?"):
        expand('__apply_template__("@dumbo/connected graph", (nodes(1), town)).')


def test_nothing_similar():
    with pytest.raises(ValueError, match=r"renames town, which the template does not have\. It has: node/1, link/2"):
        expand('__apply_template__("@dumbo/connected graph", (town, city)).')


def test_swapped_pair():
    with pytest.raises(ValueError, match=r"the predicate of the template goes first: \(node, town\)"):
        expand('__apply_template__("@dumbo/connected graph", (town, node)).')


def test_template_without_interface():
    template = '__template__("t"). q(X) :- p(X). __end__.'
    expand(f'{template} __apply_template__("t", (p, a), (q, b)).')
    with pytest.raises(ValueError, match=r"^t: the mapping renames r, .* It has: p, q\.$"):
        expand(f'{template} __apply_template__("t", (r, a)).')


def test_inside_a_template():
    with pytest.raises(ValueError, match=r"renames nodes, which the template does not have \(in template t\)"):
        expand('__template__("t"). __apply_template__("@dumbo/connected graph", (nodes, town)). __end__.')


@pytest.mark.parametrize("program", [
    # optional inputs, a theory variable, and a predicate that the interface forgets (lint reports it)
    '__apply_template__("@dumbo/minimize selected", (selected, p), (weight, w), (level, l)).',
    '__apply_template__("@dumbo/dl task times", (task, job), (start, begins)).',
    '__template__("t"). __output__(q, 1, ""). q(X) :- p(X). __end__. __apply_template__("t", (p, a)).',
    # a declared input that no rule reads
    '__template__("t"). __input__(p, 1, ""). q(1). __end__. __apply_template__("t", (p, a)).',
])
def test_names_that_are_fine(program):
    expand(program)
