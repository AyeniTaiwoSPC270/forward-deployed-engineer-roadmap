"""Hidden tests for FDE-130 Lab 5 — sorts.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "sorts.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/sorts.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def sorted_json(algo, path):
    proc = run(algo, path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def records_of(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if text and not text.startswith("#"):
            value, tag = text.split()
            out.append((int(value), tag))
    return out


def write_records(tmp_path, pairs):
    path = tmp_path / "recs.txt"
    path.write_text("\n".join(f"{v} {t}" for v, t in pairs) + "\n", encoding="utf-8")
    return path


ALL = ["insertion", "merge", "quick"]


# --- correctness ------------------------------------------------------------

@pytest.mark.parametrize("algo", ALL)
def test_sorts_the_fixture(algo):
    result = sorted_json(algo, FIX / "records.txt")
    expected = sorted(v for v, _ in records_of(FIX / "records.txt"))
    assert result["values"] == expected
    assert result["n"] == 12
    assert result["algo"] == algo


@pytest.mark.parametrize("algo", ALL)
def test_handles_negatives_and_duplicates(tmp_path, algo):
    pairs = [(3, "a"), (-1, "b"), (3, "c"), (0, "d"), (-1, "e")]
    result = sorted_json(algo, write_records(tmp_path, pairs))
    assert result["values"] == [-1, -1, 0, 3, 3]


@pytest.mark.parametrize("algo", ALL)
def test_single_record_and_empty(tmp_path, algo):
    one = sorted_json(algo, write_records(tmp_path, [(5, "x")]))
    assert one["values"] == [5] and one["n"] == 1

    empty_path = tmp_path / "empty.txt"
    empty_path.write_text("# nothing\n\n", encoding="utf-8")
    empty = sorted_json(algo, empty_path)
    assert empty == {"algo": algo, "n": 0, "comparisons": 0, "moves": 0,
                     "values": [], "tags": []}


@pytest.mark.parametrize("algo", ALL)
def test_large_random_matches_python(algo, tmp_path):
    import random
    random.seed(11)
    pairs = [(random.randrange(50), f"r{i}") for i in range(400)]
    result = sorted_json(algo, write_records(tmp_path, pairs))
    assert result["values"] == sorted(v for v, _ in pairs)


# --- stability --------------------------------------------------------------

@pytest.mark.parametrize("algo", ["insertion", "merge"])
def test_stable_sorts_keep_input_order_of_equal_values(algo):
    result = sorted_json(algo, FIX / "records.txt")
    expected = [tag for _, tag in sorted(records_of(FIX / "records.txt"),
                                         key=lambda rec: rec[0])]
    assert result["tags"] == expected


@pytest.mark.parametrize("algo", ["insertion", "merge"])
def test_stability_on_all_equal_input(algo):
    result = sorted_json(algo, FIX / "equal.txt")
    assert result["tags"] == [f"e{i:02d}" for i in range(50)]


def test_quick_preserves_every_record():
    result = sorted_json("quick", FIX / "records.txt")
    assert sorted(result["tags"]) == sorted(tag for _, tag in records_of(FIX / "records.txt"))


# --- counts -----------------------------------------------------------------

def test_insertion_on_reversed_is_exactly_n_choose_two():
    result = sorted_json("insertion", FIX / "reversed.txt")
    assert result["comparisons"] == 100 * 99 // 2


def test_insertion_on_all_equal_is_n_minus_one():
    result = sorted_json("insertion", FIX / "equal.txt")
    assert result["comparisons"] == 49


@pytest.mark.parametrize("algo", ["insertion", "merge"])
def test_moves_at_least_n_minus_one(algo):
    for name in ("records.txt", "reversed.txt", "equal.txt"):
        result = sorted_json(algo, FIX / name)
        assert result["moves"] >= result["n"] - 1


def test_merge_on_sorted_is_below_n_log_n():
    result = sorted_json("merge", FIX / "sorted.txt")
    n = result["n"]
    assert result["comparisons"] < n * (n.bit_length())
    assert result["comparisons"] > n


def test_quick_three_way_makes_no_moves_on_equal_input():
    result = sorted_json("quick", FIX / "equal.txt")
    assert result["moves"] == 0
    assert result["comparisons"] == 50


def test_quick_is_not_quadratic_on_sorted_input():
    result = sorted_json("quick", FIX / "sorted5k.txt")
    assert result["comparisons"] < 20 * 5000
    assert result["values"] == sorted(result["values"])


def test_quick_survives_adversarial_inputs(tmp_path):
    n = 5000
    for pairs in ([(i, f"s{i}") for i in range(n)],
                  [(i, f"r{i}") for i in range(n - 1, -1, -1)],
                  [(1, f"e{i}") for i in range(n)]):
        result = sorted_json("quick", write_records(tmp_path, pairs))
        assert result["n"] == n
        assert result["values"] == sorted(result["values"])


# --- compare ----------------------------------------------------------------

def test_compare_prints_three_lines_in_order():
    proc = run("compare", FIX / "records.txt")
    assert proc.returncode == 0, proc.stderr
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    assert [r["algo"] for r in rows] == ALL
    assert rows[0]["values"] == rows[1]["values"] == rows[2]["values"]


def test_compare_counts_differ_between_algorithms():
    rows = [json.loads(line) for line in
            run("compare", FIX / "reversed.txt").stdout.splitlines()]
    assert rows[0]["comparisons"] != rows[1]["comparisons"]


# --- errors -----------------------------------------------------------------

def test_missing_file_exits_65(tmp_path):
    proc = run("merge", tmp_path / "nope.txt")
    assert proc.returncode == 65
    assert proc.stdout == ""


@pytest.mark.parametrize("line", ["12", "12 a b", "x a"])
def test_malformed_line_exits_71(tmp_path, line):
    path = tmp_path / "bad.txt"
    path.write_text(f"1 ok\n{line}\n", encoding="utf-8")
    proc = run("merge", path)
    assert proc.returncode == 71
    assert proc.stdout == ""
    assert "line 2" in proc.stderr


def test_unknown_command_exits_2():
    assert run("shuffle", FIX / "records.txt").returncode == 2


def test_missing_arguments_exit_2():
    assert run().returncode == 2
    assert run("merge").returncode == 2
