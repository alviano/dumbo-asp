import copy
import itertools
import re
import subprocess
import webbrowser
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Final

import clingo
import clingo.ast
import igraph
from clingox.reify import reify_program
from dumbo_utils.primitives import PositiveIntegerOrUnbounded
from dumbo_utils.url import compress_object_for_url
from dumbo_utils.validation import validate

from dumbo_asp import utils
from dumbo_asp.primitives.atoms import GroundAtom, SymbolicAtom
from dumbo_asp.primitives.models import Model
from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.rules import SymbolicRule
from dumbo_asp.primitives.terms import SymbolicTerm
from dumbo_asp.utils import typechecked

SHOW_UUID: Final = "e3d1c0b4_5a7f_4c39_9f0e_2b8d6a1f7c53"


def __logged_control(arguments: Sequence[str] = ()) -> tuple[clingo.Control, list[str]]:
    messages: list[str] = []
    return clingo.Control(list(arguments), logger=lambda _code, message: messages.append(message)), messages


def __is_unsatisfiable(program: str) -> bool:
    control, messages = __logged_control()
    try:
        control.add(program)
        control.ground([("base", [])])
    except RuntimeError as error:
        raise ValueError(f"Invalid program: {' '.join(messages).strip() or error}") from error
    return bool(control.solve().unsatisfiable)


def __with_selector(rule: SymbolicRule, selector: str) -> SymbolicRule:
    if re.fullmatch(r":-\s*\.", str(rule).strip()):  # the empty constraint cannot be extended textually
        return SymbolicRule.parse(f":- {selector}.")
    return rule.with_extended_body(SymbolicAtom.parse(selector))


def __validate_externals(externals: list[SymbolicRule]) -> None:
    for statement in externals:
        statements: list[clingo.ast.AST] = []
        clingo.ast.parse_string(str(statement), statements.append)
        external = statements[-1]
        external_type = str(external.external_type).strip()
        if external_type not in ("false", "#false"):
            raise ValueError(f"Only #external directives with the default value (false) are supported: {statement}")


@typechecked
def compute_minimal_unsatisfiable_subsets(
        program: SymbolicProgram,
        up_to: PositiveIntegerOrUnbounded = PositiveIntegerOrUnbounded.of(1),  # noqa: B008 (immutable)
        *,
        over_the_ground_program: bool = False,
        clingo_path: Path = Path("clingo"),
        wasp: Path = Path("wasp"),
) -> list[SymbolicProgram]:
    """Compute minimal subsets of the rules of the program that are unsatisfiable.

    Only rules are selected: #show directives and weak constraints are ignored, and other directives (e.g. #const,
    #external) are kept in every subset (they come first in the returned programs). Atoms of #external directives
    are false (their default value); #external directives declaring a different value raise `ValueError`.
    Subsets are minimal: removing any rule gives a satisfiable program (candidates computed by wasp are minimized
    with clingo, as wasp may return non-minimal subsets of non-monotonic programs). With `over_the_ground_program`,
    rules are instantiated, and subsets are made of ground instances.
    """
    predicate: Final = "__mus__"
    kept_statements = [statement for statement in program if not statement.is_rule and
                       statement.ast_type.name not in ("ShowSignature", "ShowTerm", "Minimize")]
    externals = [statement for statement in kept_statements if statement.ast_type.name == "External"]
    __validate_externals(externals)
    wasp_statements = [statement for statement in kept_statements if statement.ast_type.name != "External"]
    program = SymbolicProgram.of(rule for rule in program if rule.is_rule)
    if over_the_ground_program:
        rules = [
            SymbolicRule.parse(f"__constant{predicate}({';'.join(str(term) for term in program.herbrand_universe)}).")
        ]
        for index, rule in enumerate(program, start=1):
            terms = ','.join([str(index), *rule.global_safe_variables])
            rules.append(__with_selector(rule, f"{predicate}({terms})"))
            variables = '; '.join(f"__constant{predicate}({variable})" for variable in rule.global_safe_variables)
            rules.append(SymbolicRule.parse(f"{{{predicate}({terms})}} :- {variables}."))
        mus_program = SymbolicProgram.of(rules, wasp_statements)
    else:
        mus_program = SymbolicProgram.of(
            *(__with_selector(rule, f"{predicate}({index})") for index, rule in enumerate(program, start=1)),
            SymbolicRule.parse(
                f"{{{predicate}(1..{len(program)})}}."
            ),
            wasp_statements,
        )
    # executables are run directly (no shell), so paths are never interpreted
    grounding = subprocess.run(
        [str(clingo_path), "--output=smodels"],
        input=str(mus_program).encode(),
        capture_output=True,
    )
    validate("exit code", grounding.returncode, equals=0,
             help_msg="{message}", message=f"Grounding failed: {grounding.stderr.decode().strip()}")
    res = subprocess.run(
        [str(wasp), "--silent", f"--mus={predicate}", "-n", str(up_to if up_to.is_int else 0)],
        input=grounding.stdout,
        capture_output=True,
    )
    validate("exit code", res.returncode, equals=0,
             help_msg="{message}", message=f"Computation failed: {res.stderr.decode().strip()}")
    lines = res.stdout.decode().split('\n')
    muses = [Model.of_atoms(line.split()[2:]) for line in lines if line]
    candidates: list[list[SymbolicRule]] = []
    for mus in muses:
        rules = []
        for atom in mus:
            rule = program[atom.arguments[0].number - 1]
            if over_the_ground_program:
                rule = rule.apply_variable_substitution(**{
                    variable: SymbolicTerm.parse(str(atom.arguments[index]))
                    for index, variable in enumerate(rule.global_safe_variables, start=1)
                })
            rules.append(rule)
        candidates.append(rules)

    directives = '\n'.join(str(statement) for statement in kept_statements)

    def unsatisfiable(rules: list[SymbolicRule]) -> bool:
        return __is_unsatisfiable(directives + '\n' + '\n'.join(str(rule) for rule in rules))

    subsets = []
    seen = set()
    for rules in candidates:
        if not unsatisfiable(rules):  # should not happen: wasp subsets are unsatisfiable
            continue
        removed = True
        while removed:  # removing a rule may allow removing a rule that was required before (non-monotonicity)
            removed = False
            index = 0
            while index < len(rules):
                if unsatisfiable(rules[:index] + rules[index + 1:]):
                    del rules[index]
                    removed = True
                else:
                    index += 1
        key = tuple(str(rule) for rule in rules)
        if key not in seen:
            seen.add(key)
            subsets.append(SymbolicProgram.of(kept_statements, rules))
    return subsets


