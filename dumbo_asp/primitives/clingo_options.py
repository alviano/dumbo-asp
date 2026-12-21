"""Suggestions of clingo options for the search: `__clingo_option__("--opt-strategy", "usc", Weight, Priority)`.

Only options that do not change the answer sets can be suggested (`SEARCH_OPTIONS`): the configuration, the
heuristic, the optimization strategy, restarts, deletion, preprocessing, parallel search, ... The options that
change what tests see have settings of their own (`__const__`, `__project__`, `__preferred__`), and those of the
theories go in `__theory__`.

Templates and programs suggest options with a weight (default 1) at a priority (default 0), as `#heuristic` and
weak constraints. Suggestions are inherited by the templates and programs applying a template, and the values of an
option are compared as weak constraints are: at the highest priority first, by the largest weight of a suggestion of
the value at that priority (the largest, not the sum: a template applied many times, or by several templates, does
not count more). The best value is chosen; if two values are equally good, the option is left to clingo's default,
and the conflict is reported (by lint, and as a comment by `dumbo-asp expand`). A program overrides the suggestions
of its templates by suggesting at a higher priority.
"""
import re
from collections.abc import Iterable

import clingo

CONFIGURATIONS = ("auto", "frumpy", "jumpy", "tweety", "handy", "crafty", "trendy", "many")
"""The values of `--configuration` (a configuration file is not allowed)."""

SEARCH_OPTIONS = frozenset({
    "configuration", "heuristic", "opt-strategy", "opt-usc-shrink", "opt-heuristic", "restarts", "counter-restarts",
    "block-restarts", "shuffle", "deletion", "del-grow", "del-cfl", "del-init", "del-estimate", "del-max", "del-glue",
    "del-on-restart", "sat-prepro", "lookahead", "sign-def", "sign-def-disj", "save-progress", "rand-freq", "seed",
    "init-watches", "score-res", "strengthen", "otfs", "update-lbd", "contraction", "loops", "reverse-arcs",
    "learn-explicit", "trans-ext", "eq", "eq-dfs", "backprop", "parallel-mode", "share", "distribute", "integrate",
    "global-restarts", "reset-restarts", "local-restarts", "restart-on-model", "init-moms", "sign-fix", "berk-huang",
    "vsids-acids", "vsids-progress", "nant", "rand-prob", "no-lookback", "update-act", "acyc-prop", "forget-on-step",
    "update-mode",
})
"""The clingo options that can be suggested: they affect the search, not the answer sets. (`--dom-mod` is not among
them: it changes the preferred answer sets of `__preferred__`.)"""

NEGATABLE = frozenset({
    "backprop", "restart-on-model", "init-moms", "sign-fix", "berk-huang", "vsids-acids", "nant", "local-restarts",
})
"""The flags that can be switched off, as `--no-init-moms`: suggested as `__clingo_option__("--no-init-moms")`, or
with the value `"no"`; both are the value `no` of the option, in conflict with the flag."""

Suggestion = tuple[str, str, int, int]
"""A suggestion: option (without `--`), value (empty for a flag), weight and priority."""


def suggestion(name: str, value: str = "", weight: int = 1, priority: int = 0) -> Suggestion:
    """The suggestion of the option `name` (as `--opt-strategy`) with `value` (empty for a flag); raise ValueError if
    it is malformed, or not allowed."""
    if re.fullmatch(r"--[a-z][a-z-]*", name) is None:
        raise ValueError(f"malformed clingo option {name}: expected a name as --opt-strategy (the value is the next "
                         f"argument, as in __clingo_option__(\"--opt-strategy\", \"usc\"))")
    # each part of a value is a word or a number: no file names or paths (as --configuration=<file>), also if
    # clingo gives such a meaning to the values of an option in the future
    if value and re.fullmatch(r"([A-Za-z]+|[+-]?[0-9]+(\.[0-9]+)?)(,([A-Za-z]+|[+-]?[0-9]+(\.[0-9]+)?))*", value) is None:
        raise ValueError(f"malformed value of the clingo option {name}: {value} (each part, separated by commas, "
                         f"must be a word or a number)")
    option = name[2:]
    if option.startswith("no-") and option[3:] in NEGATABLE:
        if value:
            raise ValueError(f"{name} takes no value")
        option, value = option[3:], "no"
    text = as_argument(option, value)
    if option not in SEARCH_OPTIONS:
        raise ValueError(f"the clingo option --{option} cannot be suggested: only options of the search, as "
                         f"--configuration, --heuristic or --opt-strategy (see clingo_options.SEARCH_OPTIONS)")
    if option == "configuration" and value not in CONFIGURATIONS:
        raise ValueError(f"--configuration expects one of {', '.join(CONFIGURATIONS)}: {text}")
    if weight < 0:
        raise ValueError(f"the weight of a clingo option must be non-negative: {weight}")
    try:  # clingo checks the value
        clingo.Control([text])
    except RuntimeError as error:
        raise ValueError(f"clingo does not accept {text}: {error}") from None
    return option, value, weight, priority


def as_argument(option: str, value: str) -> str:
    """The command-line argument of the option."""
    if option in NEGATABLE and value == "no":
        return f"--no-{option}"
    return f"--{option}={value}" if value else f"--{option}"


def resolve(suggestions: Iterable[Suggestion]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The chosen options (as command-line arguments, sorted), and the conflicts (one message for each option left to
    clingo's default because two values are equally good)."""
    strengths: dict[str, dict[str, dict[int, int]]] = {}
    for option, value, weight, priority in suggestions:
        levels = strengths.setdefault(option, {}).setdefault(value, {})
        levels[priority] = max(levels.get(priority, 0), weight)
    chosen, conflicts = [], []
    for option, values in sorted(strengths.items()):
        priorities = sorted({priority for levels in values.values() for priority in levels}, reverse=True)
        # as weak constraints: the largest weight at the highest priority, then at the next one, ...
        scores = {value: tuple(levels.get(priority, 0) for priority in priorities) for value, levels in values.items()}
        best = max(scores.values())
        winners = sorted(value for value, score in scores.items() if score == best)
        if len(winners) == 1:
            chosen.append(as_argument(option, winners[0]))
        else:
            conflicts.append(f"--{option}: {', '.join(as_argument(option, value) for value in winners)} are equally "
                             f"suggested")
    return tuple(chosen), tuple(conflicts)
