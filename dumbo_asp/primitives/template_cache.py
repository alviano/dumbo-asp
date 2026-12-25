"""Cache of the expanded core templates, in the user cache folder (see `Template.core_templates_cache_file`)."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

import clingo

from dumbo_asp.primitives.programs import SymbolicProgram

CACHE_FORMAT = 4


def cache_file(sources: list[Path]) -> Path | None:
    """The file caching the expanded core templates, or None if caching is disabled (`DUMBO_ASP_NO_CACHE`).

    The folder is `DUMBO_ASP_CACHE_DIR` if set, else `dumbo-asp` in the user cache folder. The name depends on a
    digest of the sources of the package, of the core template files and of the clingo version, so any change
    produces a new cache.
    """
    if os.environ.get("DUMBO_ASP_NO_CACHE"):
        return None
    folder = os.environ.get("DUMBO_ASP_CACHE_DIR")
    if not folder:
        base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_CACHE_HOME")
        folder = str((Path(base) if base else Path.home() / ".cache") / "dumbo-asp")
    digest = hashlib.sha256(f"{CACHE_FORMAT} {clingo.__version__}".encode())
    package = Path(__file__).parent.parent
    for path in sorted(package.rglob("*.py")) + sources:
        digest.update(str(path.relative_to(package)).encode())
        digest.update(path.read_bytes())
    return Path(folder) / f"core-templates-{digest.hexdigest()[:24]}.json"


def load(path: Path | None) -> dict | None:
    """The templates in the cache file, or None if it is missing, stale or corrupted (to be rebuilt)."""
    from dumbo_asp.primitives.templates import Template
    try:
        if path is None or not path.exists():
            return None
        data = json.loads(path.read_text())
        templates = {}
        for entry in data["templates"]:
            metadata = entry["metadata"]
            templates[entry["name"]] = Template(
                Template.Name.parse(entry["name"]),
                SymbolicProgram.parse(entry["program"]),
                entry["documentation"],
                Template.Metadata(
                    topic=metadata["topic"],
                    interface=tuple(Template.PredicateInfo(name, arity, role, description, tuple(arguments), optional)
                                    for name, arity, role, description, arguments, optional in metadata["interface"]),
                    example=metadata["example"],
                    tests=tuple(Template.TestCase(*test) for test in metadata["tests"]),
                    theories=tuple(metadata["theories"]),
                    theory_options=tuple(metadata.get("theory_options", ())),
                    clingo_options=tuple(tuple(item) for item in metadata.get("clingo_options", ())),
                ),
                static_id=entry["static_id"],
                shared_costs=entry["shared_costs"],
                theories=tuple(entry["theories"]),
                theory_options=tuple(entry.get("theory_options", ())),
                clingo_options=tuple(tuple(item) for item in entry.get("clingo_options", ())),
            )
        return templates
    except Exception:
        return None


def save(path: Path | None, templates: dict) -> None:
    """Write the templates to the cache file (atomically), and remove stale cache files."""
    try:
        if path is None:
            return
        data = {"format": CACHE_FORMAT, "templates": [{
            "name": name,
            "program": str(template.program),
            "documentation": template.documentation,
            "metadata": {
                "topic": template.metadata.topic,
                "interface": [[predicate.name, predicate.arity, predicate.role, predicate.description,
                               list(predicate.arguments), predicate.optional]
                              for predicate in template.metadata.interface],
                "example": template.metadata.example,
                "tests": [[test.program, test.name] for test in template.metadata.tests],
                "theories": list(template.metadata.theories),
                "theory_options": list(template.metadata.theory_options),
                "clingo_options": [list(item) for item in template.metadata.clingo_options],
            },
            "static_id": template.static_id,
            "shared_costs": template.shared_costs,
            "theories": list(template.theories),
            "theory_options": list(template.theory_options),
            "clingo_options": [list(item) for item in template.clingo_options],
        } for name, template in templates.items()]}
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=path.parent, suffix=".tmp", delete=False) as file:
            json.dump(data, file)
        os.replace(file.name, path)
        for stale in path.parent.glob("core-templates-*.json"):
            if stale != path:
                stale.unlink(missing_ok=True)
    except OSError:  # caching is an optimization: a read-only or missing home is fine
        pass
