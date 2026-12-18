"""Hidden tests for FDE-200 Lab 6 — events.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "events.py"
FIX = LAB / "fixtures"

NODES = {"root": {"parent": None}, "list": {"parent": "root"}, "row": {"parent": "list"},
         "button": {"parent": "row"}}


def run(*args):
    assert SCRIPT.is_file(), "expected submission/events.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def result(path):
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def write(tmp_path, listeners, target="button", name="input.json"):
    path = tmp_path / name
    path.write_text(json.dumps({"nodes": NODES, "listeners": listeners, "target": target}),
                    encoding="utf-8")
    return path


def test_capture_then_target_then_bubble(tmp_path):
    path = write(tmp_path, [
        {"id": "root-bubble", "node": "root", "phase": "bubble", "order": 1},
        {"id": "root-capture", "node": "root", "phase": "capture", "order": 1},
        {"id": "button", "node": "button", "phase": "bubble", "order": 1},
        {"id": "list-bubble", "node": "list", "phase": "bubble", "order": 1},
        {"id": "list-capture", "node": "list", "phase": "capture", "order": 1},
    ])
    out = result(path)
    assert out["order"] == ["root-capture", "list-capture", "button", "list-bubble", "root-bubble"]


def test_path_is_root_to_target(tmp_path):
    path = write(tmp_path, [])
    assert result(path)["path"] == ["root", "list", "row", "button"]


def test_only_bubble_on_ancestors(tmp_path):
    path = write(tmp_path, [
        {"id": "row", "node": "row", "phase": "bubble", "order": 1},
        {"id": "root", "node": "root", "phase": "bubble", "order": 2},
    ])
    assert result(path)["order"] == ["row", "root"]


def test_listener_order_on_same_node(tmp_path):
    path = write(tmp_path, [
        {"id": "second", "node": "button", "order": 2},
        {"id": "first", "node": "button", "order": 1},
    ])
    assert result(path)["order"] == ["first", "second"]


def test_stop_prevents_ancestors(tmp_path):
    path = write(tmp_path, [
        {"id": "button-stop", "node": "button", "stop": True, "order": 1},
        {"id": "row", "node": "row", "order": 1},
        {"id": "root", "node": "root", "order": 1},
    ])
    out = result(path)
    assert out["order"] == ["button-stop"]
    assert out["propagation_stopped"] is True


def test_stop_allows_a_sibling_listener_on_the_same_node(tmp_path):
    path = write(tmp_path, [
        {"id": "first", "node": "button", "stop": True, "order": 1},
        {"id": "second", "node": "button", "order": 2},
        {"id": "row", "node": "row", "order": 1},
    ])
    out = result(path)
    assert out["order"] == ["first", "second"]
    assert out["propagation_stopped"] is True


def test_immediate_stops_the_rest_of_the_node(tmp_path):
    path = write(tmp_path, [
        {"id": "first", "node": "button", "immediate": True, "order": 1},
        {"id": "second", "node": "button", "order": 2},
        {"id": "row", "node": "row", "order": 1},
    ])
    assert result(path)["order"] == ["first"]


def test_prevent_default_does_not_stop_propagation(tmp_path):
    path = write(tmp_path, [
        {"id": "button", "node": "button", "prevent": True, "order": 1},
        {"id": "row", "node": "row", "order": 1},
    ])
    out = result(path)
    assert out["order"] == ["button", "row"]
    assert out["default_prevented"] is True
    assert out["propagation_stopped"] is False


def test_capture_stop_prevents_target(tmp_path):
    path = write(tmp_path, [
        {"id": "root-capture", "node": "root", "phase": "capture", "stop": True, "order": 1},
        {"id": "button", "node": "button", "order": 1},
    ])
    assert result(path)["order"] == ["root-capture"]


def test_no_listeners_gives_empty_order(tmp_path):
    path = write(tmp_path, [])
    out = result(path)
    assert out["order"] == []
    assert out["default_prevented"] is False


def test_defaults_when_flags_absent(tmp_path):
    path = write(tmp_path, [{"id": "only", "node": "button"}])
    out = result(path)
    assert out["order"] == ["only"]
    assert out["propagation_stopped"] is False


def test_unknown_target_is_65(tmp_path):
    path = write(tmp_path, [], target="ghost")
    assert run(path).returncode == 65


def test_unknown_listener_node_is_65(tmp_path):
    path = write(tmp_path, [{"id": "x", "node": "ghost"}])
    assert run(path).returncode == 65


def test_bad_phase_is_65(tmp_path):
    path = write(tmp_path, [{"id": "x", "node": "button", "phase": "middle"}])
    assert run(path).returncode == 65


def test_cycle_in_parents_is_65(tmp_path):
    inner = tmp_path / "cyclic.json"
    inner.write_text(json.dumps({
        "nodes": {"a": {"parent": "b"}, "b": {"parent": "a"}},
        "listeners": [], "target": "a"}), encoding="utf-8")
    assert run(inner).returncode == 65


def test_usage_is_64():
    assert run().returncode == 64
