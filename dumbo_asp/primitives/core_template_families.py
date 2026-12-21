"""The core templates generated programmatically, for several arities, and their entries in the catalogue."""
from collections.abc import Callable

# shown as a single entry in the catalogue, with the template of the representative arity
FAMILIES = {
    "@dumbo/exact copy (arity N)":
        "Copy `input/N` into `output/N` (N = 0..9); "
        "`__debug__` atoms are derived if `output/N` is also derived outside the template.",
    "@dumbo/debug expected exactly one instance (arity N)":
        "Derive `__debug__` atoms unless `predicate/N` has exactly one instance (N = 1..9).",
    "@dumbo/debug expected some instances (arity N)":
        "Derive `__debug__` atoms if `predicate/N` has no instances (N = 1..9).",
    "@dumbo/collect arguments (arity N)":
        "Collect in `output/1` every argument of every `input/N` atom (N = 1..9), "
        "for example the nodes of the edges in `link/2`.",
    "@dumbo/key on first argument (arity N)":
        "Require the first argument of `predicate/N` to be a key (N = 2..9): no two instances share it, "
        "as in a database primary key.",
    "@dumbo/subset-minimal (arity N)":
        "Prefer the answer sets whose `predicate/N` atoms are subset-minimal (N = 0..9), with `#heuristic`: "
        "in tests with `__preferred__` (or clingo --heuristic=Domain --enum-mode=domRec), as for minimal "
        "diagnoses or repairs.",
    "@dumbo/collect argument I of N":
        "Collect in `output/1` the I-th argument of every `input/N` atom (1 <= I <= N <= 9), "
        "for example the sources of the edges in `link/2`.",
}
FAMILY_REPRESENTATIVE_ARITY = 2


