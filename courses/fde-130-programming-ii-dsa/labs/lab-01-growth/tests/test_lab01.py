"""Hidden tests for FDE-130 Lab 1 — growth.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "growth.py"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/growth.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def out(*args):
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def count(case, n):
    return json.loads(out("count", case, n))


# --- counting ---------------------------------------------------------------

def test_constant_is_ten_for_any_n():
    for n in (0, 1, 7, 5_000):
        assert count("constant", n) == {"case": "constant", "n": n, "steps": 10}


@pytest.mark.parametrize("n", [0, 1, 9, 400, 1_000])
def test_linear_scan_is_n(n):
    assert count("linear_scan", n)["steps"] == n


@pytest.mark.parametrize("n", [0, 1, 2, 3, 10, 400])
def test_pair_scan_is_choose_two(n):
    assert count("pair_scan", n)["steps"] == n * (n - 1) // 2


@pytest.mark.parametrize("n", [0, 1, 2, 5, 400])
def test_bubble_counts_every_comparison(n):
    assert count("bubble", n)["steps"] == n * (n - 1) // 2


@pytest.mark.parametrize("n,steps", [
    (0, 1), (1, 1), (2, 3), (3, 5), (10, 177), (12, 465), (18, 8_361),
])
def test_fib_naive_call_count(n, steps):
    assert count("fib_naive", n)["steps"] == steps


def test_fib_naive_is_really_recursive_not_memoised():
    # linear-in-n counting would give n+1; exponential counting is the point
    assert count("fib_naive", 20)["steps"] > 10_000


@pytest.mark.parametrize("n,steps", [
    (1, 1), (2, 1), (3, 2), (4, 2), (7, 3), (8, 3), (15, 4), (16, 4), (1000, 9),
])
def test_binary_search_halvings(n, steps):
    assert count("binary_search", n)["steps"] == steps


def test_count_json_key_order():
    line = out("count", "pair_scan", 4).strip()
    assert line == '{"case": "pair_scan", "n": 4, "steps": 6}'


# --- classification ---------------------------------------------------------

@pytest.mark.parametrize("case,expected", [
    ("constant", "constant"),
    ("binary_search", "logarithmic"),
    ("linear_scan", "linear"),
    ("pair_scan", "quadratic"),
    ("bubble", "quadratic"),
    ("fib_naive", "exponential"),
])
def test_classify(case, expected):
    assert out("classify", case).strip() == expected


def test_classify_prints_one_word_only():
    lines = out("classify", "linear_scan").strip().splitlines()
    assert len(lines) == 1
    assert lines[0] in {"constant", "logarithmic", "linear", "quadratic", "exponential"}


# --- table ------------------------------------------------------------------

def test_table_has_four_rows_and_null_first_ratio():
    rows = [json.loads(line) for line in out("table", "pair_scan").splitlines()]
    assert len(rows) == 4
    assert [r["n"] for r in rows] == [100, 200, 400, 800]
    assert rows[0]["ratio"] is None
    assert rows[0]["steps"] == 4950
    assert rows[1]["steps"] == 19900


def test_table_ratios_reflect_quadratic_growth():
    rows = [json.loads(line) for line in out("table", "pair_scan").splitlines()]
    for row in rows[1:]:
        assert 3.8 <= row["ratio"] <= 4.2


def test_table_for_fib_uses_small_sizes():
    rows = [json.loads(line) for line in out("table", "fib_naive").splitlines()]
    assert len(rows) == 4
    assert max(r["n"] for r in rows) <= 20
    assert rows[-1]["ratio"] > 1.4


# --- errors -----------------------------------------------------------------

def test_unknown_case_exits_64_with_clean_stdout():
    for args in (("count", "nope", "10"), ("classify", "nope"), ("table", "nope")):
        proc = run(*args)
        assert proc.returncode == 64
        assert proc.stdout == ""
        assert "unknown case" in proc.stderr


def test_negative_n_exits_65():
    proc = run("count", "linear_scan", "-1")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_fib_above_thirty_exits_65():
    proc = run("count", "fib_naive", "31")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_non_integer_n_exits_2():
    assert run("count", "linear_scan", "many").returncode == 2


def test_missing_arguments_exit_2():
    assert run("count").returncode == 2
    assert run().returncode == 2