@typechecked
def enumerate_models(
        program: SymbolicProgram, *,
        true_atoms: Iterable[GroundAtom] = (),
        false_atoms: Iterable[GroundAtom] = (),
        unknown_atoms: Iterable[GroundAtom] = (),
        up_to: int = 0,
) -> tuple[Model, ...]:
    """
    Enumerate models of the program that are compatible with the partial assignment (up to `up_to` of them, all if
    0). Models are made of the shown elements (atoms, or numbers and strings of #show directives), without
    duplicates: if the program has #show directives, two models with the same shown elements are reported once.
    Note that the program may be simplified by clingo, so you may want to specify some unknown atoms to prevent
    such simplifications.
    """
    validate("up_to", up_to, min_value=0)
    false_atoms = tuple(false_atoms)

    # #show directives are replaced by rules, so that all atoms are output (and guessed by META_MODELS)
    show_predicate: Final = f"__show_{SHOW_UUID}__"
    show_rules = []
    show_atoms = True
    for statement in program:
        if statement.ast_type.name not in ("ShowSignature", "ShowTerm"):
            continue
        statements: list[clingo.ast.AST] = []
        clingo.ast.parse_string(str(statement), statements.append)
        show = statements[-1]
        if show.ast_type == clingo.ast.ASTType.ShowTerm:
            body = ', '.join(str(literal) for literal in show.body)
            show_rules.append(f"{show_predicate}({show.term}) :- {body}." if body else f"{show_predicate}({show.term}).")
            continue
        show_atoms = False
        if show.name:
            atom = ('' if show.positive else '-') + show.name + (
                '(' + ','.join(f"X{index}" for index in range(show.arity)) + ')' if show.arity else ''
            )
            show_rules.append(f"{show_predicate}({atom}) :- {atom}.")

    the_program = Model.of_atoms(
        reify_program(
            Model.of_atoms(true_atoms).as_facts +
            '\n' + '\n'.join(f":- {atom}." for atom in false_atoms) + '\n' +
            Model.of_atoms(unknown_atoms).as_choice_rules + '\n' +
            str(__without_show(program)) + '\n' +
            '\n'.join(show_rules)
        )
    ).as_facts + META_MODELS + f"""
#show T : output({show_predicate}(T),B), conjunction(B).
show_term({show_predicate}(T)) :- output({show_predicate}(T),_).
""" + ("#show T : output(T,B), conjunction(B), not show_term(T)." if show_atoms else "")

    return __collect_models(the_program, [f"{up_to}", "--project"])


def __without_show(program: SymbolicProgram) -> SymbolicProgram:
    """The program without #show directives, so that all atoms are output by clingo."""
    return SymbolicProgram.of(statement for statement in program
                              if statement.ast_type.name not in ("ShowSignature", "ShowTerm"))


def __model_atoms(model: Model) -> tuple[GroundAtom, ...]:
    validate("model", model.contains_only_ground_atoms, equals=True, help_msg="{message}",
             message=f"The model must contain only atoms: {model}")
    return tuple(atom for atom in model if isinstance(atom, GroundAtom))


def __reduct_program(program: SymbolicProgram, model: Model, encoding: str) -> str:
    atoms = __model_atoms(model)
    return Model.of_atoms(
        reify_program(
            '\n'.join(f"#external {atom}." for atom in atoms) + '\n' +
            str(__without_show(program))
        )
    ).as_facts + META_MODEL_EXTENSION + encoding + \
        '\n'.join(f"true(L) :- output({atom},B), literal_tuple(B,L), L > 0." for atom in atoms)


@typechecked
def enumerate_counter_models(
        program: SymbolicProgram,
        model: Model,
        *,
        up_to: int = 0,
) -> tuple[Model, ...]:
    """
    Enumerate counter models of `model`: the models of the (Gelfond-Lifschitz) reduct of the program w.r.t. `model`
    that are proper subsets of `model` (up to `up_to` of them, all if 0). In the reduct, choice rules make their head
    atoms true in `model` mandatory. If `model` is a model of the program, `model` is a stable model if and only if
    there are no counter models.
    #show directives are ignored: all atoms are considered and reported. Raise `ValueError` if `model` contains
    numbers or strings.
    """
    validate("up_to", up_to, min_value=0)
    the_program = __reduct_program(program, model, META_COUNTER_MODELS)
    return __collect_models(the_program, [f"{up_to}", "--project"])


@typechecked
def validate_in_all_models(
        program: SymbolicProgram, *,
        true_atoms: Iterable[GroundAtom] = (),
        false_atoms: Iterable[GroundAtom] = (),
        unknown_atoms: Iterable[GroundAtom] = (),
) -> None:
    """
    Check that `true_atoms` are true and `false_atoms` are false in all models of the program (classical models, not
    only stable models). Raise `ValueError` if some atom has a different value in some model; if the program has no
    models, the check passes. All given atoms, including `unknown_atoms`, are prevented from being simplified by clingo.
    #show directives are ignored: all atoms are considered.
    """
    true_atoms, false_atoms, unknown_atoms = tuple(true_atoms), tuple(false_atoms), tuple(unknown_atoms)
    the_program = Model.of_atoms(
        reify_program(
            Model.of_atoms(true_atoms, false_atoms, unknown_atoms).as_choice_rules + '\n' +
            str(__without_show(program))
        )
    ).as_facts + META_MODELS + META_SHOW_ALL

    def check(mode: bool, atoms):
        models = __collect_models(the_program, ["--enum-mode=cautious" if mode else "--enum-mode=brave"])
        if not models:
            return  # no models: every atom is (vacuously) true and false in all models
        consequences = set(models[-1])
        for atom in atoms:
            validate(f"{mode} atom", atom in consequences, equals=mode,
                     help_msg="{message}", message=f"Atom {atom} was expected to be {str(mode).lower()} in all models")

    check(True, true_atoms)
    check(False, false_atoms)


