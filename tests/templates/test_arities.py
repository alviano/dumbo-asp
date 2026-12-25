"""An application whose input is read from a predicate that the program has only with another arity."""
import pytest

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

REACH = '__apply_template__("@dumbo/reachable nodes", (start, hub), (link, road), (reach, ok)).'


def expand(program: str) -> SymbolicProgram:
    return Template.expand_program(SymbolicProgram.parse(program))


@pytest.mark.parametrize("program", [
    f"hub(a). road(a,b,3). {REACH}",
    f"hub(a). {REACH} road(a,b,3).",  # rules can follow the application
    f"hub(a). road((a,b)). {REACH}",
    f"hub(a). {{ road(X,Y,W) : way(X,Y,W) }}. {REACH}",
])
def test_input_with_another_arity(program):
    with pytest.raises(ValueError, match=r"reachable nodes: the input link\(From,To\) is read from road/2, but the program has"):
        expand(program)


def test_input_not_mapped():
    with pytest.raises(ValueError, match=r"the input link\(From,To\) is read from link/2, but the program has link/3"):
        expand('start(a). link(a,b,3). __apply_template__("@dumbo/reachable nodes").')


def test_mapping_with_another_arity():
    with pytest.raises(ValueError, match="renames link/3, but the template has link/2"):
        expand('__apply_template__("@dumbo/reachable nodes", (link(3), road)).')


@pytest.mark.parametrize("program", [
    f"hub(a). road(a,b). {REACH}",
    f"hub(a). road(a,b,3). road(X,Y) :- road(X,Y,_). {REACH}",
    f"hub(a). {REACH}",  # road/2 may come from another file
    f"hub(a). road(a,b,3). #defined road/2. {REACH}",
    # road/2 is the output of another application
    f'hub(a). road(a,b,3). way(a,b). __apply_template__("@dumbo/symmetric closure", (relation, way), (closure, road)). '
    f'{REACH}',
    # an optional input that is not mapped: level/2 is something else
    'level(a,1). p(a). __apply_template__("@dumbo/minimize selected", (selected, p)).',
    # a template without interface says nothing on its predicates
    '__template__("t"). q(X) :- p(X). __end__. p(1,2). __apply_template__("t").',
])
def test_inputs_that_are_fine(program):
    expand(program)


def test_two_applications_do_not_excuse_each_other():
    with pytest.raises(ValueError, match="road/2"):
        expand(f"hub(a). road(a,b,3). {REACH} {REACH}")


def test_inside_a_template():
    with pytest.raises(ValueError, match=r"has __l/3 \(in template t\)"):
        expand('__template__("t"). __l(X,Y,1) :- e(X,Y). '
               '__apply_template__("@dumbo/reachable nodes", (link, __l)). __end__.')
