"""The reference of the core templates, from their metadata. From the root: `python docs/build_reference.py`.

It writes docs/reference/*.md: one page per topic and an index. `tests/test_docs.py` checks that they are up to date.
The sizes are in docs/reference/sizes.json, from `python -m tests.templates.sizes` (which takes a while).
"""
import json
import re
from pathlib import Path

from dumbo_asp.primitives.template_catalogue import CatalogueEntry
from dumbo_asp.primitives.templates import Template

FOLDER = Path(__file__).resolve().parent / "reference"
HEADER = "<!-- Written by docs/build_reference.py from the metadata of the templates: do not edit. -->\n"

# what to use when a template is too slow
FASTER = {
    "@dumbo/minimum spanning tree": "if any one minimum spanning tree will do, and the graph is not guessed, "
                                    "`@dumbo/computed minimum spanning tree` takes much larger graphs.",
    "@dumbo/spanning tree of undirected graph": "`@dumbo/rooted spanning tree` takes much larger graphs: give the "
                                                "links in both directions, and any node as root.",
    "@dumbo/task precedences": "map the optional input `time/1`: the ground program is much smaller.",
    "@dumbo/regions of grid cells": "if only some sizes matter, give them in the optional input `wanted_size/1`.",
}


def file_name(topic: str) -> str:
    return topic.lower().replace(" ", "-") + ".md"


def anchor(heading: str) -> str:
    """The anchor GitHub gives to a heading."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def linked(text: str, places: dict[str, str], here: str) -> str:
    """The text, its names of templates in backquotes linked to their entries."""
    def link(match: re.Match) -> str:
        place = places.get(match.group(1))
        return match.group(0) if place is None or place == here else f"[{match.group(0)}]({place})"
    return re.sub(r"`(@dumbo/[^`]+)`", link, text)


def size_line(name: str, sizes: dict) -> str | None:
    size = sizes.get(name.removeprefix("@dumbo/"))
    if size is None:
        return None
    unit = "cells" if Template.core_template(name).metadata.topic == "grids" else "elements"
    if size["then"] is None:
        return f"at least {size['up_to']} {unit} (the largest input tried)"
    return f"about {size['up_to']} {unit}; beyond that, {size['then']} is what takes too long"


def entry_text(entry: CatalogueEntry, places: dict[str, str], sizes: dict) -> str:
    here = places[entry.name]
    name = entry.templates[0] if len(entry.templates) == 1 else next(
        member for member in entry.templates if (Template._family_of(member) or ("", False))[1])
    template = Template.core_template(name)
    lines = [f"### `{entry.name}`", "", linked(entry.description, places, here), ""]
    if len(entry.templates) > 1:
        lines += [f"One template per arity, `{entry.templates[0]}` to `{entry.templates[-1]}`; shown for `{name}`.", ""]
    if template.metadata.interface:
        lines += ["| | predicate | |", "|---|---|---|"]
        for predicate in template.metadata.interface:
            role = predicate.role + (" (optional)" if predicate.optional else "")
            text = predicate.description
            if predicate.optional:
                text = re.sub(r"^optional\s*", "", text)
            text = re.sub(r"^\([^()]*(?:\([^()]*\)[^()]*)*\)(:\s*|$)", "", text) if predicate.arguments else text
            shown = predicate.signature if predicate.arguments else f"{predicate.name}/{predicate.arity}"
            lines.append(f"| {role} | `{cell(shown)}` | {cell(text)} |")
        lines.append("")
    if entry.guaranteed:
        lines += [f"Variant `{entry.guaranteed}`: the same output, and `__debug__` atoms if the program derives the "
                  f"output outside the template too.", ""]
    if template.theories:
        lines += [f"Needs the theory {', '.join(f'`{theory}`' for theory in template.theories)}.", ""]
    if template.clingo_options:
        options = ", ".join(f"`--{option}{'=' + value if value else ''}`"
                            for option, value, *_ in template.clingo_options)
        lines += [f"Suggested options of clingo: {options}.", ""]
    if size := size_line(name, sizes):
        lines += [f"Size: {size}.", ""]
    if entry.name in FASTER:
        lines += [f"Too slow? {linked(FASTER[entry.name], places, here)[:1].upper()}"
                  f"{linked(FASTER[entry.name], places, here)[1:]}", ""]
    lines += ["```prolog", template.metadata.example.strip("\n"), "```", ""]
    if template.metadata.tests:
        lines += ["<details><summary>More cases</summary>", ""]
        for test in template.metadata.tests:
            lines += ([f"{test.name[:1].upper()}{test.name[1:]}:", ""] if test.name else []) + [
                "```prolog", test.program.strip("\n"), "```", ""]
        lines += ["</details>", ""]
    return "\n".join(lines)


def pages() -> dict[str, str]:
    """The text of each file of the reference."""
    sizes = json.loads((FOLDER / "sizes.json").read_text())
    # a program can register templates of its own among the core ones
    entries = [entry for entry in Template.catalogue_entries() if entry.name.startswith("@dumbo/")]
    topics = list(dict.fromkeys(entry.topic for entry in entries))
    places = {}
    for entry in entries:
        for name in (entry.name, *entry.templates, *([entry.guaranteed] if entry.guaranteed else [])):
            places[name] = f"{file_name(entry.topic)}#{anchor(entry.name)}"
    res = {}
    index = [HEADER, "# Reference of the core templates", "",
             f"{len(entries)} templates in {len(topics)} topics. Each entry has what the template reads (input) and "
             "defines (output), and an example that is run as a test. New to templates? Start from the "
             "[guides](../README.md#guides).", "",
             "**Reading an example.** Facts and rules are the program that uses the template; `__apply_template__` "
             "maps each predicate of the template to one of the program; the `__expect...__` facts say what the "
             "result is: `__expect_model__(p(a))` that the answer set is `p(a)`, `__expect__(unsat)` that there is none "
             "([all of them](../../README.md#tests)).", "",
             "**Size** is the largest input solved within 10 seconds and 4 GB on one machine, among generated inputs "
             "of 10 to 4000 elements (cells, for grids), with the template alone in the program. Take it as an order of "
             "magnitude: other inputs, and the rest of a program, can be easier or harder.", ""]
    for topic in topics:
        chosen = [entry for entry in entries if entry.topic == topic]
        title = topic[:1].upper() + topic[1:]
        page = [HEADER, f"# {title}", "", "[All topics](README.md)", "", "| template | |", "|---|---|"]
        index += [f"## [{title}]({file_name(topic)})", ""]
        for entry in chosen:
            page.append(f"| [`{entry.name}`](#{anchor(entry.name)}) | {cell(entry.short_summary(160))} |")
            index.append(f"- [`{entry.name}`]({places[entry.name]}): {entry.short_summary(160)}")
        index.append("")
        page.append("")
        page += [entry_text(entry, places, sizes) for entry in chosen]
        res[file_name(topic)] = "\n".join(page).rstrip("\n") + "\n"
    res["README.md"] = "\n".join(index).rstrip("\n") + "\n"
    return res


if __name__ == "__main__":
    for old in FOLDER.glob("*.md"):
        old.unlink()
    for file, text in pages().items():
        (FOLDER / file).write_text(text)
