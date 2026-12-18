"""Hidden tests for FDE-130 Lab 4 — hashmap.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "hashmap.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/hashmap.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def run_ops(tmp_path, *lines, capacity=None, command="run"):
    path = tmp_path / "ops.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    args = [command, path]
    if capacity is not None:
        args += ["--capacity", capacity]
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return [json.loads(line) for line in proc.stdout.splitlines()]


def last(rows):
    return rows[-1]


# --- basic semantics --------------------------------------------------------

def test_put_then_get(tmp_path):
    rows = run_ops(tmp_path, "put a 7", "get a")
    assert last(rows)["value"] == 7
    assert last(rows)["size"] == 1


def test_get_absent_returns_null(tmp_path):
    rows = run_ops(tmp_path, "put a 7", "get b")
    assert last(rows)["value"] is None
    assert last(rows)["size"] == 1


def test_overwrite_keeps_size_and_reports_probes(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "put a 2", "get a")
    assert rows[1]["size"] == 1
    assert rows[1]["probes"] >= 1
    assert last(rows)["value"] == 2


def test_delete_returns_value_and_removes(tmp_path):
    rows = run_ops(tmp_path, "put a 5", "delete a", "get a", "size")
    assert rows[1]["value"] == 5
    assert rows[2]["value"] is None
    assert last(rows)["value"] == 0


def test_delete_absent_returns_null(tmp_path):
    rows = run_ops(tmp_path, "put a 5", "delete zzz")
    assert rows[1]["value"] is None
    assert rows[1]["size"] == 1


def test_negative_values_round_trip(tmp_path):
    rows = run_ops(tmp_path, "put t -42", "get t")
    assert last(rows)["value"] == -42


def test_json_key_order(tmp_path):
    rows = run_ops(tmp_path, "put a 1")
    line = json.dumps(rows[0])
    assert line.startswith('{"line": 1, "op": "put", "value": null, "size": 1, '
                           '"capacity": 4, "probes": 1}')


# --- labels, dump, size -----------------------------------------------------

def test_size_and_capacity_ops(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "put b 2", "size", "capacity")
    assert rows[2]["value"] == 2
    assert rows[3]["value"] == 4


def test_dump_has_one_slot_per_capacity(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "dump")
    assert len(last(rows)["value"]) == 4


def test_dump_shows_entry_shape(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "dump")
    entries = [s for s in last(rows)["value"] if isinstance(s, dict)]
    assert entries == [{"key": "a", "value": 1}]


def test_dump_shows_tombstone_after_delete(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "delete a", "dump")
    assert "tombstone" in last(rows)["value"]
    assert {"key": "a", "value": 1} not in last(rows)["value"]


# --- resizing ---------------------------------------------------------------

def test_third_insert_resizes_to_eight(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "put b 2", "put c 3")
    assert [r["capacity"] for r in rows] == [4, 4, 8]


def test_fifth_insert_resizes_to_sixteen(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "put b 2", "put c 3", "put d 4", "put e 5")
    assert [r["capacity"] for r in rows] == [4, 4, 8, 8, 16]


def test_entries_survive_resize(tmp_path):
    ops = [f"put k{i} {i}" for i in range(10)]
    ops += [f"get k{i}" for i in range(10)]
    rows = run_ops(tmp_path, *ops)
    assert [r["value"] for r in rows[10:]] == list(range(10))
    assert last(rows)["size"] == 10


def test_overwrite_does_not_trigger_resize(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "put b 2", "put a 3")
    assert last(rows)["capacity"] == 4


def test_resize_clears_tombstones(tmp_path):
    stats = run_ops(tmp_path, "put a 1", "put b 2", "delete a", "put c 3",
                    "put d 4", command="stats")
    assert stats[0]["tombstones"] == 0
    assert stats[0]["capacity"] == 8


# --- collisions and tombstones ---------------------------------------------

def test_collision_costs_more_probes(tmp_path):
    rows = run_ops(tmp_path, "put alpha 1", "put theta 2", "get alpha", "get theta",
                   capacity=16)
    assert rows[0]["probes"] == 1
    assert rows[1]["probes"] == 2
    assert rows[2]["value"] == 1
    assert rows[3]["value"] == 2


def test_tombstone_does_not_hide_a_later_key(tmp_path):
    rows = run_ops(tmp_path, "put alpha 1", "put theta 2", "delete alpha",
                   "get theta", capacity=16)
    assert last(rows)["value"] == 2
    assert last(rows)["probes"] == 2


def test_tombstone_is_reused_by_the_next_insert(tmp_path):
    stats = run_ops(tmp_path, "put alpha 1", "delete alpha", "put theta 2",
                    "get theta", command="stats", capacity=16)
    assert stats[0]["tombstones"] == 0
    assert stats[0]["size"] == 1


def test_delete_then_reinsert_same_key(tmp_path):
    rows = run_ops(tmp_path, "put a 1", "delete a", "put a 9", "get a")
    assert last(rows)["value"] == 9
    assert last(rows)["size"] == 1


def test_many_keys_with_deletes_stay_consistent(tmp_path):
    ops = [f"put k{i} {i}" for i in range(20)]
    ops += [f"delete k{i}" for i in range(0, 20, 2)]
    ops += [f"get k{i}" for i in range(20)]
    rows = run_ops(tmp_path, *ops, capacity=64)
    gets = [r["value"] for r in rows[-20:]]
    assert gets == [None if i % 2 == 0 else i for i in range(20)]
    assert last(rows)["size"] == 10


# --- stats ------------------------------------------------------------------

def test_stats_shape(tmp_path):
    stats = run_ops(tmp_path, "put a 1", "get a", "get b", command="stats")
    assert set(stats[0]) == {"size", "capacity", "tombstones", "max_probes"}
    assert stats[0]["size"] == 1
    assert stats[0]["max_probes"] >= 1


def test_stats_counts_tombstones(tmp_path):
    stats = run_ops(tmp_path, "put a 1", "put b 2", "delete a", command="stats")
    assert stats[0]["tombstones"] == 1
    assert stats[0]["size"] == 1


# --- errors -----------------------------------------------------------------

def test_missing_file_exits_65(tmp_path):
    proc = run("run", tmp_path / "nope.txt")
    assert proc.returncode == 65
    assert proc.stdout == ""


@pytest.mark.parametrize("capacity", ["0", "-4", "many"])
def test_bad_capacity_exits_65(tmp_path, capacity):
    path = tmp_path / "ops.txt"
    path.write_text("put a 1\n", encoding="utf-8")
    proc = run("run", path, "--capacity", capacity)
    assert proc.returncode == 65
    assert proc.stdout == ""


@pytest.mark.parametrize("line", ["put a", "put a b", "get", "delete", "frobnicate a"])
def test_bad_line_exits_71(tmp_path, line):
    path = tmp_path / "ops.txt"
    path.write_text(f"put ok 1\n{line}\n", encoding="utf-8")
    proc = run("run", path)
    assert proc.returncode == 71
    assert proc.stdout == ""
    assert "line 2" in proc.stderr


def test_missing_arguments_exit_2():
    assert run().returncode == 2
    assert run("run").returncode == 2


def test_fixture_collide_runs():
    proc = run("run", LAB / "fixtures" / "ops-collide.txt", "--capacity", "16")
    assert proc.returncode == 0, proc.stderr
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    assert rows[-1]["size"] == 3
    assert "tombstone" in rows[-3]["value"]
