from dumbo_asp.primitives import template_cache
from dumbo_asp.primitives.templates import Template


def test_cache_round_trip(tmp_path):
    templates = {name: Template.core_template(name) for name in (
        "@dumbo/knapsack", "@dumbo/traveling salesperson", "@dumbo/transitive closure")}
    path = tmp_path / "core-templates-test.json"
    (tmp_path / "core-templates-stale.json").write_text("{}")
    template_cache.save(path, templates)
    assert [file.name for file in tmp_path.iterdir()] == [path.name]  # stale caches are removed
    loaded = template_cache.load(path)
    assert loaded is not None and loaded.keys() == templates.keys()
    for name, template in templates.items():
        again = loaded[name]
        assert str(again.program) == str(template.program)
        assert again.documentation == template.documentation
        assert again.metadata == template.metadata
        assert (again.static_id, again.shared_costs, again.theories, again.theory_options, again.clingo_options) == \
            (template.static_id, template.shared_costs, template.theories, template.theory_options,
             template.clingo_options)


def test_cache_missing_or_corrupted(tmp_path):
    assert template_cache.load(None) is None
    assert template_cache.load(tmp_path / "missing.json") is None
    (tmp_path / "bad.json").write_text("{not json")
    assert template_cache.load(tmp_path / "bad.json") is None
    template_cache.save(None, {})  # no cache: nothing to do


def test_cache_file(monkeypatch, tmp_path):
    monkeypatch.setenv("DUMBO_ASP_NO_CACHE", "1")
    assert template_cache.cache_file([]) is None
    monkeypatch.delenv("DUMBO_ASP_NO_CACHE")
    monkeypatch.delenv("DUMBO_ASP_CACHE_DIR", raising=False)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    path = template_cache.cache_file([])
    assert path is not None and path.parent == tmp_path / "dumbo-asp" and path.name.startswith("core-templates-")


PARALLEL_LOAD = """
import threading
from dumbo_asp.primitives.templates import Template
barrier, found, failed = threading.Barrier(8), [], []
def load():
    barrier.wait()
    try:
        found.append(len(Template.core_template_names()))
    except Exception as e:
        failed.append(repr(e))
threads = [threading.Thread(target=load) for _ in range(8)]
[t.start() for t in threads]
[t.join() for t in threads]
print(sorted(set(found)), failed)
"""


def test_core_templates_loaded_from_threads(tmp_path):
    """Eight threads asking for the core templates at once, with nothing cached: one builds them, the others wait for
    the whole table (they used to build it twice, or read it half built, and fail)."""
    import os
    import subprocess
    import sys
    for env in ({"DUMBO_ASP_NO_CACHE": "1"}, {"DUMBO_ASP_CACHE_DIR": str(tmp_path)}):
        result = subprocess.run([sys.executable, "-c", PARALLEL_LOAD], capture_output=True, text=True,
                                env={k: v for k, v in os.environ.items() if not k.startswith("DUMBO_ASP_")} | env)
        assert result.returncode == 0, result.stderr
        counts, failed = result.stdout.strip().split("] ")
        assert failed == "[]" and len(counts.strip("[").split(",")) == 1 and int(counts.strip("[")) > 200, \
            result.stdout  # every thread saw the same whole table (not this process's: other tests add templates)
