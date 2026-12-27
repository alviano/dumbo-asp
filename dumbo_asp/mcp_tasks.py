"""What the MCP server (`mcp_server`) does with a program: each task runs in a process of its own (`run_task`), which
is stopped if it takes too long, as programs come from a language model. Programs cannot read files."""
import json
import os
import re
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from typing import Any, Final

GRACE: Final = 10  # seconds given to a task, in addition to its time limit, before it is stopped
MAX_OUTPUT: Final = 20_000
FAILED: Final = 3  # status of a task that printed what is wrong: 1 is that of Python, if it crashes


class TaskError(ValueError):
    """What is wrong with the program: a message for who wrote it."""


def shortened(text: str, length: int = MAX_OUTPUT) -> str:
    return text if len(text) <= length else f"{text[:length]}… [{len(text) - length} more characters]"


def run_task(name: str, *, time_limit: int, **arguments: Any) -> str:
    """The result of a task, run in another process; `TaskError` if it fails or takes too long."""
    process = subprocess.Popen(
        # -P: modules are not imported from the current directory, which is the one of the assistant
        [sys.executable, "-P", "-m", "dumbo_asp.mcp_tasks", name],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
        start_new_session=True,
    )
    try:
        out, err = process.communicate(json.dumps({"time_limit": time_limit, **arguments}), timeout=time_limit + GRACE)
    except subprocess.TimeoutExpired:
        raise TaskError(f"Stopped: it did not end in {time_limit} seconds. Grounding may be too large: try a smaller "
                        f"instance") from None
    finally:
        _stop(process)
    if process.returncode == FAILED:
        raise TaskError(out.strip())
    if process.returncode != 0:
        raise TaskError(f"The task ended with status {process.returncode}. {err.strip()[-2000:]}")
    return shortened(out.strip())


def _stop(process: subprocess.Popen) -> None:
    """Stop the process, if it is running, and those it started (tests run in workers)."""
    if hasattr(os, "killpg"):
        try:
            os.killpg(process.pid, signal.SIGKILL)  # the group outlives its first process, if others are running
        except (ProcessLookupError, PermissionError):
            pass
    elif process.poll() is None:
        process.kill()
    process.communicate()


def _parse(program: str):
    """The program, refused if it reads files (`#include` is resolved while parsing)."""
    from dumbo_asp.primitives.programs import SymbolicProgram
    if found := re.search(r"#\s*include\b|__input_file__", program):
        raise TaskError(f"{found.group()} is not available here: write the rules and the facts in the program")
    return SymbolicProgram.parse(program)


def _expand(program: str):
    from dumbo_asp.primitives.templates import Template
    return Template.expand(_parse(program), prefix="t")


def expand(program: str, time_limit: int) -> str:
    expansion = _expand(program)
    header = expansion.header()
    return (f"{header}\n" if header else "") + str(expansion.program)


def test(program: str, time_limit: int) -> str:
    from dumbo_asp.primitives.templates import Template
    outcomes = Template.test_program(_parse(program), timeout=time_limit)
    if not outcomes:
        return "There are no tests: add __test__. ... __end_test__. blocks, with expectations as __expect_true__(atom)."
    failed = sum(not outcome.passed for outcome in outcomes)
    return '\n'.join(str(outcome) for outcome in outcomes) + f"\n{len(outcomes) - failed} passed, {failed} failed"


def solve(program: str, time_limit: int, models: int = 1) -> str:
    import clingo
    expansion = _expand(program)
    if expansion.theories:
        raise TaskError(f"The program needs the theory {', '.join(expansion.theories)}: here it can only be tested, with "
                        f"test_program")
    if "#script" in str(expansion.program):
        raise TaskError("Programs with scripts can only be tested, with test_program (and only harmless scripts)")
    messages: list[str] = []
    control = clingo.Control([f"--models={models}", *expansion.clingo_options],
                             logger=lambda _code, message: messages.append(message))
    end = time.monotonic() + time_limit
    found: list[tuple[str, tuple[int, ...], bool]] = []
    optimize = False
    try:
        control.add("base", [], str(expansion.program))
        control.ground([("base", [])])
        optimize = any(True for _ in _minimized(expansion.program))
        if optimize:  # all the models that improve the cost, up to the best ones
            control.configuration.solve.models = 0  # type: ignore[union-attr]
            control.configuration.solve.opt_mode = "optN" if models != 1 else "opt"  # type: ignore[union-attr]
        with control.solve(yield_=True, async_=True) as handle:
            while True:
                handle.resume()
                if not handle.wait(max(0.0, end - time.monotonic())):
                    handle.cancel()
                    break
                model = handle.model()
                if model is None:
                    break
                found.append((' '.join(f"{symbol}." for symbol in sorted(model.symbols(shown=True))),
                              tuple(model.cost), model.optimality_proven))
                if optimize and models and sum(proven for *_, proven in found) >= models:
                    break
                if len(found) > 1000:
                    del found[0]
            result = handle.get()
    except RuntimeError as error:
        raise TaskError('\n'.join([*messages, str(error)])) from None
    warnings = "\n\nWarnings:\n" + '\n'.join(messages) if messages else ""
    if result.unsatisfiable:
        return f"No answer sets: the program is incoherent.{warnings}"
    timed_out = result.interrupted and time.monotonic() >= end
    if not found:
        return f"Unknown: no answer set found in {time_limit} seconds.{warnings}"
    if optimize:
        best = [answer for answer in found if answer[2]] or found[-1:]
        proven = best[0][2] or bool(result.exhausted)
        header = f"{'Optimal' if proven else 'Best found, not proven optimal,'} cost: {' '.join(map(str, best[0][1]))}"
    else:
        best = found
        header = f"{len(found)} answer set{'s' if len(found) != 1 else ''}" + (" (all of them)" if result.exhausted else
                                                                               " (there may be others)")
    if timed_out:
        header += f"; stopped after {time_limit} seconds"
    return shortened(header + ":\n" + '\n§\n'.join(atoms or "(no atoms)" for atoms, *_ in best)) + warnings


