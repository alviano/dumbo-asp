import re
import subprocess
import webbrowser
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Final

import clingo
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
    #external) are kept in every subset.
    """
    predicate: Final = "__mus__"
    kept_statements = [statement for statement in program if not statement.is_rule and
                       statement.ast_type.name not in ("ShowSignature", "ShowTerm", "Minimize")]
    program = SymbolicProgram.of(rule for rule in program if rule.is_rule)
    if over_the_ground_program:
        rules = [
            SymbolicRule.parse(f"__constant{predicate}({';'.join(str(term) for term in program.herbrand_universe)}).")
        ]
        for index, rule in enumerate(program, start=1):
            terms = ','.join([str(index), *rule.global_safe_variables])
            rules.append(rule.with_extended_body(SymbolicAtom.parse(f"{predicate}({terms})")))
            variables = '; '.join(f"__constant{predicate}({variable})" for variable in rule.global_safe_variables)
            rules.append(SymbolicRule.parse(f"{{{predicate}({terms})}} :- {variables}."))
        mus_program = SymbolicProgram.of(rules, kept_statements)
    else:
        mus_program = SymbolicProgram.of(
            *(rule.with_extended_body(SymbolicAtom.parse(f"{predicate}({index})"))
              for index, rule in enumerate(program, start=1)),
            SymbolicRule.parse(
                f"{{{predicate}(1..{len(program)})}}."
            ),
            kept_statements,
        )
    # executables are run directly (no shell), so paths are never interpreted
    grounding = subprocess.run(
        [str(clingo_path), "--output=smodels"],
        input=str(mus_program).encode(),
        capture_output=True,
    )
    validate("exit code", grounding.returncode, equals=0,
             help_msg=f"Grounding failed: {grounding.stderr.decode().strip()}")
    res = subprocess.run(
        [str(wasp), "--silent", f"--mus={predicate}", "-n", str(up_to if up_to.is_int else 0)],
        input=grounding.stdout,
        capture_output=True,
    )
    validate("exit code", res.returncode, equals=0,
             help_msg=f"Computation failed: {res.stderr.decode().strip()}")
    lines = res.stdout.decode().split('\n')
    muses = [Model.of_atoms(line.split()[2:]) for line in lines if line]
    if not over_the_ground_program:
        return [SymbolicProgram.of(program[atom.arguments[0].number - 1] for atom in mus) for mus in muses]
    subsets = []
    for mus in muses:
        rules = []
        for atom in mus:
            rule = program[atom.arguments[0].number - 1]
            rules.append(rule.apply_variable_substitution(**{
                variable: SymbolicTerm.parse(str(atom.arguments[index]))
                for index, variable in enumerate(rule.global_safe_variables, start=1)
            }))
        subsets.append(SymbolicProgram.of(rules))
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
    Enumerate models of the program that are compatible with the partial assignment.
    Note that the program may be simplified by clingo, so you may want to specify some unknown atoms to prevent
    such simplifications.
    """
    validate("up_to", up_to, min_value=0)

    the_program = Model.of_atoms(
        reify_program(
            Model.of_atoms(true_atoms).as_facts +
            '\n'.join(f":- {atom}." for atom in false_atoms) +
            Model.of_atoms(unknown_atoms).as_choice_rules +
            str(program)
        )
    ).as_facts + META_MODELS

    return __collect_models(the_program, [f"{up_to}"])


@typechecked
def enumerate_counter_models(
        program: SymbolicProgram,
        model: Model,
        *,
        up_to: int = 0,
) -> tuple[Model, ...]:
    """
    Enumerate counter models of `model`: the models of the reduct of the program w.r.t. `model` obtained from a
    subset of `model` and not containing all atoms of `model` (up to `up_to` of them, all if 0).
    If `model` is a model of the program, they are the models of the reduct strictly contained in `model`, so `model`
    is a stable model if and only if there are no counter models. Only shown atoms are reported.
    """
    validate("up_to", up_to, min_value=0)

    the_program = Model.of_atoms(
        reify_program(
            '\n'.join(f"#external {atom}." for atom in model) +
            str(program)
        )
    ).as_facts + META_COUNTER_MODELS + '\n'.join(f"true(L) :- output({atom},B), literal_tuple(B,L)." for atom in model)

    return __collect_models(the_program, [f"{up_to}"])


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
    """
    the_program = Model.of_atoms(
        reify_program(
            Model.of_atoms(true_atoms, false_atoms, unknown_atoms).as_choice_rules +
            str(program)
        )
    ).as_facts + META_MODELS

    def check(mode: bool, atoms):
        models = __collect_models(the_program, ["--enum-mode=cautious" if mode else "--enum-mode=brave"])
        if not models:
            return  # no models: every atom is (vacuously) true and false in all models
        consequences = set(models[-1])
        for atom in atoms:
            validate(f"{mode} atom", atom in consequences, equals=mode,
                     help_msg=f"Atom {atom} was expected to be {str(mode).lower()} in all models")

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
    """
    the_program = Model.of_atoms(
        reify_program(
            '\n'.join(f"#external {atom}." for atom in model) +
            str(program)
        )
    ).as_facts + META_REDUCT_MODELS + '\n'.join(f"true(L) :- output({atom},B), literal_tuple(B,L)." for atom in model)
    models = __collect_models(the_program, ["--enum-mode=cautious"])
    if not models:
        return  # no models: every atom is (vacuously) true in all models
    consequences = set(models[-1])
    for atom in true_atoms:
        validate("True atom", atom in consequences, equals=True,
                 help_msg=f"Atom {atom} was expected to be true in all models")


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
    (e.g. inputs of the program) should be given as `unknown_atoms`.
    """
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
            (SymbolicRule.parse(f"{at}.") for at in model if not at.predicate_name.startswith(local_prefix))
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
    `unknown_atoms`.
    """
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
            (SymbolicRule.parse(f"{at}.") for at in model if not at.predicate_name.startswith(local_prefix))
        )
        validate("has counter model", enumerate_counter_models(the_program, model, up_to=1), length=1)


