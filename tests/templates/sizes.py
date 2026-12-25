"""How large an input each core template takes: `python -m tests.templates.sizes [NAME...]`, from the root of the repo.

For each template, inputs of growing size (number of elements; for grids, of cells) are generated, the program is
grounded and solved with the clingo options the template suggests, up to its first answer set (the optimum, if it has
weak constraints), and the sizes stop at the first over the limits. `test_sizes.py` checks, on one small size, that
the ground programs do not grow with respect to `sizes.json`.

Predicates that are usually guessed (`selected/1`, the cells of a region, ...) are guessed here too: a template can be
fast on facts and slow on a guess.
"""
import argparse
import json
import random
import re
import resource
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from math import isqrt
from pathlib import Path

from dumbo_asp.primitives.programs import SymbolicProgram
from dumbo_asp.primitives.templates import Template

SIZES = (10, 25, 50, 100, 200, 400, 1000, 2000, 4000)
SECONDS = 10
MEMORY = 4 << 30
RECORD = Path(__file__).with_name("sizes.json")

# not measured: one per arity, and what takes no input of interest or needs another solver
SKIPPED = re.compile(r"arity \d|argument \d|guaranteed|@dumbo/(init|debug|fail if|dl |csp |lpx |incremental )")


def atoms(name: str, tuples) -> str:
    return " ".join(f"{name}({','.join(map(str, t if isinstance(t, tuple) else (t,)))})." for t in tuples)