@typechecked
def validate_in_all_models_of_the_reduct(
        program: SymbolicProgram, *,
        model: Model,
        true_atoms: Iterable[GroundAtom] = (),
) -> None:
    """
    Check that `true_atoms` are true in all minimal models of the reduct of the program w.r.t. `model` that contain
    `model`, i.e., that they are derived from the atoms of `model` by the reduct. Raise `ValueError` if some atom is
    false in some of these models; if there are no such models (e.g. a constraint is violated), the check passes.
    In the reduct, choice rules make their head atoms true in `model` mandatory. #show directives are ignored: all
    atoms are considered. Raise `ValueError` if `model` contains numbers or strings.
    """
    true_atoms = tuple(true_atoms)
    the_program = __reduct_program(program, model, META_REDUCT_MODELS)
    models = __collect_models(the_program, ["--enum-mode=cautious"])
    if not models:
        return  # no models: every atom is (vacuously) true in all models
    consequences = set(models[-1])
    for atom in true_atoms:
        validate("True atom", atom in consequences, equals=True,
                 help_msg="{message}", message=f"Atom {atom} was expected to be true in all models")


@typechecked
def validate_cannot_be_true_in_any_stable_model(
        program: SymbolicProgram,
        atom: GroundAtom,
        *,
        unknown_atoms: Iterable[GroundAtom] = (),
        local_prefix: str = "__",
) -> None:
    """
    Check that `atom` is false in all stable models of the program extended with any set of facts over non-local
    atoms (atoms whose predicate name does not start with `local_prefix`). Raise `ValueError` if `atom` is true in
    some of these stable models.
    The check considers the models of the program as simplified by clingo, so atoms that only occur in rule bodies
    (e.g. inputs of the program) should be given as `unknown_atoms`. #show directives are ignored.
    """
    unknown_atoms = tuple(unknown_atoms)
    program = __without_show(program)
    false_in_all_models = False
    try:
        validate_in_all_models(program=program, false_atoms=(atom,), unknown_atoms=unknown_atoms)
        false_in_all_models = True
    except ValueError:
        pass
    if false_in_all_models:
        return

    models = enumerate_models(program, true_atoms=(atom,), unknown_atoms=unknown_atoms)
    for model in models:
        the_program = SymbolicProgram.of(
            *program,
            (SymbolicRule.parse(f"{at}.") for at in __model_atoms(model)
             if not at.predicate_name.startswith(local_prefix))
        )
        validate("has counter model", enumerate_counter_models(the_program, model, up_to=1), length=1)


@typechecked
def validate_cannot_be_extended_to_stable_model(
        program: SymbolicProgram,
        *,
        true_atoms: Iterable[GroundAtom] = (),
        false_atoms: Iterable[GroundAtom] = (),
        unknown_atoms: Iterable[GroundAtom] = (),
        local_prefix: str = "__",
) -> None:
    """
    Check that no stable model of the program extended with any set of facts over non-local atoms (atoms whose
    predicate name does not start with `local_prefix`) has `true_atoms` true and `false_atoms` false. Raise
    `ValueError` if some of these stable models extends the partial assignment.
    As for `validate_cannot_be_true_in_any_stable_model`, atoms that only occur in rule bodies should be given as
    `unknown_atoms`. #show directives are ignored.
    """
    true_atoms, false_atoms, unknown_atoms = tuple(true_atoms), tuple(false_atoms), tuple(unknown_atoms)
    program = __without_show(program)
    false_in_all_models = False
    try:
        fail = f"__fail_{utils.uuid()}"
        validate_in_all_models(program=SymbolicProgram.of(
            (
                *program,
                SymbolicRule.parse(f"\n{fail} :- " + '; '.join(
                    [f"{atom}" for atom in true_atoms] + [f"not {atom}" for atom in false_atoms]
                ) + '.')
            )
        ), false_atoms=(GroundAtom.parse(fail),), unknown_atoms=(*true_atoms, *false_atoms, *unknown_atoms))
        false_in_all_models = True
    except ValueError:
        pass
    if false_in_all_models:
        return

    models = enumerate_models(program, true_atoms=true_atoms, false_atoms=false_atoms, unknown_atoms=unknown_atoms)
    for model in models:
        the_program = SymbolicProgram.of(
            *program,
            (SymbolicRule.parse(f"{at}.") for at in __model_atoms(model)
             if not at.predicate_name.startswith(local_prefix))
        )
        validate("has counter model", enumerate_counter_models(the_program, model, up_to=1), length=1)


def __solve_and_collect_symbols(control: clingo.Control) -> list[Sequence[clingo.Symbol]]:
    """The shown symbols of the models (no exception must escape from clingo callbacks: process them after solving)."""
    res: list[Sequence[clingo.Symbol]] = []
    control.solve(on_model=lambda model: res.append(model.symbols(shown=True)))
    return res


def __collect_models(program: str, options: list[str]) -> tuple[Model, ...]:
    control, messages = __logged_control(options)
    try:
        control.add(program)
        control.ground([("base", [])])
    except RuntimeError as error:
        raise ValueError(f"Invalid program: {' '.join(messages).strip() or error}") from error
    return tuple(Model.of_elements(model_symbols) for model_symbols in __solve_and_collect_symbols(control))


@typechecked
def pack_asp_chef_url(recipe: str, the_input: str | Model | Iterable[Model]) -> str:
    """
    The URL of the ASP Chef `recipe` (a URL) with `the_input` as input, replacing the input packed in the URL, if any.
    A model is given as facts, and several models are separated by `§`; the URL opens the recipe (`/open#`).
    """
    if isinstance(the_input, Model):
        the_input = the_input.as_facts
    elif not isinstance(the_input, str):
        the_input = '§'.join(model.as_facts for model in the_input)
    url = recipe.replace("/#", "/open#", 1)
    url = re.sub(r"#[^#;]*;", "#", url, count=1)  # drop the input already packed in the URL, if any
    url = url.replace("#", "#" + compress_object_for_url({"input": the_input}, suffix="") + ";", 1)
    return url


