"""Hidden tests for FDE-210 Lab 2 — reconcile.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "reconcile.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/reconcile.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def rec(tmp_path, prev, next_):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"prev": prev, "next": next_}), encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def node(type_, key=None, state=None, props=None):
    return {"type": type_, "key": key, "state": state or {}, "props": props or {}}


def states(out):
    return [c["state"] for c in out["children"]]


def test_empty_to_empty(tmp_path):
    out = rec(tmp_path, [], [])
    assert out == {"children": [], "mounted": [], "unmounted": [], "updated": [], "warnings": []}


def test_mount_uses_the_next_state(tmp_path):
    out = rec(tmp_path, [], [node("Row", "a", {"note": "draft"})])
    assert out["mounted"] == ["a"]
    assert states(out) == [{"note": "draft"}]


def test_same_type_same_key_keeps_prev_state(tmp_path):
    prev = [node("Row", "a", {"note": "typed"})]
    nxt = [node("Row", "a", {"note": "ignored"})]
    out = rec(tmp_path, prev, nxt)
    assert states(out) == [{"note": "typed"}]
    assert out["mounted"] == [] and out["unmounted"] == []


def test_changed_props_are_reported_as_updated(tmp_path):
    prev = [node("Row", "a", {"n": 1}, {"label": "one"})]
    nxt = [node("Row", "a", {}, {"label": "two"})]
    out = rec(tmp_path, prev, nxt)
    assert out["updated"] == ["a"]
    assert out["children"][0]["props"] == {"label": "two"}


def test_unchanged_props_are_not_updated(tmp_path):
    prev = [node("Row", "a", {}, {"label": "one"})]
    nxt = [node("Row", "a", {}, {"label": "one"})]
    assert rec(tmp_path, prev, nxt)["updated"] == []


def test_different_type_at_the_same_key_resets_state(tmp_path):
    prev = [node("Row", "a", {"note": "typed"})]
    nxt = [node("Editor", "a", {})]
    out = rec(tmp_path, prev, nxt)
    assert out["children"][0]["type"] == "Editor"
    assert states(out) == [{}]
    assert "a" in out["mounted"]


def test_keyed_reorder_preserves_state(tmp_path):
    prev = [node("Row", "a", {"n": 1}), node("Row", "b", {"n": 2})]
    nxt = [node("Row", "b", {}), node("Row", "a", {})]
    out = rec(tmp_path, prev, nxt)
    assert states(out) == [{"n": 2}, {"n": 1}]
    assert out["mounted"] == [] and out["unmounted"] == []


def test_keyed_prepend_preserves_state(tmp_path):
    prev = [node("Row", "a", {"n": 1})]
    nxt = [node("Row", "new", {}), node("Row", "a", {})]
    out = rec(tmp_path, prev, nxt)
    assert out["mounted"] == ["new"]
    assert states(out) == [{}, {"n": 1}]


def test_unkeyed_prepend_shifts_state_by_position(tmp_path):
    prev = [node("Row", None, {"n": 1}), node("Row", None, {"n": 2})]
    nxt = [node("Row", None, {}), node("Row", None, {}), node("Row", None, {})]
    out = rec(tmp_path, prev, nxt)
    assert states(out) == [{"n": 1}, {"n": 2}, {}]
    assert out["mounted"] == ["#2"]


def test_removal_is_unmounted(tmp_path):
    prev = [node("Row", "a", {}), node("Row", "b", {})]
    nxt = [node("Row", "b", {})]
    out = rec(tmp_path, prev, nxt)
    assert out["unmounted"] == ["a"]
    assert len(out["children"]) == 1


def test_replaced_type_counts_as_unmount_and_mount(tmp_path):
    prev = [node("Row", "a", {"n": 1})]
    nxt = [node("Empty", "a", {})]
    out = rec(tmp_path, prev, nxt)
    assert out["unmounted"] == ["a"] or "a" in out["mounted"]
    assert states(out) == [{}]


def test_mixed_keys_warn(tmp_path):
    nxt = [node("Row", "a", {}), node("Row", None, {})]
    out = rec(tmp_path, [node("Row", "a", {})], nxt)
    assert any("mixed" in w for w in out["warnings"])


def test_duplicate_keys_are_an_input_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"prev": [], "next": [node("Row", "a"), node("Row", "a")]}),
                    encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert "duplicate" in proc.stderr


def test_key_must_be_a_string_or_null(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"prev": [], "next": [{"type": "Row", "key": 1}]}), encoding="utf-8")
    assert run(path).returncode == 65


def test_missing_prev_or_next_is_an_input_error(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"prev": []}), encoding="utf-8")
    assert run(path).returncode == 65


def test_usage_error_without_arguments():
    assert run().returncode == 64


def test_state_must_be_an_object(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps({"prev": [], "next": [{"type": "Row", "state": 3}]}), encoding="utf-8")
    assert run(path).returncode == 65