def register_families(register: Callable[..., None]) -> None:
    """Register the generated core templates with `register(template, documentation, *, topic, example,
    interface, tests)`, where `template` is the name followed by the rules, and `example` and `tests` are
    block programs."""
    fail = '__apply_template__("@dumbo/fail if debug messages").'
    register(
        "fail if debug messages\n:- __debug__." +
        '\n'.join([f":- __debug__({','.join('X' + str(i) for i in range(arity))})." for arity in range(100)]) +
        '\n'.join([f"__debug__({','.join(str(i) for i in range(arity))}) :- #false." for arity in range(100)]),
        "Make the program inconsistent if some `__debug__/*` atom is derived (arity 0..99). "
        "Apply it during development, so that the checks of the `guaranteed` and `debug expected` templates "
        "become failures.",
        topic="debugging",
        example=f'__debug__("oops").\n{fail}\n__expect__(unsat).',
        tests=(f"__debug__(1,2,3,4,5,6,7).\n{fail}\n__expect__(unsat).", f"{fail}\n__expect__(sat)."),
    )

    def args(arity: int, start: int = 1) -> str:
        return f"({','.join(str(start + i) for i in range(arity))})" if arity > 0 else ""

    for arity in range(10):
        terms = ','.join('X' + str(i) for i in range(arity))
        apply = f'__apply_template__("@dumbo/exact copy (arity {arity})", (input, edge), (output, link)).'
        register(f"""
exact copy (arity {arity})
output({terms}) :- input({terms}).
__debug__("@dumbo/exact copy (arity {arity}): unexpected ", output({terms}), " without ", input({terms})) :- output({terms}), not input({terms}).
        """, f"Copy `input/{arity}` into `output/{arity}`, and generate `__debug__` atoms if `output/{arity}` is altered outside the template.",
                 topic="utilities",
                 interface=(("input", arity, "input", "the atoms to copy"),
                            ("output", arity, "output", "the copy")),
                 example=f"edge{args(arity)}.\n{apply}\n__expect_model__(link{args(arity)}).",
                 tests=(f"link{args(arity, 2)}.\n{apply}\n"
                        f'__expect_model__(link{args(arity, 2)}, __debug__("@dumbo/exact copy (arity {arity}): '
                        f'unexpected ", link{args(arity, 2)}, " without ", edge{args(arity, 2)})).',))
        if arity > 0:
            example_predicate = "size" if arity == 1 else "entry"
            apply = f'__apply_template__("@dumbo/debug expected exactly one instance (arity {arity})", ' \
                    f'(predicate, {example_predicate})).'
            register(f"""
debug expected exactly one instance (arity {arity})
__debug__("Expecting 1 instance of ", predicate({arity}), ", found ", Count) :- Count = #count{{ {terms} : predicate({terms})}}, Count != 1.
""", f"Derive `__debug__/*` atoms if `predicate/{arity}` does not contain exactly one instance.",
                     topic="debugging",
                     interface=(("predicate", arity, "input", "the predicate to check"),),
                     example=f"{example_predicate}{args(arity)}.\n{apply}\n{fail}\n__expect__(sat).",
                     tests=(f"{example_predicate}{args(arity)}. {example_predicate}{args(arity, 2)}.\n"
                            f"{apply}\n{fail}\n__expect__(unsat).",))
            apply = f'__apply_template__("@dumbo/debug expected some instances (arity {arity})", ' \
                    f'(predicate, {example_predicate})).'
            register(f"""
debug expected some instances (arity {arity})
__debug__("Expecting some instance of ", predicate({arity}), ", found none") :- #count{{ {terms} : predicate({terms})}} = 0.
""", f"Derive `__debug__/*` atoms if `predicate/{arity}` does not contain some instances.",
                     topic="debugging",
                     interface=(("predicate", arity, "input", "the predicate to check"),),
                     example=f"{example_predicate}{args(arity)}.\n{apply}\n{fail}\n__expect__(sat).",
                     tests=(f"{apply}\n{fail}\n__expect__(unsat).",))
            input_predicate, output_predicate = ("link", "node") if arity == 2 else ("entry", "value")
            apply = f'__apply_template__("@dumbo/collect arguments (arity {arity})", ' \
                    f'(input, {input_predicate}), (output, {output_predicate})).'
            expected = ', '.join(f"{output_predicate}({index + 1})" for index in range(arity))
            register(f"collect arguments (arity {arity})\n" +
                     '\n'.join(f"output(X{index}) :- input({terms})." for index in range(arity)),
                     f"Collect in `output/1` every argument of every `input/{arity}` atom.",
                     topic="utilities",
                     interface=(("input", arity, "input", "the atoms whose arguments are collected"),
                                ("output", 1, "output", "the collected arguments")),
                     example=f"{input_predicate}{args(arity)}.\n{apply}\n__expect_model__({expected}).",
                     tests=(f"{input_predicate}{args(arity)}. {input_predicate}{args(arity, 2)}.\n{apply}\n"
                            f"__expect_model__({', '.join(f'{output_predicate}({index + 1})' for index in range(arity + 1))}).",))
            for other_arity in range(arity):
                output_predicate = ("source" if other_arity == 0 else "target") if arity == 2 else "value"
                apply = f'__apply_template__("@dumbo/collect argument {other_arity + 1} of {arity}", ' \
                        f'(input, {input_predicate}), (output, {output_predicate})).'
                register(f"collect argument {other_arity + 1} of {arity}\n" +
                         f"output(X{other_arity}) :- input({terms}).",
                         f"Collect in `output/1` argument {other_arity + 1} of every `input/{arity}` atom.",
                         topic="utilities",
                         interface=(("input", arity, "input", "the atoms whose argument is collected"),
                                    ("output", 1, "output", "the collected arguments")),
                         example=f"{input_predicate}{args(arity)}.\n{apply}\n"
                                 f"__expect_model__({output_predicate}({other_arity + 1})).",
                         tests=(f"{input_predicate}{args(arity)}. {input_predicate}{args(arity, 2)}.\n{apply}\n"
                                f"__expect_model__({output_predicate}({other_arity + 1}), "
                                f"{output_predicate}({other_arity + 2})).",))

    for arity in range(10):
        terms = ','.join('X' + str(i) for i in range(arity))
        atom = f"predicate({terms})" if arity > 0 else "predicate"
        choice = "ab" if arity == 0 else f"ab{args(arity)}"
        other = "ok" if arity == 0 else f"ab{args(arity, 2)}"
        apply = f'__apply_template__("@dumbo/subset-minimal (arity {arity})", (predicate, ab)).'
        register(f"subset-minimal (arity {arity})\n#heuristic {atom}. [1,false]",
                 f"Prefer the answer sets whose `predicate/{arity}` atoms are subset-minimal, with "
                 f"`#heuristic {atom}. [1,false]`: the preference applies in tests with `__preferred__` (and in "
                 f"clingo with `--heuristic=Domain --enum-mode=domRec`), and otherwise does not change the answer "
                 f"sets. With several applications, the answer sets are subset-minimal on all their predicates "
                 f"together.",
                 topic="optimization",
                 interface=(("predicate", arity, "input", "the predicate whose atoms are minimized"),),
                 example=f"{{{choice}; {other}}}.\n:- not {choice}, not {other}.\n{apply}\n__preferred__.\n" +
                         (f"__expect_models__(2).\n__expect_no_answer_set__({choice}, {other})." if arity > 0 else
                          "__expect_model__(ok)."),
                 tests=(f"{{{choice}; {other}}}.\n{apply}\n__preferred__.\n" +
                        ("__expect_model__()." if arity > 0 else "__expect_false__(ab).\n__expect_models__(2)."),
                        f"{{{choice}; {other}}}.\n{apply}\n__expect_models__(4)."))

    for arity in range(2, 10):
        key_terms = ','.join(['K'] + [f'X{index}' for index in range(1, arity)])
        other_terms = ','.join(['K'] + [f'Y{index}' for index in range(1, arity)])
        rest = ','.join(f'X{index}' for index in range(1, arity))
        other_rest = ','.join(f'Y{index}' for index in range(1, arity))
        apply = f'__apply_template__("@dumbo/key on first argument (arity {arity})", (predicate, employee)).'
        register(f"key on first argument (arity {arity})\n"
                 f":- predicate({key_terms}), predicate({other_terms}), ({rest},) != ({other_rest},).",
                 f"Require the first argument of `predicate/{arity}` to be a key: no two instances share it.",
                 topic="closures",
                 interface=(("predicate", arity, "input", "the predicate whose first argument is a key"),),
                 example=f"employee(1{',a' * (arity - 1)}). employee(2{',a' * (arity - 1)}).\n{apply}\n"
                         f"__expect__(sat).",
                 tests=(f"employee(1{',a' * (arity - 1)}). employee(1{',b' * (arity - 1)}).\n{apply}\n"
                        f"__expect__(unsat).",
                        f"employee(1{',a' * (arity - 1)}). employee(1{',a' * (arity - 1)}).\n{apply}\n"
                        f"__expect__(sat)."))