def ring(n: int, *, both: bool = True) -> list[tuple[int, int]]:
    """A ring of the even number n of nodes, and n/2 chords between nodes of different parity: a sparse graph that is
    connected and bipartite, with a hamiltonian cycle and a perfect matching."""
    n += n % 2
    edges = {(i, i % n + 1) for i in range(1, n + 1)}
    for _ in range(n // 2):
        a, b = random.randrange(1, n + 1, 2), random.randrange(2, n + 1, 2)
        if (a, b) not in edges and (b, a) not in edges:
            edges.add((a, b))
    return sorted(edges | {(b, a) for a, b in edges}) if both else sorted(edges)


def tree(n: int) -> list[tuple[int, int]]:
    return [(random.randint(max(1, i - 10), i - 1), i) for i in range(2, n + 1)]


def dag(n: int) -> list[tuple[int, int]]:
    return sorted({(a, b) for b in range(2, n + 1) for a in random.choices(range(max(1, b - 10), b), k=2)})


def grid(n: int, name: str = "grid") -> str:
    return f"{name}(1..{isqrt(n)},1..{isqrt(n)})."


def groups(n: int) -> int:
    """The number of groups: of 5 elements each."""
    return max(1, n // 5)


def steps(n: int) -> int:
    """The last time step: the elements are half actions and half fluents, on few steps."""
    return min(n, 20)


# the input predicates, by signature; those of a template (below) come first
INPUTS = {
    "node/1": lambda n: f"node(1..{n + n % 2}).",
    "element/1": lambda n: f"element(1..{n}).",
    "link/2": lambda n: atoms("link", ring(n)),
    "link/3": lambda n: atoms("link", [(a, b, random.randint(1, 20)) for a, b in ring(n)]),
    "relation/2": lambda n: atoms("relation", ring(n, both=False)),
    "start/1": lambda n: "start(1).",
    "root/1": lambda n: "root(1).",
    "source/1": lambda n: "source(1).",
    "target/1": lambda n: f"target({n // 2}).",
    "color/1": lambda n: "color(1..3).",
    "selected/1": lambda n: f"{{ selected(1..{n + n % 2}) }}.",
    "set/1": lambda n: f"set(1..{groups(n)}).",
    "in_set/2": lambda n: atoms("in_set", sorted({(random.randint(1, n), s) for s in range(1, groups(n) + 1)
                                                  for _ in range(5)} | {(e, (e - 1) % groups(n) + 1)
                                                                        for e in range(1, n + 1)})),
    "group/1": lambda n: f"group(1..{groups(n)}).",
    "in_group/2": lambda n: atoms("in_group", [(e, (e - 1) % groups(n) + 1) for e in range(1, n + 1)]),
    "quota/2": lambda n: f"quota(1..{groups(n)},2).",
    "capacity/2": lambda n: f"capacity(1..{groups(n)},100).",
    "weight/2": lambda n: atoms("weight", [(e, random.randint(1, 20)) for e in range(1, n + 1)]),
    "value/2": lambda n: atoms("value", [(e, random.randint(1, 20)) for e in range(1, n + 1)]),
    "domain/1": lambda n: f"domain(1..{n}).",
    "codomain/1": lambda n: "codomain(1..5).",
    "left/1": lambda n: f"left(1..{n}).",
    "right/1": lambda n: f"right(1..{n}).",
    "grid/2": grid,
    "cell/2": lambda n: f"{{ cell(1..{isqrt(n)},1..{isqrt(n)}) }}. :- not cell(_,_).",
    "value/1": lambda n: "value(1..5).",
    "task/1": lambda n: f"task(1..{n}).",
    "duration/2": lambda n: atoms("duration", [(t, random.randint(1, 5)) for t in range(1, n + 1)]),
    "start/2": lambda n: f"{{ start(T,0..{3 * n}) }} = 1 :- T = 1..{n}.",
    "uses/2": lambda n: atoms("uses", [(t, (t - 1) % groups(n) + 1) for t in range(1, n + 1)]),
    "time/1": lambda n: f"time(0..{steps(n)}).",
    "action/1": lambda n: f"action(1..{n // 2}).",
    "occurs/2": lambda n: f"{{ occurs(1..{n // 2},T) }} = 1 :- T = 0..{steps(n) - 1}.",
    "holds/2": lambda n: f"{{ holds(1..{n // 2},0..{steps(n)}) }}.",
    "goal/1": lambda n: "goal(1..3).",
    "always/1": lambda n: f"always(1..{n // 2}).",
    "never/1": lambda n: f"never(1..{n // 2}).",
    "eventually/1": lambda n: f"eventually(1..{n // 2}).",
    # action A makes fluent A true and fluent A+1 false, and needs fluent A-1
    "adds/2": lambda n: f"adds(A,A) :- A = 1..{n // 2}.",
    "precondition/2": lambda n: f"precondition(A,A-1) :- A = 2..{n // 2}.",
    "before/2": lambda n: atoms("before", dag(n)),
}

# inputs of a template: those that differ from the above, and the optional ones worth giving
OWN = {
    "acyclic graph": lambda n: f"{{ link(X,Y) : l(X,Y) }}. {atoms('l', ring(n))}",
    "undirected forest": lambda n: f"{{ edge(X,Y) : l(X,Y) }}. {atoms('l', ring(n, both=False))}",
    "tree centroids": lambda n: f"node(1..{n}). {atoms('link', tree(n))}",
    "topological levels": lambda n: f"node(1..{n}). {atoms('link', dag(n))}",
    "transitive reduction": lambda n: atoms("relation", dag(n)),
    "relation is a function": lambda n: f"domain(1..{n}). {{ relation(1..{n},1..5) }}.",
    "relation is injective": lambda n: f"{{ relation(X,1..{n}) }} = 1 :- X = 1..{n}.",
    "relation is surjective": lambda n: f"codomain(1..5). {{ relation(X,1..5) }} = 1 :- X = 1..{n}.",
    "relation is a partial order": lambda n: f"element(1..{n}). relation(X,Y) :- X = 1..{n}, Y = X..{n}.",
    "relation is a total order": lambda n: f"element(1..{n}). relation(X,Y) :- X = 1..{n}, Y = X..{n}.",
    "guess one-to-one assignment": lambda n: f"left(1..{n}). right(1..{n}). allowed(X,(X+D-1)\\{n}+1) :- "
                                             f"X = 1..{n}, D = 0..4.",
    "range from bound": lambda n: f"bound({n}).",
    "default value": lambda n: "default(0).",
    "order-encoded integer guess": lambda n: f"range(1..{n},1,20).",
    "unique start node": lambda n: f"node(1..{n}). next(X,X+1) :- X = 1..{n - 1}.",
    "connected graph": lambda n: f"node(1..{n + n % 2}). {{ link(X,Y) : l(X,Y) }}. {atoms('l', ring(n))}",
    "connected undirected graph": lambda n: f"node(1..{n + n % 2}). {{ link(X,Y) : l(X,Y) }}. "
                                            f"{atoms('l', ring(n, both=False))}",
    "all simple directed paths of given length": lambda n: f"length(5). {INPUTS['node/1'](n)} {INPUTS['link/2'](n)}",
    "eulerian path": lambda n: f"closed. {atoms('link', [(i, i % n + 1) for i in range(1, n + 1)])}",
    "path positions": lambda n: f"start(1). path(X,X+1) :- X = 1..{n - 1}.",
    "guess connected subset": lambda n: f"{INPUTS['node/1'](n)} {INPUTS['link/2'](n)} terminal(1). terminal({n // 2}).",
    "subgraph isomorphism": lambda n: f"pattern_node(1..4). pattern_link(X,X+1) :- X = 1..3. {INPUTS['node/1'](n)} "
                                      f"{INPUTS['link/2'](n)}",
    "degree-constrained subgraph": lambda n: f"degree_bounds(1..{n + n % 2},1,2). {INPUTS['link/2'](n)}",
    "connected per group": lambda n: f"{INPUTS['link/2'](n)} {{ in_group(X,1..2) }} = 1 :- X = 1..{n + n % 2}.",
    "routing tree to targets": lambda n: f"root(1). target({n // 2}). target({n}). {INPUTS['link/2'](n)}",
    "reachable nodes per scenario": lambda n: f"start(1..{groups(n)},1). blocked(S,S+1) :- S = 1..{groups(n)}. "
                                              f"{INPUTS['link/2'](n)}",
    "edge crossings between layers": lambda n: f"in_layer(1..{n // 2},1). in_layer({n // 2 + 1}..{n},2). "
                                               f"position(X,X) :- X = 1..{n // 2}. position(X,X-{n // 2}) :- "
                                               f"X = {n // 2 + 1}..{n}. " +
                                               atoms("link", sorted({(random.randint(1, n // 2),
                                                                      random.randint(n // 2 + 1, n))
                                                                     for _ in range(n)})),
    "stable matching": lambda n: atoms("left_pref", [(a, b, random.randint(1, 100)) for a in range(1, n // 2 + 1)
                                                     for b in range(1, n // 2 + 1)]) +
                                 atoms("right_pref", [(a, b, random.randint(1, 100)) for a in range(1, n // 2 + 1)
                                                      for b in range(1, n // 2 + 1)]),
    "generate grid": lambda n: f"rows({isqrt(n)}). cols({isqrt(n)}).",
    "guess grid values": lambda n: f"{grid(n)} value(1..5).",
    "enforce clues in assign": lambda n: f"{{ assign((1..{isqrt(n)},C),1..5) }} = {isqrt(n)} :- C = 1..{isqrt(n)}. "
                                         f"clue((1..{isqrt(n)},1),1).",
    "transpose grid": lambda n: f"assign((R,C),R+C) :- R = 1..{isqrt(n)}, C = 1..{isqrt(n)}.",
    "cells between in line": lambda n: f"pair((R,C),(R,D)) :- R = 1..{isqrt(n)}, C = 1..{isqrt(n)}, "
                                       f"D = C+1..{isqrt(n)}.",
    "runs in line": lambda n: f"{{ on(1..{isqrt(n)},1..{isqrt(n)}) }}.",
    "grid moves by offsets": lambda n: f"{grid(n)} offset(1,2). offset(2,1). offset(-1,2). offset(-2,1).",
    "cells enclosed in grid": lambda n: f"{grid(n)} {{ barrier(R,C) : grid(R,C) }}.",
    "neighbor count in grid": lambda n: f"{grid(n)} {{ on(R,C) : grid(R,C) }}.",
    "line of sight in grid": lambda n: f"{grid(n)} {{ blocker(R,C) : grid(R,C) }}.",
    "sliding moves in grid": lambda n: f"{grid(n)} {{ blocker(R,C) : grid(R,C) }}.",
    "single loop in grid": lambda n: grid(n, "cell"),
    "visible count along line": lambda n: f"{{ value(L,P,1..{isqrt(n)}) }} = 1 :- L = 1..{isqrt(n)}, "
                                          f"P = 1..{isqrt(n)}.",
    "polyomino placement": lambda n: f"{grid(n)} shape(a,0,0..2). shape(b,0,0). shape(b,1,0..1).",
    "guess start times": lambda n: f"task(1..{n}). time(0..{n}).",
    "resource usage over time": lambda n: f"time(0..{3 * n}). {INPUTS['start/2'](n)} {INPUTS['duration/2'](n)} "
                                          f"demand(1..{n},r,2).",
    "task lateness": lambda n: f"{INPUTS['start/2'](n)} {INPUTS['duration/2'](n)} due(1..{n},{n}).",
    "tasks end by the horizon": lambda n: f"time(0..{4 * n}). {INPUTS['start/2'](n)} {INPUTS['duration/2'](n)}",
    "time windows": lambda n: f"{INPUTS['start/2'](n)} {INPUTS['duration/2'](n)} release(1..{n},2). "
                              f"deadline(1..{n},{3 * n}).",
    "inertia": lambda n: f"{INPUTS['time/1'](n)} init(1..{n // 4}). {{ initiated(1..{n // 2},1..{steps(n)}) }}. "
                         f"{{ terminated(F,T) : not initiated(F,T) }} :- F = 1..{n // 2}, T = 1..{steps(n)}.",
    "action effects": lambda n: f"{INPUTS['occurs/2'](n)} {INPUTS['adds/2'](n)} deletes(A,A+1) :- A = 1..{n // 2}.",
    "parallel actions": lambda n: f"{INPUTS['time/1'](n)} {INPUTS['action/1'](n)} mutex(A,A+1) :- A = 1..{n // 2 - 1}.",
    "earliest goal time": lambda n: f"{INPUTS['time/1'](n)} goal(1). {{ holds(1,0..{steps(n)}) }}. "
                                    f":- not holds(1,_).",
    "STRIPS state transition": lambda n: f"{INPUTS['time/1'](n)} init(0). {INPUTS['adds/2'](n)} "
                                         f"{{ occurs(1..{n // 2},T) }} 1 :- T = 1..{steps(n)}. "
                                         f"precondition(A,A-1) :- A = 1..{n // 2}.",
    "inertia of multi-valued fluents": lambda n: f"{INPUTS['time/1'](n)} init(1..{n // 2},1). "
                                                 f"{{ assigned(F,1..5,T) }} 1 :- F = 1..{n // 2}, "
                                                 f"T = 1..{steps(n)}.",
    "multi-valued action effects": lambda n: f"{INPUTS['occurs/2'](n)} sets(A,A,1..5) :- A = 1..{n // 2}.",
    "no repeated state": lambda n: f"{INPUTS['time/1'](n)} {{ value(F,1..5,T) }} = 1 :- F = 1..{n // 2}, "
                                   f"T = 0..{steps(n)}.",
    "value precedence": lambda n: f"value(1..5). element(1..{n}). {{ assign(E,1..5) }} = 1 :- E = 1..{n}.",
    "ordered interchangeable groups": lambda n: f"group(1..5). {{ in_group(E,1..5) }} = 1 :- E = 1..{n}.",
    "guess partition": lambda n: f"element(1..{n}). max_groups(5).",
    "lexicographically ordered rows": lambda n: f"row(1..{isqrt(n)}). position(1..{isqrt(n)}). "
                                                f"{{ value(R,P,0..1) }} = 1 :- R = 1..{isqrt(n)}, P = 1..{isqrt(n)}.",
    "minimize the maximum": lambda n: f"{{ value(E,1..10) }} = 1 :- E = 1..{n}.",
    "minimize selected": lambda n: f"{{ selected(1..{n}) }}. :- link(X,Y), not selected(X), not selected(Y). "
                                   f"{INPUTS['link/2'](n)}",
    "maximize selected": lambda n: f"{{ selected(1..{n}) }}. :- link(X,Y), selected(X), selected(Y). "
                                   f"{INPUTS['link/2'](n)}",
    "minimize plan length": lambda n: f"{{ occurs(1..{n // 2},T) }} 1 :- T = 1..{steps(n)}. :- not occurs(1,_).",
    "minimize chosen option cost": lambda n: atoms("option", [(g, o, random.randint(1, 20))
                                                              for g in range(1, groups(n) + 1) for o in range(5)]),
    "knapsack": lambda n: f"{INPUTS['weight/2'](n)} {INPUTS['value/2'](n)} capacity({3 * n}).",
    "bin packing": lambda n: f"{atoms('size', [(i, random.randint(1, 10)) for i in range(1, n + 1)])} "
                             f"bin(1..{n // 2}). capacity(20).",
    "satisfy clauses": lambda n: atoms("positive", sorted({(c, random.randint(1, n)) for c in range(1, 3 * n)
                                                           for _ in range(2)})) +
                                 atoms("negative", [(c, random.randint(1, n)) for c in range(1, 3 * n)]),
    "qualitative constraint network": lambda n: f"entity(1..{n}). base((lt;eq;gt)). converse(lt,gt). converse(gt,lt). "
                                                f"converse(eq,eq). composition(eq,R,R) :- base(R). "
                                                f"composition(R,eq,R) :- base(R). composition(lt,lt,lt). "
                                                f"composition(gt,gt,gt). composition(lt,gt,R) :- base(R). "
                                                f"composition(gt,lt,R) :- base(R).",
    "subset sum": lambda n: f"{INPUTS['value/2'](n)} target({n}).",
    "guess subset": lambda n: f"element(1..{n}). min_size({n // 4}). max_size({n // 2}).",
    "all different per group": lambda n: f"{INPUTS['in_group/2'](n)} {{ assign(E,1..8) }} = 1 :- E = 1..{n}.",
    "all equal per group": lambda n: f"{INPUTS['in_group/2'](n)} {{ assign(E,1..8) }} = 1 :- E = 1..{n}.",
    "sum per group equals target": lambda n: f"{INPUTS['in_group/2'](n)} {{ assign(E,1..8) }} = 1 :- E = 1..{n}. "
                                             f"target(1..{groups(n)},20).",
    # sets that cover the elements, and a partition of them among others
    "exact cover": lambda n: f"element(1..{n}). in_set(E,(E-1)/5) :- E = 1..{n}. in_set(E,s(E/3)) :- E = 1..{n}. "
                             f"{{ selected(S) }} :- in_set(_,S).",
    "set packing": lambda n: f"{INPUTS['in_set/2'](n)} {{ selected(1..{groups(n)}) }}.",
    "set cover": lambda n: f"element(1..{n}). {INPUTS['in_set/2'](n)} {{ selected(1..{groups(n)}) }}.",
    "at most k in sliding window": lambda n: f"{{ on(1,1..{n}) }}. window(5). max_in_window(2).",
    "value changes along sequence": lambda n: f"{{ value(1,P,1..5) }} = 1 :- P = 1..{n}.",
    "running total along sequence": lambda n: f"stage(1..{n}). {{ value(1,P,0..3) }} = 1 :- P = 1..{n}.",
    "guess increasing mapping": lambda n: f"source(1..{n}). target(1..{2 * n}).",
    "precedences in positions": lambda n: f"{INPUTS['before/2'](n)} {{ position(E,1..{n}) }} = 1 :- E = 1..{n}.",
    **{name: lambda n: f"size({isqrt(n)}). value(1..{isqrt(n)})." for name in ("Latin Square", "Diagonal Latin Square")},
    "Sudoku": lambda n: f"size({isqrt(isqrt(n)) ** 2}). value(1..{isqrt(isqrt(n)) ** 2}).",
    **{name: lambda n: f"size({isqrt(n) | 1}). value(1..{isqrt(n) | 1}). value'(1..{isqrt(n) | 1})."
       for name in ("Graeco-Latin squares", "Diagonal Graeco-Latin squares")},
}


def names() -> list[str]:
    # only those of the package: programs can register other templates
    return [name for name in Template.core_template_names()
            if name.startswith("@dumbo/") and not SKIPPED.search(name)]


def program(name: str, n: int) -> tuple[str, tuple[str, ...]]:
    """The expanded application of the template to an input of size n, and the clingo options it suggests."""
    random.seed(n)
    template = Template.core_template(name)
    own = OWN.get(name.removeprefix("@dumbo/"))
    facts = own(n) if own else "\n".join(
        INPUTS[str(predicate)](n) for predicate in template.metadata.inputs
        if not predicate.optional)
    rules, options = expanded(name)
    return f"{facts}\n{rules}\n#show.\n", options


@cache
def expanded(name: str) -> tuple[str, tuple[str, ...]]:
    expansion = Template.expand(SymbolicProgram.parse(f'__apply_template__("{name}").'), prefix="t")
    return str(expansion.program), expansion.clingo_options


def clingo_run(text: str, *options: str, seconds: float) -> tuple[bytes | None, float]:
    """The output of clingo, or None over the limits, and the seconds it took."""
    start = time.monotonic()
    try:
        done = subprocess.run([sys.executable, "-m", "clingo", "--warn=none", *options], input=text.encode(),
                              capture_output=True, timeout=seconds,
                              preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY)))
    except subprocess.TimeoutExpired:
        return None, seconds
    if b"error" in done.stderr.lower() or b"bad_alloc" in done.stderr:
        if b"syntax" in done.stderr or b"unsafe" in done.stderr:
            raise ValueError(done.stderr.decode()[:500])
        return None, time.monotonic() - start
    return done.stdout, time.monotonic() - start


def ground_rules(name: str, n: int, *, seconds: float = SECONDS) -> int | None:
    """The number of statements of the ground program (in aspif), or None over the limits."""
    output, _ = clingo_run(program(name, n)[0], "--mode=gringo", seconds=seconds)
    return None if output is None else output.count(b"\n")


def measure(name: str) -> list[dict]:
    res = []
    for n in SIZES:
        text, options = program(name, n)
        ground, ground_seconds = clingo_run(text, "--mode=gringo", seconds=SECONDS)
        entry: dict = {"size": n, "rules": None if ground is None else ground.count(b"\n"),
                       "ground": round(ground_seconds, 2)}
        res.append(entry)
        if ground is None:
            entry["result"] = "grounding over the limits"
            break
        del ground
        solved, seconds = clingo_run(text, *options, seconds=SECONDS)
        entry["total"] = round(seconds, 2)
        found = re.search(rb"^(SATISFIABLE|UNSATISFIABLE|OPTIMUM FOUND)", solved or b"", re.MULTILINE)
        entry["result"] = found[1].decode() if found else "solving over the limits"
        if not found:
            break
    return res


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="templates (default: all), without @dumbo/")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--output", type=Path, help="write the measures here, as JSON")
    args = parser.parse_args()
    chosen = [f"@dumbo/{name}" for name in args.names] or names()
    measures = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        for name, entries in zip(chosen, pool.map(measure, chosen), strict=True):
            measures[name] = entries
            solved = [e for e in entries if "total" in e and not e["result"].startswith("solving")]
            last = entries[-1]
            print(f"{name[7:]:45} up to {solved[-1]['size'] if solved else 0:5} ({solved[-1]['total'] if solved else 0} s, "
                  f"{solved[-1]['rules'] if solved else 0} rules, {solved[-1]['result'] if solved else ''}); then "
                  f"{last['size']}: {last['result'] if last not in solved else 'not tried'}", flush=True)
    if args.output:
        args.output.write_text(json.dumps(measures, indent=1) + "\n")


if __name__ == "__main__":
    main()
