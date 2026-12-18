"""Hidden tests for FDE-140 Lab 4 — counting.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "counting.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/counting.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def result(*args):
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def write(tmp_path, payload, name="input.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


# --- permutations -----------------------------------------------------------

def test_permutations_podium():
    assert result("permutations", FIX / "podium.json")["value"] == 720


def test_permutations_zero_k(tmp_path):
    path = write(tmp_path, {"n": 5, "k": 0})
    assert result("permutations", path)["value"] == 1


def test_permutations_k_greater_than_n_is_zero(tmp_path):
    path = write(tmp_path, {"n": 3, "k": 5})
    assert result("permutations", path)["value"] == 0


def test_permutations_all_is_factorial(tmp_path):
    path = write(tmp_path, {"n": 6, "k": 6})
    assert result("permutations", path)["value"] == 720


# --- combinations -----------------------------------------------------------

def test_combinations_basic():
    assert result("combinations", FIX / "podium.json")["value"] == 120


def test_combinations_symmetry(tmp_path):
    a = write(tmp_path, {"n": 100, "k": 3}, "a.json")
    b = write(tmp_path, {"n": 100, "k": 97}, "b.json")
    assert result("combinations", a)["value"] == result("combinations", b)["value"]


def test_combinations_k_greater_than_n_is_zero(tmp_path):
    path = write(tmp_path, {"n": 2, "k": 3})
    assert result("combinations", path)["value"] == 0


def test_combinations_of_zero(tmp_path):
    path = write(tmp_path, {"n": 0, "k": 0})
    assert result("combinations", path)["value"] == 1


# --- multiset ---------------------------------------------------------------

def test_banana_arrangements():
    assert result("multiset", FIX / "banana.json")["value"] == 60


def test_multiset_all_distinct(tmp_path):
    path = write(tmp_path, {"counts": [1, 1, 1, 1]})
    assert result("multiset", path)["value"] == 24


def test_multiset_single_group(tmp_path):
    path = write(tmp_path, {"counts": [5]})
    assert result("multiset", path)["value"] == 1


def test_multiset_all_same(tmp_path):
    path = write(tmp_path, {"counts": [4, 4]})
    assert result("multiset", path)["value"] == 70


# --- stars and bars ---------------------------------------------------------

def test_stars_and_bars_jobs():
    assert result("stars_bars", FIX / "stars.json")["value"] == 21


def test_stars_and_bars_min_one():
    assert result("stars_bars", FIX / "stars_min_one.json")["value"] == 6


def test_stars_and_bars_zero_items(tmp_path):
    path = write(tmp_path, {"n": 0, "k": 3})
    assert result("stars_bars", path)["value"] == 1


def test_stars_and_bars_min_one_with_too_few_items(tmp_path):
    path = write(tmp_path, {"n": 2, "k": 5, "min_one": True})
    assert result("stars_bars", path)["value"] == 0


# --- inclusion–exclusion ----------------------------------------------------

def test_divisible_by_3_or_5():
    assert result("inclusion", FIX / "divisors.json")["value"] == 467


def test_inclusion_single_divisor(tmp_path):
    path = write(tmp_path, {"limit": 100, "divisors": [7]})
    assert result("inclusion", path)["value"] == 14


def test_inclusion_counts_multiples_once(tmp_path):
    path = write(tmp_path, {"limit": 30, "divisors": [2, 3, 5]})
    assert result("inclusion", path)["value"] == 22


def test_inclusion_with_coprime_squares(tmp_path):
    path = write(tmp_path, {"limit": 1000, "divisors": [4, 6]})
    assert result("inclusion", path)["value"] == 1000 // 4 + 1000 // 6 - 1000 // 12


# --- derangements and pairs -------------------------------------------------

def test_derangements_four():
    assert result("derangements", FIX / "derange.json")["value"] == 9


def test_derangements_zero_and_one(tmp_path):
    assert result("derangements", write(tmp_path, {"n": 0}, "z.json"))["value"] == 1
    assert result("derangements", write(tmp_path, {"n": 1}, "o.json"))["value"] == 0


def test_derangements_five(tmp_path):
    path = write(tmp_path, {"n": 5})
    assert result("derangements", path)["value"] == 44


def test_pairs_is_quadratic():
    assert result("pairs", FIX / "configs.json")["value"] == 780


def test_pairs_of_five(tmp_path):
    path = write(tmp_path, {"n": 5})
    assert result("pairs", path)["value"] == 10


# --- errors -----------------------------------------------------------------

def test_negative_n_is_65(tmp_path):
    path = write(tmp_path, {"n": -1, "k": 0})
    assert run("combinations", path).returncode == 65


def test_non_integer_is_65(tmp_path):
    path = write(tmp_path, {"n": 5.5, "k": 2})
    assert run("combinations", path).returncode == 65


def test_boolean_is_not_an_integer(tmp_path):
    path = write(tmp_path, {"n": True, "k": 2})
    assert run("combinations", path).returncode == 65


def test_stars_and_bars_k_zero_is_65(tmp_path):
    path = write(tmp_path, {"n": 5, "k": 0})
    assert run("stars_bars", path).returncode == 65


def test_divisor_one_is_65(tmp_path):
    path = write(tmp_path, {"limit": 10, "divisors": [1]})
    assert run("inclusion", path).returncode == 65


def test_unknown_operation_is_70():
    assert run("count", FIX / "podium.json").returncode == 70


def test_usage_is_64():
    assert run().returncode == 64


def test_error_keeps_stdout_clean(tmp_path):
    path = write(tmp_path, {"n": "five", "k": 2})
    proc = run("combinations", path)
    assert proc.returncode == 65
    assert proc.stdout.strip() == ""
