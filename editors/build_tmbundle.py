"""Build the TextMate bundle (for PyCharm and other JetBrains IDEs) from the VS Code grammar.

Run from the repository root after changing editors/dumbo-asp/syntaxes/dumbo-asp.tmLanguage.json:

    python editors/build_tmbundle.py
"""
import json
import plistlib
from pathlib import Path

# JetBrains IDEs map scopes to their own color keys (TextMateDefaultColorsProvider), so that several dumbo-asp
# constructs would share the Keyword color: the bundle renames their scopes to get distinct keys.
JETBRAINS_SCOPES = {
    "keyword.control.block.": "punctuation.definition.tag.block.",              # Markup tag: blocks
    "storage.type.metadata.": "entity.other.attribute-name.metadata.",          # Markup attribute: metadata
    "support.function.expectation.": "support.type.expectation.",               # Predefined symbol: expectations
    "variable.other.local.": "meta.tag.local.",                                 # Metadata: local predicates
    "markup.inline.raw.": "constant.character.entity.code.",                    # Markup entity: `code` in strings
}


def jetbrains_scopes(node):
    if isinstance(node, dict):
        return {key: jetbrains_scopes(value) for key, value in node.items()}
    if isinstance(node, list):
        return [jetbrains_scopes(value) for value in node]
    if isinstance(node, str):
        for old, new in JETBRAINS_SCOPES.items():
            node = node.replace(old, new)
    return node


editors = Path(__file__).parent
grammar = jetbrains_scopes(json.loads((editors / "dumbo-asp/syntaxes/dumbo-asp.tmLanguage.json").read_text()))
grammar.pop("$schema", None)
grammar["uuid"] = "6f1d2c1e-9a3b-4c8e-b0a4-5d7e2f3a9c10"
bundle = editors / "dumbo-asp.tmbundle"
with open(bundle / "Syntaxes/dumbo-asp.tmLanguage", "wb") as file:
    plistlib.dump(grammar, file)
with open(bundle / "info.plist", "wb") as file:
    plistlib.dump({
        "name": "dumbo-asp",
        "uuid": "0b7c4e2a-3d1f-4a6b-9e8c-2f5a7d1c3b90",
        "description": "Answer Set Programming (clingo) with dumbo-asp templates, examples and tests",
        "contactName": "dumbo-asp",
    }, file)
print("built", bundle)
