"""Hidden tests for FDE-130 Lab 6 — trees.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "trees.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/trees.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def bst(tmp_path, *lines):
    path = tmp_path / "ops.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    proc = run("bst", path)
    assert proc.returncode == 0, proc.stderr
    return [json.loads(line) for line in proc.stdout.splitlines()]


def topk(k, path):
    proc = run("topk", k, path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


# --- inserts and searches ---------------------------------------------------

def test_insert_and_size(tmp_path):
    rows = bst(tmp_path, "insert 5", "insert 3", "insert 8", "size")
    assert [r["size"] for r in rows] == [1, 2, 3, 3]


def test_duplicate_insert_is_ignored(tmp_path):
    rows = bst(tmp_path, "insert 5", "insert 5", "size", "inorder")
    assert rows[2]["value"] == 1
    assert rows[3]["value"] == [5]


def test_search_hit_and_miss(tmp_path):
    rows = bst(tmp_path, "insert 10", "insert 5", "insert 15",
               "search 5", "search 12", "search 10")
    assert [r["value"] for r in rows[3:]] == [True, False, True]


def test_probes_grow_with_depth(tmp_path):
    rows = bst(tmp_path, "insert 1", "insert 2", "insert 3", "search 3")
    assert rows[-1]["probes"] == 3


# --- traversal, height, min/max ---------------------------------------------

def test_inorder_is_ascending(tmp_path):
    rows = bst(tmp_path, "insert 5", "insert 1", "insert 9", "insert 3", "inorder")
    assert rows[-1]["value"] == [1, 3, 5, 9]


def test_height_of_empty_single_and_chain(tmp_path):
    empty = bst(tmp_path, "height")
    assert empty[0]["value"] == -1

    single = bst(tmp_path, "insert 4", "height")
    assert single[-1]["value"] == 0

    chain = bst(tmp_path, "insert 1", "insert 2", "insert 3", "insert 4",
                "insert 5", "height")
    assert chain[-1]["value"] == 4


def test_min_and_max(tmp_path):
    rows = bst(tmp_path, "min", "max", "insert 4", "insert 2", "insert 9",
               "min", "max")
    assert rows[0]["value"] is None
    assert rows[1]["value"] is None
    assert rows[5]["value"] == 2
    assert rows[6]["value"] == 9


# --- delete -----------------------------------------------------------------

def test_delete_leaf(tmp_path):
    rows = bst(tmp_path, "insert 5", "insert 3", "insert 8", "delete 3",
               "inorder", "size")
    assert rows[3]["value"] is True
    assert rows[4]["value"] == [5, 8]
    assert rows[5]["value"] == 2


def test_delete_node_with_one_child(tmp_path):
    rows = bst(tmp_path, "insert 5", "insert 3", "insert 1", "delete 3",
               "inorder", "size")
    assert rows[4]["value"] == [1, 5]
    assert rows[5]["value"] == 2


def test_delete_node_with_two_children(tmp_path):
    rows = bst(tmp_path, "insert 5", "insert 3", "insert 8", "insert 7",
               "delete 8", "inorder")
    assert rows[-1]["value"] == [3, 5, 7]


def test_delete_root_with_two_children(tmp_path):
    rows = bst(tmp_path, "insert 50", "insert 30", "insert 70", "insert 60",
               "insert 80", "delete 50", "inorder", "size", "search 50")
    assert rows[5]["value"] is True
    assert rows[6]["value"] == [30, 60, 70, 80]
    assert rows[7]["value"] == 4
    assert rows[8]["value"] is False


def test_delete_absent_returns_false(tmp_path):
    rows = bst(tmp_path, "insert 5", "delete 99", "size")
    assert rows[1]["value"] is False
    assert rows[2]["value"] == 1


def test_delete_from_empty_tree(tmp_path):
    rows = bst(tmp_path, "delete 5", "size", "inorder")
    assert rows[0]["value"] is False
    assert rows[1]["value"] == 0
    assert rows[2]["value"] == []


def test_many_deletes_leave_a_valid_tree(tmp_path):
    ops = [f"insert {i}" for i in range(20)]
    ops += [f"delete {i}" for i in range(0, 20, 2)]
    rows = bst(tmp_path, *ops, "inorder", "size")
    assert rows[-2]["value"] == list(range(1, 20, 2))
    assert rows[-1]["value"] == 10


# --- whole fixture ----------------------------------------------------------

def test_fixture_script():
    proc = run("bst", FIX / "ops-bst.txt")
    assert proc.returncode == 0, proc.stderr
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    inorder = [r["value"] for r in rows if r["op"] == "inorder"]
    assert inorder[0] == [20, 30, 40, 50, 60, 70, 80]
    assert inorder[1] == [20, 30, 40, 60, 70, 80]


def test_search_every_value_in_a_random_tree():
    values = [int(v) for v in (FIX / "random.txt").read_text(encoding="utf-8").split()]
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        ops = Path(tmp) / "ops.txt"
        ops.write_text("\n".join(f"insert {v}" for v in values)
                       + "\n" + "\n".join(f"search {v}" for v in values)
                       + "\n" + "\n".join(f"search {v + 10_000}" for v in values[:50])
                       + "\n", encoding="utf-8")
        proc = run("bst", ops)
    assert proc.returncode == 0, proc.stderr
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    searches = [r["value"] for r in rows if r["op"] == "search"]
    assert all(searches[:1000])
    assert not any(searches[1000:])


def test_sorted_input_builds_a_chain():
    path = FIX / "sorted.txt"
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        ops = Path(tmp) / "ops.txt"
        ops.write_text("\n".join(f"insert {i}" for i in range(1, 6)) + "\nheight\n",
                       encoding="utf-8")
        rows = bst(Path(tmp), *[line for line in
                                ops.read_text(encoding="utf-8").splitlines()])
    assert rows[-1]["value"] == 4


# --- topk -------------------------------------------------------------------

def test_topk_basic():
    assert topk(3, FIX / "topk.txt") == {"k": 3, "n": 12, "values": [95, 95, 95]}


def test_topk_keeps_duplicates():
    result = topk(5, FIX / "topk.txt")
    assert result["values"] == [95, 95, 95, 81, 81]


def test_topk_more_than_available():
    result = topk(20, FIX / "topk.txt")
    assert result["n"] == 12
    assert result["values"] == [95, 95, 95, 81, 81, 66, 40, 40, 12, 7, 3, 0]


def test_topk_one():
    assert topk(1, FIX / "topk.txt")["values"] == [95]


def test_topk_matches_full_sort(tmp_path):
    import random
    random.seed(5)
    values = [random.randrange(10_000) for _ in range(500)]
    path = tmp_path / "v.txt"
    path.write_text("\n".join(map(str, values)), encoding="utf-8")
    assert topk(10, path)["values"] == sorted(values, reverse=True)[:10]


def test_topk_empty_file(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("# nothing\n", encoding="utf-8")
    assert topk(4, path) == {"k": 4, "n": 0, "values": []}


def test_topk_large_input():
    result = topk(10, FIX / "large.txt")
    assert len(result["values"]) == 10
    assert result["values"] == sorted(result["values"], reverse=True)


# --- errors -----------------------------------------------------------------

@pytest.mark.parametrize("line", ["insert", "insert x", "search", "frob 1"])
def test_bad_op_line_exits_71(tmp_path, line):
    path = tmp_path / "ops.txt"
    path.write_text(f"insert 1\n{line}\n", encoding="utf-8")
    proc = run("bst", path)
    assert proc.returncode == 71
    assert proc.stdout == ""
    assert "line 2" in proc.stderr


def test_missing_file_exits_65(tmp_path):
    assert run("bst", tmp_path / "nope.txt").returncode == 65
    assert run("topk", 3, tmp_path / "nope.txt").returncode == 65


@pytest.mark.parametrize("k", ["0", "-2", "ten"])
def test_bad_k_exits_65(k):
    proc = run("topk", k, FIX / "topk.txt")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_missing_arguments_exit_2():
    assert run().returncode == 2
    assert run("bst").returncode == 2
    assert run("topk", 3).returncode == 2
