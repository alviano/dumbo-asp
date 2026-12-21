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
