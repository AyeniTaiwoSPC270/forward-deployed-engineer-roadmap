"""Hidden tests for FDE-130 Lab 3 — buffers.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "buffers.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/buffers.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def run_ops(tmp_path, mode, *lines, capacity=None):
    path = tmp_path / "ops.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    args = (mode, capacity, path) if capacity is not None else (mode, path)
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return [json.loads(line) for line in proc.stdout.splitlines()]


def values(rows, op):
    return [r["value"] for r in rows if r["op"] == op]


# --- stack ------------------------------------------------------------------

def test_stack_is_lifo(tmp_path):
    rows = run_ops(tmp_path, "stack", "push 1", "push 2", "push 3",
                   "pop", "pop", "pop")
    assert values(rows, "pop") == [3, 2, 1]


def test_stack_dump_is_top_first(tmp_path):
    rows = run_ops(tmp_path, "stack", "push 1", "push 2", "dump")
    assert rows[-1]["value"] == [2, 1]


def test_stack_peek_does_not_pop(tmp_path):
    rows = run_ops(tmp_path, "stack", "push 9", "peek", "size")
    assert rows[1]["value"] == 9
    assert rows[2]["value"] == 1


def test_stack_cap_is_minus_one(tmp_path):
    rows = run_ops(tmp_path, "stack", "push 1", "cap")
    assert rows[-1]["value"] == -1


def test_stack_empty_pop_exits_70(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("push 1\npop\npop\n", encoding="utf-8")
    proc = run("stack", path)
    assert proc.returncode == 70
    assert proc.stdout == ""


def test_stack_empty_peek_exits_70(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("peek\n", encoding="utf-8")
    assert run("stack", path).returncode == 70


# --- queue ------------------------------------------------------------------

def test_queue_is_fifo(tmp_path):
    rows = run_ops(tmp_path, "queue", "enqueue 1", "enqueue 2", "enqueue 3",
                   "dequeue", "dequeue", "dequeue")
    assert values(rows, "dequeue") == [1, 2, 3]


def test_queue_dump_is_oldest_first(tmp_path):
    rows = run_ops(tmp_path, "queue", "enqueue 1", "enqueue 2", "dump")
    assert rows[-1]["value"] == [1, 2]


def test_queue_peek_reads_front(tmp_path):
    rows = run_ops(tmp_path, "queue", "enqueue 4", "enqueue 5", "peek", "size")
    assert rows[2]["value"] == 4
    assert rows[3]["value"] == 2


def test_queue_interleaved(tmp_path):
    rows = run_ops(tmp_path, "queue", "enqueue 1", "enqueue 2", "dequeue",
                   "enqueue 3", "dump")
    assert rows[-1]["value"] == [2, 3]


def test_queue_empty_dequeue_exits_70(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("enqueue 1\ndequeue\ndequeue\n", encoding="utf-8")
    proc = run("queue", path)
    assert proc.returncode == 70
    assert proc.stdout == ""


# --- ring -------------------------------------------------------------------

def test_ring_fills_to_capacity(tmp_path):
    rows = run_ops(tmp_path, "ring", "put 1", "put 2", "put 3", "dump",
                   "size", "cap", capacity=3)
    assert rows[3]["value"] == [1, 2, 3]
    assert rows[4]["value"] == 3
    assert rows[5]["value"] == 3


def test_ring_put_when_full_returns_displaced_value(tmp_path):
    rows = run_ops(tmp_path, "ring", "put 1", "put 2", "put 3", "put 4",
                   "dump", capacity=3)
    assert rows[3]["value"] == 1
    assert rows[3]["size"] == 3
    assert rows[4]["value"] == [2, 3, 4]


def test_ring_size_never_exceeds_capacity(tmp_path):
    rows = run_ops(tmp_path, "ring", *["put 8"] * 20, capacity=4)
    assert all(r["size"] <= 4 for r in rows)
    assert rows[-1]["size"] == 4


def test_ring_dump_after_wrap(tmp_path):
    rows = run_ops(tmp_path, "ring", "put 1", "put 2", "put 3", "get", "put 4",
                   "dump", capacity=3)
    assert rows[3]["value"] == 1
    assert rows[4]["value"] is None
    assert rows[5]["value"] == [2, 3, 4]


def test_ring_dump_after_many_wraps(tmp_path):
    ops = [f"put {i}" for i in range(10)]
    rows = run_ops(tmp_path, "ring", *ops, "dump", capacity=3)
    assert rows[-1]["value"] == [7, 8, 9]


def test_ring_drain_and_refill(tmp_path):
    rows = run_ops(tmp_path, "ring", *["put 5"] * 3, *["get"] * 2,
                   "dump", "put 6", "dump", capacity=3)
    dumps = values(rows, "dump")
    assert dumps == [[5], [5, 6]]


def test_ring_get_on_empty_exits_70(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("put 1\nget\nget\n", encoding="utf-8")
    proc = run("ring", 2, path)
    assert proc.returncode == 70
    assert proc.stdout == ""


@pytest.mark.parametrize("capacity", [0, -1])
def test_ring_rejects_non_positive_capacity(tmp_path, capacity):
    path = tmp_path / "ops.txt"
    path.write_text("put 1\n", encoding="utf-8")
    proc = run("ring", capacity, path)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_ring_rejects_non_numeric_capacity(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("put 1\n", encoding="utf-8")
    assert run("ring", "three", path).returncode == 65


# --- shared behaviour -------------------------------------------------------

def test_line_numbers_skip_comments(tmp_path):
    rows = run_ops(tmp_path, "stack", "# note", "", "push 1", "size")
    assert [r["line"] for r in rows] == [3, 4]


def test_mode_specific_op_is_rejected(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("enqueue 1\n", encoding="utf-8")
    proc = run("stack", path)
    assert proc.returncode == 71
    assert "line 1" in proc.stderr
    assert proc.stdout == ""


def test_unknown_op_exits_71(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("push 1\nfrobnicate\n", encoding="utf-8")
    proc = run("stack", path)
    assert proc.returncode == 71
    assert "line 2" in proc.stderr


@pytest.mark.parametrize("line", ["push", "push 1 2", "push x"])
def test_malformed_line_exits_71(tmp_path, line):
    path = tmp_path / "ops.txt"
    path.write_text(f"{line}\n", encoding="utf-8")
    proc = run("stack", path)
    assert proc.returncode == 71
    assert proc.stdout == ""


def test_missing_file_exits_65(tmp_path):
    proc = run("stack", tmp_path / "nope.txt")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_missing_arguments_exit_2():
    assert run().returncode == 2
    assert run("stack").returncode == 2
    assert run("ring", 3).returncode == 2


def test_fixtures_run():
    for mode, capacity in (("stack", None), ("queue", None), ("ring", 3)):
        args = (mode, capacity, LAB / "fixtures" / f"ops-{mode}.txt") if capacity \
            else (mode, LAB / "fixtures" / f"ops-{mode}.txt")
        proc = run(*args)
        assert proc.returncode == 0, proc.stderr
        rows = [json.loads(line) for line in proc.stdout.splitlines()]
        assert rows, "expected output"
