"""Hidden tests for FDE-210 Lab 3 — effects.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "effects.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/effects.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def sched(tmp_path, deps, renders, reads=None, strict=False):
    path = tmp_path / "input.json"
    data = {"deps": deps, "renders": [{"values": v} for v in renders],
            "reads": reads or [], "strictMode": strict}
    path.write_text(json.dumps(data), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def ops(out):
    return [(o["op"], o["render"]) for o in out["ops"]]


def test_empty_deps_runs_once_then_cleans_up(tmp_path):
    out = sched(tmp_path, [], [{"a": 1}, {"a": 2}, {"a": 3}])
    assert ops(out) == [("run", 0), ("cleanup", 2)]
    assert out["runs"] == 1 and out["cleanups"] == 1


def test_no_deps_runs_after_every_render(tmp_path):
    out = sched(tmp_path, None, [{"a": 1}, {"a": 1}, {"a": 2}])
    assert ops(out) == [("run", 0), ("cleanup", 1), ("run", 1),
                        ("cleanup", 2), ("run", 2), ("cleanup", 2)]
    assert out["runs"] == 3 and out["cleanups"] == 3


def test_unchanged_dependency_does_not_re_run(tmp_path):
    out = sched(tmp_path, ["a"], [{"a": 1, "b": 1}, {"a": 1, "b": 2}])
    assert ops(out) == [("run", 0), ("cleanup", 1)]
    assert out["runs"] == 1


def test_changed_dependency_cleans_up_then_runs(tmp_path):
    out = sched(tmp_path, ["a"], [{"a": 1}, {"a": 2}])
    assert ops(out) == [("run", 0), ("cleanup", 1), ("run", 1), ("cleanup", 1)]
    assert out["cleanups"] == 2


def test_only_listed_dependencies_are_compared(tmp_path):
    out = sched(tmp_path, ["a"], [{"a": 1, "b": 1}, {"a": 1, "b": 99}, {"a": 2, "b": 99}])
    assert out["runs"] == 2


def test_multi_dependency_change_is_detected(tmp_path):
    out = sched(tmp_path, ["a", "b"], [{"a": 1, "b": 1}, {"a": 1, "b": 2}])
    assert out["runs"] == 2


def test_deep_equality_for_object_dependencies(tmp_path):
    out = sched(tmp_path, ["o"], [{"o": {"x": [1, 2]}}, {"o": {"x": [1, 2]}}])
    assert out["runs"] == 1


def test_key_order_does_not_change_equality(tmp_path):
    out = sched(tmp_path, ["o"], [{"o": {"x": 1, "y": 2}}, {"o": {"y": 2, "x": 1}}])
    assert out["runs"] == 1


def test_strict_mode_double_invokes_the_mount_effect(tmp_path):
    out = sched(tmp_path, [], [{"a": 1}, {"a": 1}], strict=True)
    assert ops(out) == [("run", 0), ("cleanup", 0), ("run", 0), ("cleanup", 1)]
    assert out["runs"] == 2


def test_strict_mode_does_not_double_invoke_updates(tmp_path):
    out = sched(tmp_path, ["a"], [{"a": 1}, {"a": 2}], strict=True)
    assert out["runs"] == 3
    assert ops(out)[:3] == [("run", 0), ("cleanup", 0), ("run", 0)]


def test_missing_dependency_is_warned(tmp_path):
    out = sched(tmp_path, ["a"], [{"a": 1, "b": 2}], reads=["a", "b"])
    assert out["warnings"] == [{"code": "missing-dependency", "dep": "b", "render": 0}]


def test_warning_repeats_for_each_render(tmp_path):
    out = sched(tmp_path, [], [{"b": 1}, {"b": 2}], reads=["b"])
    assert [w["render"] for w in out["warnings"]] == [0, 1]


def test_no_array_produces_no_warning(tmp_path):
    out = sched(tmp_path, None, [{"b": 1}], reads=["b"])
    assert out["warnings"] == []


def test_empty_deps_warns_about_every_read(tmp_path):
    out = sched(tmp_path, [], [{"a": 1}], reads=["a"])
    assert out["warnings"][0]["dep"] == "a"


def test_missing_value_for_a_dependency_is_an_input_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"deps": ["a"], "renders": [{"values": {"b": 1}}]}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "a" in proc.stderr


def test_duplicate_dependency_is_an_input_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"deps": ["a", "a"], "renders": [{"values": {"a": 1}}]}),
                    encoding="utf-8")
    assert run(path).returncode == 65


def test_renders_must_not_be_empty(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"deps": [], "renders": []}), encoding="utf-8")
    assert run(path).returncode == 65


def test_usage_error_without_arguments():
    assert run().returncode == 64
