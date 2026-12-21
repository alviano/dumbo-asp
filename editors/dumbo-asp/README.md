# Syntax highlighting for dumbo-asp

A TextMate grammar for Answer Set Programming (clingo syntax) with the constructs of dumbo-asp: template, example and
test blocks, metadata, `__apply_template__`, expectations, local `__predicates`, and template names such as
`"@dumbo/transitive closure"`. It applies to `.asp` and `.lp` files, and folds the blocks.

## VS Code (and VSCodium, Cursor, ...)

Install **dumbo-asp** from the extensions view (the Visual Studio Marketplace, or Open VSX for VSCodium and other
editors), or from the command line:

```bash
code --install-extension dumbo-asp.dumbo-asp
```

To use the grammar of a source checkout instead, link this folder into `~/.vscode/extensions/` and reload the window:

```bash
ln -s "$(pwd)/editors/dumbo-asp" ~/.vscode/extensions/dumbo-asp
```

## PyCharm (and other JetBrains IDEs)

1. *Settings → Editor → TextMate Bundles*, click **+** and choose the folder `editors/dumbo-asp.tmbundle` (the
   classic TextMate format, built from this folder by `python editors/build_tmbundle.py`), then reopen the `.asp`
   files that are already open.
2. Open a `.asp` file. If it is not highlighted, `*.asp` (or `*.lp`) belongs to another file type, and TextMate
   bundles only apply to files with no other association. To find that type, in *Settings → Editor → File Types*
   select any type and add `*.asp` to its *File name patterns*: PyCharm reports which type already registers it.
   Cancel, select that type (often *Text*), and remove `*.asp` from its patterns.

Colors come from the general color scheme (*Settings → Editor → Color Scheme → Language Defaults*). The bundle uses distinct keys for the dumbo-asp constructs, so each can be recolored:

| construct                                                        | Language Defaults key                    |
|------------------------------------------------------------------|------------------------------------------|
| predicates                                                       | Identifiers → Function declaration       |
| local predicates `__name`                                        | Metadata                                 |
| variables                                                        | Identifiers → Local variable             |
| constants                                                        | Identifiers → Constant                   |
| numbers, strings, comments                                       | Number, String, Comments                 |
| `__template__`, `__end__`, `__example__`, `__test__`, their ends | Markup → Tag                             |
| `__doc__`, `__topic__`, `__input__`, `__output__`, ...           | Markup → Attribute                       |
| `__expect...__`, `__project__`, `__timeout__`, `__input_file__`, `__max_steps__`, `__const__`, `__preferred__` | Identifiers → Predefined symbol          |
| `__apply_template__`, `__debug__`, `not`, `#show`, ...           | Keyword                                  |
| `#count`, `#sum`, `#min`, `#max`, theory atoms `&diff`, `&sum`, ... | Identifiers → Function call              |
| template names `"@dumbo/..."`                                    | Classes → Class name                     |
| `` `code` `` in strings                                          | Markup → Entity                          |

After changing the bundle (`python editors/build_tmbundle.py`), untick and tick it again in *TextMate Bundles*, and
reopen the files.