@typechecked
def pack_xasp_navigator_url(
        graph_model: Model,
        *,
        open_in_browser: bool = False,
        as_forest_with_roots: Model | None = None,
        with_chopped_body: bool = False,
        with_backward_search: bool = False,
        backward_search_symbols=(';', ',', ' :-', ':-'),
):
    """
    The URL of the xASP navigator showing `graph_model`, an explanation graph as computed by `explanation_graph`
    (atoms `node(Atom, Value, Reason)` and `link(Source, Target, Rule)`), and open it in the browser if
    `open_in_browser` is True.
    With `as_forest_with_roots`, the graph is unfolded into a forest from the given roots (raise `ValueError` if empty).
    Links are labelled by their rule, shortened by `SymbolicRule.with_chopped_body` (with `with_backward_search` and
    `backward_search_symbols`); links without a rule take the rule of their source node, shortened likewise only if
    `with_chopped_body` is True.
    """
    reason_map: Final = {
        "true": {
            "assumption": "true assumption",
            "support": "support",
            "constraint": "required true to falsify body",
            "last support": "required true to satisfy body of last supporting rule",
        },
        "false": {
            "assumption": "false assumption",
            "lack of support": "lack of support",
            "choice": "required false to satisfy choice rule upper bound",
            "head upper bound": "required false to satisfy choice rule upper bound",
            "constraint": "required false to falsify body",
            "last support": "required false to satisfy body of last supporting rule",
        },
    }

    graph = igraph.Graph(directed=True)

    atom_to_rule = {}
    for node in graph_model.filter(when=lambda atom: isinstance(atom, GroundAtom) and atom.predicate_name == "node"):
        name = node.arguments[0].string
        value = node.arguments[1].name
        reason = node.arguments[2].arguments[0].name.replace('_', ' ')
        atom_to_rule[name] = ""
        if len(node.arguments[2].arguments) >= 2:
            atom_to_rule[name] = node.arguments[2].arguments[1].string
            if with_chopped_body:
                atom_to_rule[name] = str(SymbolicRule.parse(node.arguments[2].arguments[1].string).with_chopped_body(
                    with_backward_search=with_backward_search, backward_search_symbols=backward_search_symbols
                ))
        graph.add_vertex(name, label=f"{name}\n{reason_map[value][reason]}")

    for link in graph_model.filter(when=lambda atom: isinstance(atom, GroundAtom) and atom.predicate_name == "link"):
        source = link.arguments[0].string
        target = link.arguments[1].string
        label = str(
            SymbolicRule.parse(link.arguments[2].string).with_chopped_body(
                with_backward_search=with_backward_search, backward_search_symbols=backward_search_symbols
            )
        ) if len(link.arguments) > 2 else atom_to_rule[source]
        graph.add_edge(source, target, label=label)

    if as_forest_with_roots is not None:
        validate("roots", len(as_forest_with_roots), min_value=1)
        forest, node_map = graph.unfold_tree(roots=[str(atom) for atom in as_forest_with_roots], mode="out")
        source_target_to_label = {
            (link.source, link.target): link["label"]
            for link in graph.es
        }
        for index, node in enumerate(node_map):
            forest.vs[index]["label"] = graph.vs[node]["label"]
        for index, link in enumerate(forest.es):
            forest.es[index]["label"] = source_target_to_label[(node_map[link.source], node_map[link.target])]
        graph = forest

    layout = graph.layout_reingold_tilford() if as_forest_with_roots else graph.layout_sugiyama()
    res = {
        "nodes": [
            {
                "id": index,
                "label": node["label"],
                "x": layout.coords[index][0],
                "y": layout.coords[index][1],
            }
            for index, node in enumerate(graph.vs)
        ],
        "links": [
            {
                "source": link.tuple[0],
                "target": link.tuple[1],
                "label": link["label"],
            }
            for link in graph.es
        ],
    }
    url = "https://xasp-navigator.alviano.net/#"
    # url = "http://localhost:5173/#"
    url += compress_object_for_url(res)
    if open_in_browser:
        webbrowser.open(url, new=0, autoraise=True)
    return url


def __explanation_graph_trim_selectors(
    control: clingo.Control,
    selectors: list[GroundAtom],
    selector_to_literal: dict[GroundAtom, int],
) -> None:
    found: list[int] = []

    def on_core(core):
        found[:] = core

    control.solve(
        assumptions=[selector_to_literal[selector] for selector in selectors]
        + [-1],
        on_core=on_core,
    )
    if len(found) == 0 or found[-1] != -1:
        while selectors and selector_to_literal[selectors[-1]] not in found:
            selectors.pop()
    else:
        selectors.clear()


def __explanation_graph_pus_program(
        program: SymbolicProgram,
        answer_set: Model,
        herbrand_base: Iterable[GroundAtom],
        query: Model,
        *,
        collect_pus_program: list[SymbolicProgram] | None = None,
):
    query_atoms = set(query)
    answer_set_atoms = set(answer_set)
    query_literals = []
    constraints: list[SymbolicRule] = []
    for atom in herbrand_base:
        if atom in query_atoms:
            query_literals.append(str(atom) if atom in answer_set_atoms else f"not {atom}")
            query_atoms.remove(atom)
        else:
            constraints.append(SymbolicRule.parse(
                f":- not {atom} %* assumption *%; __pus__(answer_set,{len(constraints)})." if atom in answer_set_atoms else
                f":-     {atom} %* assumption *%; __pus__(answer_set,{len(constraints)})."
            ))
    for atom in query_atoms:  # query atoms not in the herbrand base (explanation_graph adds them, though)
        query_literals.append(str(atom) if atom in answer_set_atoms else f"not {atom}")

    all_selectors = [GroundAtom.parse(f"__pus__(program,{index})") for index in range(len(program))] + [
        GroundAtom.parse(f"__pus__(answer_set,{index})") for index in range(len(constraints))
    ]

    pus_program = SymbolicProgram.of(
        *(rule.with_extended_body(SymbolicAtom.parse(f"__pus__(program,{index})"))
          for index, rule in enumerate(program)),
        *constraints,
        SymbolicRule.parse(f"__pus__ :- {', '.join(query_literals)}."),
        SymbolicRule.parse(
            "{"
            + f"__pus__(program,0..{len(program) - 1})"
            + (
                f"; __pus__(answer_set,0..{len(constraints) - 1})"
                if len(constraints) > 0
                else ""
            )
            + "}."
        ),
    )
    if collect_pus_program is not None:
        collect_pus_program.append(SymbolicProgram.parse('\n'.join(f"{atom}." for atom in all_selectors)))
        collect_pus_program.append(pus_program)
    pus_program = pus_program.with_named_anonymous_variables.expand_global_and_local_variables(
        herbrand_base=Model.of_atoms(*herbrand_base, *all_selectors, sort=False)
    )

    control = clingo.Control(["--supp-models", "--no-ufs-check", "--sat-prepro=no", "--eq=0", "--no-backprop"])
    control.add(str(pus_program))
    for atom in herbrand_base:
        control.add(f"#external {atom}.")
    control.ground([("base", [])])
    selector_to_literal = {}
    literal_to_selector = {}
    for symbolic_atom in control.symbolic_atoms.by_signature("__pus__", 2):
        selector = GroundAtom.parse(str(symbolic_atom.symbol))
        selector_to_literal[selector] = symbolic_atom.literal
        literal_to_selector[symbolic_atom.literal] = selector

    class Stopper(clingo.Propagator):
        def init(self, init):
            program_literal = init.symbolic_atoms[clingo.Function("__pus__")].literal
            init.add_watch(init.solver_literal(program_literal))

        def propagate(self, ctl: clingo.PropagateControl, changes: Sequence[int]) -> None:
            ctl.add_clause(clause=[-changes[0]], tag=True)

    control.register_propagator(Stopper())
    selectors = list(all_selectors)
    __explanation_graph_trim_selectors(
        control=control,
        selectors=selectors,
        selector_to_literal=selector_to_literal,
    )

    required_selectors = 0
    while required_selectors < len(selectors):
        required_selectors += 1
        selectors.insert(
            0, selectors.pop()
        )  # last selector is required... move it ahead
        __explanation_graph_trim_selectors(
            control=control,
            selectors=selectors,
            selector_to_literal=selector_to_literal,
        )

    selectors_program = SymbolicProgram.parse('\n'.join(f"{atom}." for atom in selectors))
    pus_program = SymbolicProgram.of(*pus_program, *selectors_program)
    if collect_pus_program is not None:
        collect_pus_program.append(selectors_program)
        collect_pus_program.append(pus_program)
    return pus_program