def _minimized(program):
    """The statements that give a cost."""
    return (statement for statement in program if statement.ast_type.name == "Minimize")


def explain(program: str, time_limit: int, atoms: str, answer_set: str = "") -> str:
    import clingo

    from dumbo_asp.primitives.models import Model
    from dumbo_asp.primitives.programs import SymbolicProgram
    from dumbo_asp.queries import enumerate_models, explanation_graph
    the_program = SymbolicProgram.of(rule for rule in _expand(program).program if rule.is_rule)
    if answer_set.strip():
        true = Model.of_program(_parse(answer_set))
        if not _is_answer_set(str(the_program), {str(atom) for atom in true}):
            raise TaskError("This is not an answer set of the program: give all its true atoms, as facts")
    else:
        answer_sets = enumerate_models(the_program, up_to=1)
        if not answer_sets:
            raise TaskError("The program has no answer sets: use why_incoherent")
        true = answer_sets[0]
    query = Model.of_program(_parse(atoms))
    graph = explanation_graph(the_program, true, (), query)
    nodes: dict[str, tuple[str, Any]] = {}
    links: dict[str, list[str]] = {}
    for atom in graph:
        first, second, third = clingo.parse_term(str(atom)).arguments
        name = first.string if first.type == clingo.SymbolType.String else str(first)
        if atom.predicate_name == "node":
            nodes[name] = (str(second), third.arguments)
        else:
            to = second.string if second.type == clingo.SymbolType.String else str(second)
            links.setdefault(name, []).append(to)
    nodes.pop("None", None)
    lines = []
    for name, (value, (why, *rule)) in nodes.items():
        reason = _REASONS.get(why.name, why.name.replace('_', ' '))
        text = re.sub(r"\s*(:-|;)\s*__pus__\([^()]*\)", "", rule[0].string) if rule else ""
        because = sorted({to for to in links.get(name, []) if to != "None"})
        lines.append(f"- {name} is {value}: {reason}{' ' + text if text else ''}" +
                     (f" (because of {', '.join(because)})" if because else ""))
    return f"In the answer set {{{', '.join(sorted(map(str, true)))}}}:\n" + '\n'.join(sorted(lines))


def _is_answer_set(program: str, atoms: set[str]) -> bool:
    control = _grounded(program)
    known = {str(atom.symbol): atom.literal for atom in control.symbolic_atoms}
    return atoms <= known.keys() and bool(control.solve(
        assumptions=[literal if atom in atoms else -literal for atom, literal in known.items()]).satisfiable)


def _grounded(program: str):
    import clingo
    control = clingo.Control(logger=lambda _code, _message: None)
    control.add("base", [], program)
    control.ground([("base", [])])
    return control


_REASONS: Final = {
    "assumption": "assumed, as it is so in the answer set",
    "support": "derived by",
    "lack_of_support": "no rule can derive it",
    "last_support": "needed by the last rule that can derive another atom:",
}


def why_incoherent(program: str, time_limit: int) -> str:
    """The other rules are kept: without a choice rule, a constraint that needs its atoms would be blamed."""
    end = time.monotonic() + time_limit
    statements = list(_expand(program).program)
    constraints = [statement for statement in statements if statement.is_rule and statement.is_constraint]
    others = '\n'.join(str(statement) for statement in statements if statement not in constraints and
                       statement.ast_type.name not in ("ShowSignature", "ShowTerm", "Minimize"))

    def coherent(selected: list) -> bool | None:
        control = _grounded('\n'.join([others, *map(str, selected)]))
        with control.solve(async_=True) as handle:
            if not handle.wait(max(0.0, end - time.monotonic())):
                handle.cancel()
                return None
            return handle.get().satisfiable

    result = coherent(constraints)
    if result is None:
        return f"Unknown: it is not known if the program has answer sets, after {time_limit} seconds."
    if result:
        return "The program has answer sets."
    if coherent([]) is False:
        return ("The program has no answer sets also without its constraints: look for bounds of choice rules that cannot "
                "be satisfied, and for atoms that depend on their own negation (as a :- not a).")
    index = 0
    minimal = True
    while index < len(constraints):
        result = coherent(constraints[:index] + constraints[index + 1:])
        minimal = minimal and result is not None
        if result is False:
            del constraints[index]
        else:
            index += 1
    return ("With the other rules of the program, these constraints cannot be satisfied" +
            (" together, and without any of them they can" if minimal and len(constraints) > 1 else "") +
            ("" if minimal else " (maybe not all are needed: the time ended)") + ":\n" + '\n'.join(map(str, constraints)))


TASKS: Final[dict[str, Callable[..., str]]] = {
    "expand": expand, "test": test, "solve": solve, "explain": explain, "why_incoherent": why_incoherent,
}


def main() -> int:
    sys.stdin.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    arguments = json.load(sys.stdin)
    try:
        print(TASKS[sys.argv[1]](**arguments))
    except (ValueError, RuntimeError, TypeError, KeyError) as error:  # of the program, or of a library that reads it
        print(str(error) or type(error).__name__)
        return FAILED
    return 0


if __name__ == "__main__":
    sys.exit(main())