def __collect_models(program: str, options: list[str]) -> tuple[Model, ...]:
    control = clingo.Control(options)
    control.add(program)
    control.ground([("base", [])])
    res = []

    def collect(model):
        res.append(Model.of_atoms(model.symbols(shown=True)))

    control.solve(on_model=collect)
    return tuple(res)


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
    for atom in query_atoms:
        query_literals.append(f"not {atom}")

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
    :param query: The conjunctive query in the form of facts (truth values implicit from the answer set)
    :param collect_pus_program: An optional list that will be extended with four programs:
    [0] the selectors in the program (in the form of facts);
    [1] the symbolic program used to compute the 1-PUS;
    [2] the reduced selectors being the preferred 1-PUS;
    [3] the expanded program (at index 0) including the preferred 1-PUS (at index 2).
    :return: a graph encoded by predicates node and link (with labels on nodes and links)
    """
    unsupported = [statement for statement in program if not statement.is_rule and
                   statement.ast_type.name not in ("ShowSignature", "ShowTerm", "Minimize")]
    if unsupported:
        raise ValueError(f"Explanation graphs support rules only (#show and weak constraints are ignored); "
                         f"unsupported statement: {unsupported[0]}")
    program = SymbolicProgram.of(rule for rule in program if rule.is_rule)
    pus_program = __explanation_graph_pus_program(program, answer_set, herbrand_base, query,
                                                  collect_pus_program=collect_pus_program)

    serialization = '\n'.join(
        [f"{atom}." for atom in pus_program.serialize_as_strings(base64_encode=False)] +
        [f'query({clingo.String(str(query_atom))}).' for query_atom in query]
    )

    seen = set()
    sequence = []
    terminate = []
    previous_len = 0

    def collect(model):
        for at in model.symbols(shown=True):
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
        sequence_control.solve(on_model=collect)
        if len(sequence) <= previous_len:
            raise ValueError("The derivation sequence cannot be extended: the explanation graph cannot be computed")

    res = []
    pattern = re.compile(r'__pus__\(answer_set,\d+\)\.$')

    def rewrite_links(model):
        for at in model.symbols(shown=True):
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
    links_control.solve(on_model=rewrite_links)
    return Model.of_elements(res, sort=False)


META_MODELS = """
atom( A ) :- atom_tuple(_,A).
atom(|L|) :-          literal_tuple(_,L).
atom(|L|) :- weighted_literal_tuple(_,L).

{ hold(A) : atom(A) }.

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
#show T : output(T,B), conjunction(B).

% avoid warnings
atom_tuple(0,0) :- #false.
conjunction(0) :- #false.
literal_tuple(0) :- #false.
literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0,0) :- #false.
rule(0,0) :- #false.
"""

META_COUNTER_MODELS = """
atom( A ) :- atom_tuple(_,A).
atom(|L|) :-          literal_tuple(_,L).
atom(|L|) :- weighted_literal_tuple(_,L).

{hold(A)} :- atom(A), true(A).
:- hold(A) : true(A).

conjunction(B) :- literal_tuple(B),
        hold(L) : literal_tuple(B, L), L > 0;
    not true(L) : literal_tuple(B,-L), L > 0.

body(normal(B)) :- rule(_,normal(B)), conjunction(B).
body(sum(B,G))  :- rule(_,sum(B,G)),
    #sum { W,L :     hold(L), weighted_literal_tuple(B, L,W), L > 0 ;
           W,L : not true(L), weighted_literal_tuple(B,-L,W), L > 0 } >= G.

  hold(A) : atom_tuple(H,A)   :- rule(disjunction(H),B), body(B).
{ hold(A) : atom_tuple(H,A) } :- rule(     choice(H),B), body(B).

#show.
#show T : output(T,B), conjunction(B).

% avoid warnings
atom_tuple(0,0) :- #false.
conjunction(0) :- #false.
literal_tuple(0) :- #false.
literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0,0) :- #false.
rule(0,0) :- #false.
"""

META_REDUCT_MODELS = """
atom( A ) :- atom_tuple(_,A).
atom(|L|) :-          literal_tuple(_,L).
atom(|L|) :- weighted_literal_tuple(_,L).

{hold(A)} :- atom(A), true(A).
:- not hold(A), true(A).

conjunction(B) :- literal_tuple(B),
        hold(L) : literal_tuple(B, L), L > 0;
    not true(L) : literal_tuple(B,-L), L > 0.

body(normal(B)) :- rule(_,normal(B)), conjunction(B).
body(sum(B,G))  :- rule(_,sum(B,G)),
    #sum { W,L :     hold(L), weighted_literal_tuple(B, L,W), L > 0 ;
           W,L : not true(L), weighted_literal_tuple(B,-L,W), L > 0 } >= G.

  hold(A) : atom_tuple(H,A)   :- rule(disjunction(H),B), body(B).
{ hold(A) : atom_tuple(H,A) } :- rule(     choice(H),B), body(B).

#show.
#show T : output(T,B), conjunction(B).

% avoid warnings
atom_tuple(0,0) :- #false.
conjunction(0) :- #false.
literal_tuple(0) :- #false.
literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0) :- #false.
weighted_literal_tuple(0,0,0) :- #false.
rule(0,0) :- #false.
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