def __ground_term_values(term: clingo.ast.AST) -> list[clingo.Symbol] | None:
    """The values of a ground term (several for intervals and pools), or None if it is not ground."""
    text = str(term)
    try:
        return [clingo.parse_term(text, logger=lambda _code, _message: None)]
    except RuntimeError:
        pass
    control, _ = __logged_control()
    try:
        control.add(f"__eval({text}).")
        control.ground([("base", [])])
    except RuntimeError:
        return None
    return sorted(atom.symbol.arguments[0] for atom in control.symbolic_atoms.by_signature("__eval", 1))


def __rule_literals(rule: clingo.ast.AST) -> list[tuple[str, clingo.ast.AST]]:
    """The literals over symbolic atoms of the rule, with their kind: `split` (several values give several rules),
    `element` (several values give several elements of a choice), `single` (several values are not supported)."""
    def symbolic(literal: clingo.ast.AST) -> bool:
        return literal.ast_type == clingo.ast.ASTType.Literal and \
            literal.atom.ast_type == clingo.ast.ASTType.SymbolicAtom

    res = []
    head = rule.head
    if symbolic(head):
        res.append(("split", head))
    elif head.ast_type == clingo.ast.ASTType.Disjunction:
        single = len(head.elements) == 1 and len(head.elements[0].condition) == 0
        for element in head.elements:
            res.append(("split" if single else "single", element.literal))
            res.extend(("single", literal) for literal in element.condition if symbolic(literal))
    elif head.ast_type == clingo.ast.ASTType.Aggregate:
        for element in head.elements:  # elements of kind `element` are in the order of the elements of the head
            res.append(("element" if len(element.condition) == 0 else "single", element.literal))
            res.extend(("single", literal) for literal in element.condition if symbolic(literal))
    for literal in rule.body:
        if symbolic(literal):
            res.append(("split", literal))
        elif literal.ast_type == clingo.ast.ASTType.ConditionalLiteral:
            res.extend(("single", lit) for lit in (literal.literal, *literal.condition) if symbolic(lit))
    return [(kind, literal) for kind, literal in res if symbolic(literal)]


def __evaluate_ground_terms(program: SymbolicProgram) -> SymbolicProgram:
    """The program with ground arithmetic, intervals and pools in atoms evaluated (rules without them are unchanged)."""
    rules = []
    for rule in program:
        statements: list[clingo.ast.AST] = []
        clingo.ast.parse_string(str(rule), statements.append)
        ast_rule = statements[-1]
        if ast_rule.ast_type != clingo.ast.ASTType.Rule:
            rules.append(rule)
            continue
        literals = __rule_literals(ast_rule)
        values = [__ground_term_values(literal.atom.symbol) for _, literal in literals]
        if all(value is None or (len(value) == 1 and str(value[0]) == str(literal.atom.symbol))
               for value, (_, literal) in zip(values, literals, strict=True)):
            rules.append(rule)
            continue
        for value, (kind, _) in zip(values, literals, strict=True):
            if kind == "single" and value is not None and len(value) != 1:
                raise ValueError(f"Intervals and pools are not supported in disjunctive heads with several atoms and in "
                                 f"conditional literals: {rule}")
        split = [index for index, (kind, _) in enumerate(literals) if kind == "split" and values[index] is not None]
        for combination in itertools.product(*(values[index] or [] for index in split)):
            new_rule = copy.deepcopy(ast_rule)
            new_literals = __rule_literals(new_rule)
            for index, (_, literal) in enumerate(new_literals):
                value = values[index]
                if value is not None and len(value) == 1:
                    literal.atom.symbol = clingo.ast.SymbolicTerm(literal.location, value[0])
            for index, symbol in zip(split, combination, strict=True):
                literal = new_literals[index][1]
                literal.atom.symbol = clingo.ast.SymbolicTerm(literal.location, symbol)
            if new_rule.head.ast_type == clingo.ast.ASTType.Aggregate:
                element_values = [values[index] for index, (kind, _) in enumerate(literals) if kind == "element"]
                elements = []
                for element in new_rule.head.elements:
                    value = element_values.pop(0) if len(element.condition) == 0 else None
                    if value is None or len(value) == 1:
                        elements.append(element)
                        continue
                    for symbol in value:
                        new_element = copy.deepcopy(element)
                        new_element.literal.atom.symbol = clingo.ast.SymbolicTerm(element.location, symbol)
                        elements.append(new_element)
                new_rule.head.elements = elements
            rules.append(SymbolicRule.parse(str(new_rule)))
    return SymbolicProgram.of(rules)


