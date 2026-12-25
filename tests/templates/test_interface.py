"""The names of the arguments and the optional inputs, in the interface of a template."""
import pytest

from dumbo_asp.primitives import template_cache
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template


def interface(declaration: str) -> Template.PredicateInfo:
    _, templates = Template.expand_program(SymbolicProgram.parse(f'__template__("t"). {declaration}. __end__.'),
                                           return_templates=True)
    return templates["t"].metadata.interface[0]


@pytest.mark.parametrize("declaration, arity, arguments, optional, description, signature", [
    ('__input__(link(From,To,Weight), "directed edges")', 3, ("From", "To", "Weight"), False,
     "(From,To,Weight): directed edges", "link(From,To,Weight)"),
    ('__output__(link((Row,Col),Value))', 2, ("(Row,Col)", "Value"), False, "((Row,Col),Value)",
     "link((Row,Col),Value)"),
    ("__input__(link(S,S'))", 2, ("S", "S'"), False, "(S,S')", "link(S,S')"),
    ('__input__(link(L), "the level", optional)', 1, ("L",), True, "optional (L): the level", "link(L)"),
    ('__input__(link, 0, "a flag", optional)', 0, (), True, "optional a flag", "link/0"),
    ('__input__(link, 2, optional)', 2, (), True, "optional", "link/2"),
    ('__input__(link, 2, "optional edges")', 2, (), True, "optional edges", "link/2"),
    ('__input__(link, 2, "optionally directed")', 2, (), False, "optionally directed", "link/2"),
    ('__input__(link, 2, "edges")', 2, (), False, "edges", "link/2"),
])
def test_declaration(declaration, arity, arguments, optional, description, signature):
    info = interface(declaration)
    assert (info.name, info.arity, info.arguments, info.optional) == ("link", arity, arguments, optional)
    assert (info.description, info.signature) == (description, signature)


@pytest.mark.parametrize("declaration", [
    '__input__(link(a,b), "constants")', '__input__(link(1), "a number")', '__input__(link(f(X)), "a function")',
    '__input__(link(X,Y), 2, "both")', '__input__(link)', '__input__(link(X), "text", other)',
    '__output__(link(X), "an output", optional)', '__input__(Link, 2)', '__input__(link, 2, "text", optional, 1)',
])
def test_wrong_declaration(declaration):
    with pytest.raises(ValueError):
        interface(declaration)


def test_core_templates_name_their_arguments():
    generic = r"(arity \d+\)|argument \d+ of \d+)$"
    import re
    missing = [f"{name}: {predicate}" for name in Template.core_template_names() if not re.search(generic, name)
               for predicate in Template.core_template(name).metadata.interface
               if predicate.arity >= 2 and not predicate.arguments]
    assert missing == []


def test_the_cache_keeps_them(tmp_path):
    path = tmp_path / "core-templates-x.json"
    name = "@dumbo/minimum spanning tree"
    template = Template.core_template(name)
    template_cache.save(path, {name: template})
    loaded = template_cache.load(path)
    assert loaded is not None and loaded[name].metadata == template.metadata
    assert [(p.signature, p.optional) for p in template.metadata.inputs] == \
        [("node/1", False), ("link(X,Y,Weight)", False), ("level/1", True)]


def test_search_shows_them():
    text = Template.search("minimum spanning tree", limit=2)
    assert "in node/1, link(X,Y,Weight), level/1 (optional); out tree(X,Y)" in text


def test_optional_input_not_mapped_is_no_error():
    program = '''
        __template__("t"). __input__(p, 1). __input__(size(N), "a bound", {}). q(X) :- p(X), not size(X). __end__.
        size(a,b). p(1). __apply_template__("t").
    '''
    Template.expand_program(SymbolicProgram.parse(program.format("optional")))
    with pytest.raises(ValueError, match=r"the input size\(N\) is read from size/1, but the program has size/2"):
        Template.expand_program(SymbolicProgram.parse(program.replace(", {}", "")))
