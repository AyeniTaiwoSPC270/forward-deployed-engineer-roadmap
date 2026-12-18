"""Hidden tests for FDE-130 Lab 2 — vec.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "vec.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/vec.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def run_ops(tmp_path, *lines):
    path = tmp_path / "ops.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    proc = run("run", path)
    assert proc.returncode == 0, proc.stderr
    return [json.loads(line) for line in proc.stdout.splitlines()]


def growth(n):
    proc = run("growth", n)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


# --- growth -----------------------------------------------------------------

@pytest.mark.parametrize("n,reallocations,capacity", [
    (0, 0, 1), (1, 0, 1), (2, 1, 2), (3, 2, 4), (5, 3, 8),
    (1000, 10, 1024), (1024, 10, 1024), (1025, 11, 2048),
])
def test_growth_reallocations(n, reallocations, capacity):
    assert growth(n) == {"n": n, "pushes": n, "reallocations": reallocations,
                         "capacity": capacity}


# --- capacity on the operations themselves ----------------------------------

def test_push_capacity_sequence(tmp_path):
    rows = run_ops(tmp_path, *["push 1"] * 5)
    assert [r["cap"] for r in rows] == [1, 2, 4, 4, 8]
    assert [r["len"] for r in rows] == [1, 2, 3, 4, 5]


def test_capacity_is_reported_after_the_operation(tmp_path):
    rows = run_ops(tmp_path, "push 1", "push 2", "push 3", "cap")
    assert rows[-1]["value"] == 4


def test_shrink_at_quarter_full(tmp_path):
    rows = run_ops(tmp_path, *["push 7"] * 4, "cap", "pop", "cap", "pop", "cap")
    caps = [r["value"] for r in rows if r["op"] == "cap"]
    assert caps == [4, 4, 4]          # 4 -> 3 (12 > 4) -> 2 (8 > 4)


def test_shrink_needs_four_times(tmp_path):
    rows = run_ops(tmp_path, *["push 7"] * 8, *["pop"] * 5, "cap")
    assert rows[-1]["value"] == 8     # len 3, cap 8: 12 > 8, no shrink


def test_shrink_floor_is_one(tmp_path):
    rows = run_ops(tmp_path, *["push 7"] * 3, *["pop"] * 3, "cap")
    assert rows[-1]["value"] == 1


# --- elements ---------------------------------------------------------------

def test_get_and_set(tmp_path):
    rows = run_ops(tmp_path, "push 10", "push 20", "set 1 99", "get 1", "items")
    assert rows[3]["value"] == 99
    assert rows[4]["value"] == [10, 99]


def test_insert_at_front_and_middle(tmp_path):
    rows = run_ops(tmp_path, "push 2", "push 3", "insert 0 1", "insert 2 25", "items")
    assert rows[-1]["value"] == [1, 2, 25, 3]


def test_insert_at_end_is_allowed(tmp_path):
    rows = run_ops(tmp_path, "push 1", "push 2", "insert 2 3", "items")
    assert rows[-1]["value"] == [1, 2, 3]


def test_insert_grows_when_full(tmp_path):
    rows = run_ops(tmp_path, "push 1", "push 2", "insert 0 0")
    assert rows[-1]["cap"] == 4
    assert rows[-1]["len"] == 3


def test_delete_shifts_left(tmp_path):
    rows = run_ops(tmp_path, "push 1", "push 2", "push 3", "delete 1", "items")
    assert rows[-1]["value"] == [1, 3]


def test_find_returns_first_index(tmp_path):
    rows = run_ops(tmp_path, "push 5", "push 7", "push 5", "find 5", "find 7", "find 9")
    assert [rows[3]["value"], rows[4]["value"], rows[5]["value"]] == [0, 1, -1]


def test_find_after_delete(tmp_path):
    rows = run_ops(tmp_path, "push 1", "push 2", "push 3", "delete 0", "find 2", "find 1")
    assert [rows[4]["value"], rows[5]["value"]] == [0, -1]


def test_pop_returns_last(tmp_path):
    rows = run_ops(tmp_path, "push 4", "push 8", "pop", "len")
    assert rows[2]["value"] == 8
    assert rows[3]["value"] == 1


def test_items_never_shows_empty_slots(tmp_path):
    rows = run_ops(tmp_path, "push 1", "items")
    assert rows[1]["value"] == [1]


def test_line_numbers_skip_comments_and_blanks(tmp_path):
    rows = run_ops(tmp_path, "# comment", "", "push 1", "", "len")
    assert [r["line"] for r in rows] == [3, 5]


def test_fixture_script(tmp_path):
    proc = run("run", LAB / "fixtures" / "ops-basic.txt")
    assert proc.returncode == 0, proc.stderr
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    assert rows[-1] == {"line": 21, "op": "items", "value": [], "len": 0, "cap": 1}


# --- errors -----------------------------------------------------------------

@pytest.mark.parametrize("line", ["pop", "get 0", "get -1", "delete 0", "set 0 1"])
def test_out_of_range_exits_70_with_clean_stdout(tmp_path, line):
    path = tmp_path / "ops.txt"
    path.write_text(f"{line}\n", encoding="utf-8")
    proc = run("run", path)
    assert proc.returncode == 70
    assert proc.stdout == ""
    assert proc.stderr.strip()


def test_get_past_end_exits_70(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("push 1\nget 2\n", encoding="utf-8")
    proc = run("run", path)
    assert proc.returncode == 70
    assert proc.stdout == ""


@pytest.mark.parametrize("line", ["frobnicate 1", "push", "push 1 2", "get", "push x"])
def test_bad_line_exits_71_and_names_the_line(tmp_path, line):
    path = tmp_path / "ops.txt"
    path.write_text(f"push 1\n# note\n{line}\n", encoding="utf-8")
    proc = run("run", path)
    assert proc.returncode == 71
    assert proc.stdout == ""
    assert "line 3" in proc.stderr


def test_deferred_output_means_no_partial_stdout(tmp_path):
    path = tmp_path / "ops.txt"
    path.write_text("push 1\npush 2\npop\npop\npop\n", encoding="utf-8")
    proc = run("run", path)
    assert proc.returncode == 70
    assert proc.stdout == ""


def test_missing_file_exits_65(tmp_path):
    proc = run("run", tmp_path / "nope.txt")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_negative_growth_exits_65():
    proc = run("growth", "-3")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_missing_arguments_exit_2():
    assert run().returncode == 2
    assert run("run").returncode == 2