@typechecked
def explanation_graph(
        program: SymbolicProgram,
        answer_set: Model,
        herbrand_base: Iterable[GroundAtom],
        query: Model,
        *,
        collect_pus_program: list[SymbolicProgram] | None = None,
) -> Model:
    """
    Compute an explanation graph for a conjunctive query.
    :param program: The program of interest (including facts, possibly partially expanded and reordered);
           #show directives and weak constraints are ignored
    :param answer_set: All true atoms from the program (the program must not have #show directives)
    :param herbrand_base: Some atoms of interest in addition to those mentioned in the answer set and in the query
           (atoms of the answer set and of the query are added to it if missing)
    :param query: The conjunctive query in the form of facts (truth values implicit from the answer set)
    :param collect_pus_program: An optional list that will be extended with four programs:
    [0] the selectors in the program (in the form of facts);
    [1] the symbolic program used to compute the 1-PUS;
    [2] the reduced selectors being the preferred 1-PUS;
    [3] the expanded program (at index 0) including the preferred 1-PUS (at index 2).
    :return: a graph encoded by predicates node and link (with labels on nodes and links)

    Ground arithmetic, intervals and pools in atoms are evaluated (an interval or pool gives several rules, or several
    elements of a choice); `ValueError` is raised for intervals and pools in disjunctive heads with several atoms and
    in conditional literals, and for aggregates (other than choice rules).
    """
    unsupported = [statement for statement in program if not statement.is_rule and
                   statement.ast_type.name not in ("ShowSignature", "ShowTerm", "Minimize")]
    if unsupported:
        raise ValueError(f"Explanation graphs support rules only (#show and weak constraints are ignored); "
                         f"unsupported statement: {unsupported[0]}")
    program = SymbolicProgram.of(rule for rule in program if rule.is_rule)
    for rule in program:
        statements: list[clingo.ast.AST] = []
        clingo.ast.parse_string(str(rule), statements.append)
        if any(literal.ast_type == clingo.ast.ASTType.Literal and
               literal.atom.ast_type in (clingo.ast.ASTType.BodyAggregate, clingo.ast.ASTType.Aggregate)
               for literal in statements[-1].body) or \
                statements[-1].head.ast_type in (clingo.ast.ASTType.HeadAggregate,):
            raise ValueError(f"Explanation graphs do not support aggregates (except choice rules): {rule}")
    base = list(herbrand_base)
    known_atoms = set(base)
    for element in (*answer_set, *query):
        if isinstance(element, GroundAtom) and element not in known_atoms:
            known_atoms.add(element)
            base.append(element)
    pus_program = __explanation_graph_pus_program(program, answer_set, base, query,
                                                  collect_pus_program=collect_pus_program)
    pus_program = __evaluate_ground_terms(pus_program)

    serialization = '\n'.join(
        [f"{atom}." for atom in pus_program.serialize_as_strings(base64_encode=False)] +
        [f'query({clingo.String(str(query_atom))}).' for query_atom in query]
    )

    seen = set()
    sequence = []
    terminate = []
    previous_len = 0

    def collect(symbols: Sequence[clingo.Symbol]) -> None:
        for at in symbols:
            atom = GroundAtom(at)
            key: tuple[str | clingo.Symbol, ...]
            if atom.predicate_name in ["assign", "constraint"]:
                key = (atom.predicate_name, atom.arguments[0])
            elif atom.predicate_name == "cannot_support":
                key = (atom.predicate_name, atom.arguments[0], atom.arguments[1])
            elif atom.predicate_name == "done":
                terminate.append(True)
                continue
            else:
                raise ValueError(f"Unexpected atom in the derivation sequence: {atom}")
            if key not in seen:
                seen.add(key)
                sequence.append(atom)

    sequence_control = clingo.Control(["1", "--solve-limit=1"])
    sequence_control.add(META_DERIVATION_SEQUENCE)
    sequence_control.add(serialization)

    while not terminate:
        for atom in sequence[previous_len:]:
            sequence_control.add(f"{atom}.")
        previous_len = len(sequence)
        sequence_control.ground([("base", []), ("derivation_sequence", [])])
        # no exception must escape from clingo callbacks: symbols are processed after solving
        for symbols in __solve_and_collect_symbols(sequence_control):
            collect(symbols)
        if len(sequence) <= previous_len:
            raise ValueError("The derivation sequence cannot be extended: the explanation graph cannot be computed")

    res = []
    pattern = re.compile(r'__pus__\(answer_set,\d+\)\.$')

    def rewrite_links(symbols: Sequence[clingo.Symbol]) -> None:
        for at in symbols:
            atom = GroundAtom(at)
            if atom.predicate_name == "node":
                reason = atom.arguments[2]
                if len(reason.arguments) > 1 and re.search(pattern, reason.arguments[1].string):
                    atom = GroundAtom.parse(f"node({atom.arguments[0]},{atom.arguments[1]},(assumption,))")
            res.append(atom)

    links_control = clingo.Control(["1", "--solve-limit=1"])
    links_control.add(META_EXPLANATION_GRAPH)
    links_control.add(serialization)
    for atom in sequence:
        links_control.add(f"{atom}.")
    links_control.ground([("base", [])])
    for symbols in __solve_and_collect_symbols(links_control):
        rewrite_links(symbols)
    return Model.of_elements(res, sort=False)


META_MODELS = """
atom( A ) :- atom_tuple(_,A).
atom(|L|) :-          literal_tuple(_,L).
atom(|L|) :- weighted_literal_tuple(_,L).

% atoms of the program are output, and guessed; the others are auxiliary atoms introduced by clingo, and derived
% (atoms of #show directives, rewritten as rules by enumerate_models, are derived)
visible(L) :- output(T,B), literal_tuple(B,L), L > 0, not show_term(T).
{ hold(A) : atom(A), visible(A) }.

conjunction(B) :- literal_tuple(B),
        hold(L) : literal_tuple(B, L), L > 0;
    not hold(L) : literal_tuple(B,-L), L > 0.

body(normal(B)) :- rule(_,normal(B)), conjunction(B).
body(sum(B,G))  :- rule(_,sum(B,G)),
    #sum { W,L :     hold(L), weighted_literal_tuple(B, L,W), L > 0 ;
           W,L : not hold(L), weighted_literal_tuple(B,-L,W), L > 0 } >= G.

  hold(A) : atom_tuple(H,A)   :- rule(disjunction(H),B), body(B).
{ hold(A) : atom_tuple(H,A) } :- rule(choice(H),B), body(B).

#show.

% avoid warnings
show_term(0) :- #false.
output(0,0) :- #false.
atom_tuple(0,0) :- #false.
conjunction(0) :- #false.
literal_tuple(0) :- #false.
literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0,0) :- #false.
rule(0,0) :- #false.
"""

