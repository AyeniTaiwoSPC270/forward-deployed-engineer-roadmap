"""Hidden tests for FDE-215 Lab 3 — deps.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "deps.py"
_MISSING = object()


def run(*args):
    assert SCRIPT.is_file(), "expected submission/deps.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def provider(name, deps=(), value=_MISSING):
    return {"name": name, "deps": list(deps), "value": f"<{name}>" if value is _MISSING else value}


def resolve(tmp_path, providers, target, overrides=None):
    payload = {"providers": providers, "target": target}
    if overrides is not None:
        payload["overrides"] = overrides
    target_file = tmp_path / "input.json"
    target_file.write_text(json.dumps(payload), encoding="utf-8")
    proc = run(target_file)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def resolve_error(tmp_path, providers, target, overrides=None):
    payload = {"providers": providers, "target": target}
    if overrides is not None:
        payload["overrides"] = overrides
    target_file = tmp_path / "input.json"
    target_file.write_text(json.dumps(payload), encoding="utf-8")
    proc = run(target_file)
    return proc, json.loads(proc.stdout)


def test_leaf_provider(tmp_path):
    out = resolve(tmp_path, [provider("db", value="conn")], "db")
    assert out == {"order": ["db"], "values": {"db": "conn"}, "calls": 1, "hits": 0}


def test_linear_chain_is_post_order(tmp_path):
    providers = [provider("a", ["b"]), provider("b", ["c"]), provider("c")]
    out = resolve(tmp_path, providers, "a")
    assert out["order"] == ["c", "b", "a"]
    assert out["calls"] == 3


def test_dependencies_keep_declared_order(tmp_path):
    providers = [
        provider("app", ["z", "a"]),
        provider("z"), provider("a"),
    ]
    assert resolve(tmp_path, providers, "app")["order"] == ["z", "a", "app"]


def test_diamond_resolves_shared_dep_once(tmp_path):
    providers = [
        provider("db"),
        provider("left", ["db"]),
        provider("right", ["db"]),
        provider("app", ["left", "right"]),
    ]
    out = resolve(tmp_path, providers, "app")
    assert out["order"] == ["db", "left", "right", "app"]
    assert out["calls"] == 4
    assert out["hits"] == 1


def test_hits_accumulate_per_repeated_edge(tmp_path):
    providers = [
        provider("db"),
        provider("a", ["db"]), provider("b", ["db"]), provider("c", ["db"]),
        provider("app", ["a", "b", "c"]),
    ]
    assert resolve(tmp_path, providers, "app")["hits"] == 2


def test_unreachable_providers_are_not_built(tmp_path):
    providers = [provider("app"), provider("unused", ["dep"]), provider("dep")]
    out = resolve(tmp_path, providers, "app")
    assert out["order"] == ["app"]
    assert "dep" not in out["values"]
    assert out["calls"] == 1


def test_override_replaces_value_and_skips_its_deps(tmp_path):
    providers = [
        provider("db", ["pool"]), provider("pool"),
        provider("repo", ["db"]), provider("app", ["repo"]),
    ]
    out = resolve(tmp_path, providers, "app", {"db": "fake-conn"})
    assert out["values"]["db"] == "fake-conn"
    assert "pool" not in out["values"]
    assert out["order"] == ["repo", "app"]
    assert out["calls"] == 2


def test_override_of_the_target_builds_nothing(tmp_path):
    out = resolve(tmp_path, [provider("app", ["db"]), provider("db")],
                  "app", {"app": "stub"})
    assert out == {"order": [], "values": {"app": "stub"}, "calls": 0, "hits": 0}


def test_override_applies_to_every_consumer(tmp_path):
    providers = [
        provider("db"),
        provider("a", ["db"]), provider("b", ["db"]),
        provider("app", ["a", "b"]),
    ]
    out = resolve(tmp_path, providers, "app", {"db": 0})
    assert out["values"]["db"] == 0
    assert out["order"] == ["a", "b", "app"]
    assert out["hits"] == 1


def test_values_may_be_arbitrary_json(tmp_path):
    providers = [provider("cfg", value={"retries": 3, "tags": ["a"]}),
                 provider("none", value=None)]
    out = resolve(tmp_path, providers, "cfg")
    assert out["values"]["cfg"] == {"retries": 3, "tags": ["a"]}
    assert resolve(tmp_path, providers, "none")["values"]["none"] is None


def test_cycle_is_exit_70_with_the_loop_path(tmp_path):
    providers = [provider("a", ["b"]), provider("b", ["c"]), provider("c", ["a"])]
    proc, out = resolve_error(tmp_path, providers, "a")
    assert proc.returncode == 70
    assert out == {"error": "cycle", "path": ["a", "b", "c", "a"]}


def test_self_dependency_is_a_cycle(tmp_path):
    proc, out = resolve_error(tmp_path, [provider("a", ["a"])], "a")
    assert proc.returncode == 70
    assert out["path"] == ["a", "a"]


def test_cycle_path_starts_at_the_repeated_node(tmp_path):
    providers = [
        provider("app", ["a"]),
        provider("a", ["b"]), provider("b", ["a"]),
    ]
    proc, out = resolve_error(tmp_path, providers, "app")
    assert proc.returncode == 70
    assert out["path"] == ["a", "b", "a"]


def test_shared_dep_is_not_mistaken_for_a_cycle(tmp_path):
    providers = [
        provider("db"),
        provider("a", ["db"]), provider("b", ["db"]),
        provider("app", ["a", "b", "db"]),
    ]
    out = resolve(tmp_path, providers, "app")
    assert out["order"] == ["db", "a", "b", "app"]
    assert out["hits"] == 2


def test_cycle_that_is_unreachable_is_ignored(tmp_path):
    providers = [
        provider("app"), provider("x", ["y"]), provider("y", ["x"]),
    ]
    assert resolve(tmp_path, providers, "app")["order"] == ["app"]


def test_failure_output_is_only_the_json_line(tmp_path):
    providers = [provider("a", ["b"]), provider("b", ["a"])]
    proc, out = resolve_error(tmp_path, providers, "a")
    assert proc.stdout.strip() == json.dumps(out, sort_keys=True)
    assert out["error"] == "cycle"


def test_duplicate_provider_is_65(tmp_path):
    payload = {"providers": [provider("a"), provider("a")], "target": "a"}
    f = tmp_path / "input.json"
    f.write_text(json.dumps(payload), encoding="utf-8")
    assert run(f).returncode == 65


def test_unknown_dependency_is_65(tmp_path):
    payload = {"providers": [provider("a", ["ghost"])], "target": "a"}
    f = tmp_path / "input.json"
    f.write_text(json.dumps(payload), encoding="utf-8")
    assert run(f).returncode == 65


def test_unknown_target_is_65(tmp_path):
    payload = {"providers": [provider("a")], "target": "nope"}
    f = tmp_path / "input.json"
    f.write_text(json.dumps(payload), encoding="utf-8")
    assert run(f).returncode == 65


def test_override_for_unknown_provider_is_65(tmp_path):
    payload = {"providers": [provider("a")], "target": "a", "overrides": {"ghost": 1}}
    f = tmp_path / "input.json"
    f.write_text(json.dumps(payload), encoding="utf-8")
    assert run(f).returncode == 65


def test_providers_must_be_a_list(tmp_path):
    f = tmp_path / "input.json"
    f.write_text(json.dumps({"providers": {"a": {}}, "target": "a"}), encoding="utf-8")
    assert run(f).returncode == 65


def test_usage_error_is_64():
    assert run().returncode == 64


def test_bad_json_is_65(tmp_path):
    f = tmp_path / "input.json"
    f.write_text("{", encoding="utf-8")
    assert run(f).returncode == 65
