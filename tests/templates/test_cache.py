import json
import os
import subprocess
import sys

DUMP = """
import json
from dumbo_asp.primitives.templates import Template
print(json.dumps({
    "file": str(Template.core_templates_cache_file()),
    "templates": [[name, str(Template.core_template(name).program), Template.core_template(name).static_id,
                   repr(Template.core_template(name).metadata), Template.core_template(name).documentation]
                  for name in Template.core_template_names()],
    "catalogue": Template.catalogue(),
}))
"""


def run(cache_dir, **env):
    environment = {key: value for key, value in os.environ.items() if key != "DUMBO_ASP_NO_CACHE"}
    environment.update(DUMBO_ASP_CACHE_DIR=str(cache_dir), DUMBO_ASP_TYPECHECK="", **env)
    result = subprocess.run([sys.executable, "-c", DUMP], env=environment, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def cache_files(cache_dir):
    return sorted(path.name for path in cache_dir.glob("core-templates-*.json"))


def test_cached_core_templates_are_the_same_as_built_ones(tmp_path):
    built = run(tmp_path)
    assert cache_files(tmp_path) == [os.path.basename(built["file"])]
    cached = run(tmp_path)
    assert cached == built


def test_corrupted_cache_is_rebuilt(tmp_path):
    built = run(tmp_path)
    (tmp_path / os.path.basename(built["file"])).write_text("{not json")
    assert run(tmp_path) == built
    assert json.loads((tmp_path / os.path.basename(built["file"])).read_text())["templates"]


def test_cache_can_be_disabled(tmp_path):
    run(tmp_path, DUMBO_ASP_NO_CACHE="1")
    assert cache_files(tmp_path) == []


def test_stale_cache_files_are_removed(tmp_path):
    (tmp_path / "core-templates-stale.json").write_text("{}")
    built = run(tmp_path)
    assert cache_files(tmp_path) == [os.path.basename(built["file"])]