META_SHOW_ALL = """
#show T : output(T,B), conjunction(B).
"""

META_MODEL_EXTENSION = """
atom( A ) :- atom_tuple(_,A).
atom(|L|) :-          literal_tuple(_,L).
atom(|L|) :- weighted_literal_tuple(_,L).

% atoms of the program are output; the others are auxiliary atoms introduced by clingo
visible(L) :- output(_,B), literal_tuple(B,L), L > 0.

% t/1 is the model (true/1, on visible atoms) extended to auxiliary atoms by the rules defining them
t(A) :- true(A).

conjunction_t(B) :- literal_tuple(B),
        t(L) : literal_tuple(B, L), L > 0;
    not t(L) : literal_tuple(B,-L), L > 0.

body_t(normal(B)) :- rule(_,normal(B)), conjunction_t(B).
body_t(sum(B,G))  :- rule(_,sum(B,G)),
    #sum { W,L :     t(L), weighted_literal_tuple(B, L,W), L > 0 ;
           W,L : not t(L), weighted_literal_tuple(B,-L,W), L > 0 } >= G.

auxiliary_head(H) :- atom_tuple(H,A), not visible(A).
  t(A) : atom_tuple(H,A), not visible(A)   :- rule(disjunction(H),B), body_t(B), auxiliary_head(H);
                                              not t(A1) : atom_tuple(H,A1), visible(A1).
{ t(A) : atom_tuple(H,A), not visible(A) } :- rule(     choice(H),B), body_t(B).

% avoid warnings
atom_tuple(0,0) :- #false.
literal_tuple(0) :- #false.
literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0,0) :- #false.
rule(0,0) :- #false.
output(0,0) :- #false.
true(0) :- #false.
"""

META_COUNTER_MODELS = """
% h/1 is a proper subset of the model (on visible atoms) that is a model of the reduct
{ h(A) } :- t(A).
:- h(A) : true(A).

conjunction(B) :- literal_tuple(B),
        h(L) : literal_tuple(B, L), L > 0;
    not t(L) : literal_tuple(B,-L), L > 0.

body(normal(B)) :- rule(_,normal(B)), conjunction(B).
body(sum(B,G))  :- rule(_,sum(B,G)),
    #sum { W,L :     h(L), weighted_literal_tuple(B, L,W), L > 0 ;
           W,L : not t(L), weighted_literal_tuple(B,-L,W), L > 0 } >= G.

:- rule(disjunction(H),B), body(B), not h(A) : atom_tuple(H,A).
:- rule(     choice(H),B), body(B), atom_tuple(H,A), t(A), not h(A).

#show.
#show T : output(T,B), conjunction(B).
"""

META_REDUCT_MODELS = """
% hold/1 is a minimal model of the reduct containing the model
hold(A) :- true(A).

conjunction(B) :- literal_tuple(B),
        hold(L) : literal_tuple(B, L), L > 0;
    not t(L) : literal_tuple(B,-L), L > 0.

body(normal(B)) :- rule(_,normal(B)), conjunction(B).
body(sum(B,G))  :- rule(_,sum(B,G)),
    #sum { W,L :     hold(L), weighted_literal_tuple(B, L,W), L > 0 ;
           W,L : not t(L), weighted_literal_tuple(B,-L,W), L > 0 } >= G.

hold(A) : atom_tuple(H,A) :- rule(disjunction(H),B), body(B).
hold(A) :- rule(choice(H),B), body(B), atom_tuple(H,A), t(A).

#show.
#show T : output(T,B), conjunction(B).
"""

META_HT_MODELS = """
#const option=1.

atom( A ) :- atom_tuple(_,A).
atom(|L|) :-          literal_tuple(_,L).
atom(|L|) :- weighted_literal_tuple(_,L).

model(h). model(t).

{ hold(A,h) } :- atom(A),    option = 1.
{ hold(A,t) } :- atom(A).
:- hold(L,h), not hold(L,t).

conjunction(B,M) :- model(M), literal_tuple(B),
        hold(L,M) : literal_tuple(B, L), L > 0;
    not hold(L,t) : literal_tuple(B,-L), L > 0.

body(normal(B),M) :- rule(_,normal(B)), conjunction(B,M).
body(sum(B,G),M)  :- model(M), rule(_,sum(B,G)),
    #sum { W,L :     hold(L,M), weighted_literal_tuple(B, L,W), L > 0 ;
           W,L : not hold(L,t), weighted_literal_tuple(B,-L,W), L > 0 } >= G.

               hold(A,M) :  atom_tuple(H,A)   :- rule(disjunction(H),B), body(B,M).
hold(A,M); not hold(A,t) :- atom_tuple(H,A),     rule(     choice(H),B), body(B,M).

#show.
#show (T,M) : output(T,B), conjunction(B,M).

% avoid warnings
atom_tuple(0,0) :- #false.
conjunction(0) :- #false.
literal_tuple(0) :- #false.
literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0,0) :- #false.
rule(0,0) :- #false.
"""

META_DERIVATION_SEQUENCE = """
head_bounds(Rule, LowerBound, UpperBound) :-
  rule(Rule), choice(Rule, LowerBound, UpperBound).
head_bounds(Rule, 1, Size) :-
  rule(Rule), not choice(Rule,_,_);
  Size = #count{HeadAtom : head(Rule, HeadAtom)}.

atom(Atom) :- head(Rule, Atom).
atom(Atom) :- pos_body(Rule, Atom).
atom(Atom) :- neg_body(Rule, Atom).

assign'(HeadAtom, true, (support, Rule)) :-
  rule(Rule), head_bounds(Rule, LowerBound, UpperBound);
  head(Rule, HeadAtom), #sum{1, Atom : head(Rule, Atom); -1, Atom : head(Rule, Atom), assign(Atom, false, _)} = LowerBound;
  assign(BodyAtom, true, _) : pos_body(Rule, BodyAtom);
  assign(BodyAtom, false, _) : neg_body(Rule, BodyAtom).

assign'(HeadAtom, false, (head_upper_bound, Rule)) :-
  rule(Rule), head_bounds(Rule, LowerBound, UpperBound);
  head(Rule, HeadAtom), #count{Atom : head(Rule, Atom), assign(Atom, true, _), Atom != HeadAtom} = UpperBound;
  assign(BodyAtom, true, _) : pos_body(Rule, BodyAtom);
  assign(BodyAtom, false, _) : neg_body(Rule, BodyAtom).

cannot_support(Rule, HeadAtom, OtherHeadAtom) :-
  rule(Rule), head(Rule, HeadAtom), not choice(Rule,_,_);
  head(Rule, OtherHeadAtom), OtherHeadAtom != HeadAtom, assign(OtherHeadAtom, true, _).
cannot_support(Rule, HeadAtom, BodyAtom) :-
  rule(Rule), head(Rule, HeadAtom);
  pos_body(Rule, BodyAtom), assign(BodyAtom, false, _).
cannot_support(Rule, HeadAtom, BodyAtom) :-
  rule(Rule), head(Rule, HeadAtom);
  neg_body(Rule, BodyAtom), assign(BodyAtom, true, _).

assign'(Atom, false, (lack_of_support,)) :-
  atom(Atom);
  cannot_support(Rule, Atom, _) : head(Rule, Atom).

last_support(Rule, Atom) :-
  assign(Atom, true, _), head(Rule, Atom);
  cannot_support(Rule', Atom, _) : head(Rule', Atom), Rule' != Rule.

assign'(BodyAtom, true, (last_support, Rule, Atom)) :-
  last_support(Rule, Atom);
  pos_body(Rule, BodyAtom).
assign'(BodyAtom, false, (last_support, Rule, Atom)) :-
  last_support(Rule, Atom);
  neg_body(Rule, BodyAtom).

constraint(Rule, upper_bound) :-
  rule(Rule), head_bounds(Rule, LowerBound, UpperBound);
  #count{Atom : head(Rule, Atom), assign(Atom, true, _)} > UpperBound.
constraint(Rule, lower_bound) :-
  rule(Rule), head_bounds(Rule, LowerBound, UpperBound);
  #sum{1, Atom : head(Rule, Atom); -1, Atom : head(Rule, Atom), assign(Atom, false, _)} < LowerBound.

assign'(Atom, false, (constraint, Rule, Bound)) :-
  constraint(Rule, Bound), pos_body(Rule, Atom);
  assign(Atom', true, _) : pos_body(Rule, Atom'), Atom' != Atom;
  assign(Atom', false, _) : neg_body(Rule,Atom').
assign'(Atom, true, (constraint, Rule, Bound)) :-
  constraint(Rule, Bound), neg_body(Rule, Atom);
  assign(Atom', true, _) : pos_body(Rule, Atom');
  assign(Atom', false, _) : neg_body(Rule,Atom'), Atom' != Atom.

#show.
#show assign(Atom, Value, Reason) : assign'(Atom, Value, Reason), not assign(Atom, _, _).
#show cannot_support/3.
#show constraint/2.
#show done : #count{Atom : query(Atom), not assign'(Atom, _, _)} == 0.

% avoid warnings
head(0,0) :- #false.
pos_body(0,0) :- #false.
neg_body(0,0) :- #false.
assign(0,false,0) :- #false.
assign(0,true,0) :- #false.
"""

META_EXPLANATION_GRAPH = """
link(Atom, BodyAtom, Rule) :-
  assign(Atom, _, (support, Rule));
  pos_body(Rule, BodyAtom).
link(Atom, BodyAtom, Rule) :-
  assign(Atom, _, (support, Rule));
  neg_body(Rule, BodyAtom).
link(Atom, FalseHeadAtom, Rule) :-
  assign(Atom, _, (support, Rule));
  head(Rule, FalseHeadAtom), assign(FalseHeadAtom, false, _).

link(Atom, BodyAtom, Rule) :-
  assign(Atom, _, (head_upper_bound, Rule));
  pos_body(Rule, BodyAtom).
link(Atom, BodyAtom, Rule) :-
  assign(Atom, _, (head_upper_bound, Rule));
  neg_body(Rule, BodyAtom).
link(Atom, TrueHeadAtom, Rule) :-
  assign(Atom, _, (head_upper_bound, Rule));
  head(Rule, TrueHeadAtom), assign(TrueHeadAtom, true, _).

link(Atom, BecauseOfAtom, Rule) :-
  assign(Atom, _, (lack_of_support,));
  head(Rule, Atom), cannot_support(Rule, Atom, BecauseOfAtom).

link(Atom, AtomToSupport, Rule) :-
  assign(Atom, _, (last_support, Rule, AtomToSupport)).
link(Atom, BecauseOfAtom, Rule') :-
  assign(Atom, _, (last_support, Rule, AtomToSupport));
  cannot_support(Rule', AtomToSupport, BecauseOfAtom).

link(Atom, TrueHeadAtom, Rule) :-
  assign(Atom, _, (constraint, Rule, upper_bound));
  head(Rule, TrueHeadAtom), assign(TrueHeadAtom, true, _).
link(Atom, FalseHeadAtom, Rule) :-
  assign(Atom, _, (constraint, Rule, lower_bound));
  head(Rule, FalseHeadAtom), assign(FalseHeadAtom, false, _).
link(Atom, BodyAtom, Rule) :-
  assign(Atom, _, (constraint, Rule, _));
  pos_body(Rule, BodyAtom), BodyAtom != Atom.
link(Atom, BodyAtom, Rule) :-
  assign(Atom, _, (constraint, Rule, _));
  neg_body(Rule, BodyAtom), BodyAtom != Atom.


reach(Atom) :- query(Atom).
reach(Atom') :- reach(Atom), link(Atom, Atom', _), not hide(Atom').
hide(Atom) :- head(Rule, Atom); not pos_body(Rule,_); not neg_body(Rule,_).

#show.
#show node("None",true,(assumption,)).
#show node(X,V,R) : assign(X,V,R), reach(X).
#show link(X,Y,R) : link(X,Y,R), reach(X), reach(Y).
#show link(X,"None",R) : assign(X,V,(I,R)), reach(X), I != support, not reach(Y) : link(X,Y,_).
#show link(X,"None",R) : assign(X,V,(constraint,R,_)), reach(X), not reach(Y) : link(X,Y,_).
#show link(X,"None","__in_no_head__ :- __pus__.") : assign(X,V,(lack_of_support,)), reach(X), not reach(Y) : link(X,Y,_).

% avoid warnings
head(0,0) :- #false.
pos_body(0,0) :- #false.
neg_body(0,0) :- #false.
assign(0,0,0) :- #false.
constraint(0,0) :- #false.
cannot_support(0,0,0) :- #false.
"""