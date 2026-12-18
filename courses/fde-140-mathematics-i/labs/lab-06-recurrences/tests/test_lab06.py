"""Hidden tests for FDE-140 Lab 6 — recurrences.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "recurrences.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/recurrences.py"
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


TMP = Path(tempfile.mkdtemp(prefix="fde140-lab06-"))


def write(target, payload, name="input.json"):
    target = Path(target)
    if "fixtures" in target.parts:
        target = TMP / target.name
    else:
        target = target / name
    target.write_text(json.dumps(payload), encoding="utf-8")
    return target


# --- classification ---------------------------------------------------------

def test_merge_sort_is_case_two():
    out = result("solve", FIX / "merge.json")
    assert out["case"] == 2
    assert out["complexity"] == "n^1 log n"
    assert out["d"] == 1.0


def test_quadratic_recursion_is_case_one():
    out = result("solve", FIX / "quad.json")
    assert out["case"] == 1
    assert out["complexity"] == "n^2"


def test_combine_dominates_is_case_three():
    out = result("solve", FIX / "combine.json")
    assert out["case"] == 3
    assert out["complexity"] == "n^2"


def test_eight_way_split():
    out = result("solve", write(LAB / "fixtures" / "eight.json", {"a": 8, "b": 2, "power": 2}))
    assert out["case"] == 1
    assert out["complexity"] == "n^3"


def test_binary_search_recursion():
    out = result("solve", write(LAB / "fixtures" / "binsearch.json",
                                {"a": 1, "b": 2, "power": 0}))
    assert out["case"] == 2
    assert out["complexity"] == "n^0 log n"


def test_fractional_exponent_is_reported():
    out = result("solve", write(LAB / "fixtures" / "sqrt.json",
                                {"a": 2, "b": 4, "power": 0}))
    assert out["case"] == 1
    assert out["d"] == 0.5
    assert out["complexity"] == "n^0.5"


def test_solve_echoes_inputs():
    out = result("solve", FIX / "merge.json")
    assert (out["a"], out["b"], out["power"]) == (2, 2, 1)


# --- exact costs ------------------------------------------------------------

def test_merge_sort_cost_16():
    out = result("table", FIX / "cost16.json")
    assert out["value"] == 80
    assert out["depth"] == 4


def test_base_case():
    out = result("table", write(LAB / "fixtures" / "n1.json",
                                {"a": 2, "b": 2, "power": 1, "n": 1}))
    assert out["value"] == 1
    assert out["depth"] == 0


def test_non_power_of_b_uses_floor_division():
    out = result("table", write(LAB / "fixtures" / "n10.json",
                                {"a": 2, "b": 2, "power": 1, "n": 10}))
    assert out["value"] == 36


def test_linear_cost():
    out = result("table", write(LAB / "fixtures" / "linear.json",
                                {"a": 1, "b": 2, "power": 1, "n": 8}))
    assert out["value"] == 15


def test_constant_combine():
    out = result("table", write(LAB / "fixtures" / "constant.json",
                                {"a": 2, "b": 2, "power": 0, "n": 8}))
    assert out["value"] == 15


def test_cost_grows_like_n_log_n():
    small = result("table", write(LAB / "fixtures" / "s.json",
                                  {"a": 2, "b": 2, "power": 1, "n": 64}))
    large = result("table", write(LAB / "fixtures" / "l.json",
                                  {"a": 2, "b": 2, "power": 1, "n": 128}))
    assert large["value"] > small["value"]
    assert large["value"] == 128 * 7 + 128


# --- per-level table --------------------------------------------------------

def test_levels_each_cost_n():
    out = result("levels", FIX / "levels.json")
    assert out["n"] == 8
    assert out["costs"] == [8, 8, 8]
    assert out["leaves"] == 8
    assert out["total"] == 32


def test_levels_for_binary_search():
    out = result("levels", write(LAB / "fixtures" / "search_levels.json",
                                 {"a": 1, "b": 2, "power": 0, "levels": 3}))
    assert out["costs"] == [1, 1, 1]
    assert out["leaves"] == 1
    assert out["total"] == 4


def test_levels_geometric_growth():
    out = result("levels", write(LAB / "fixtures" / "geom.json",
                                 {"a": 4, "b": 2, "power": 0, "levels": 3}))
    assert out["costs"] == [1, 4, 16]
    assert out["leaves"] == 64
    assert out["total"] == 85


def test_levels_total_matches_table():
    table = result("table", write(LAB / "fixtures" / "t.json",
                                  {"a": 2, "b": 2, "power": 1, "n": 8}))
    level = result("levels", FIX / "levels.json")
    assert table["value"] == level["total"]


def test_levels_reports_n():
    out = result("levels", write(LAB / "fixtures" / "lvl4.json",
                                 {"a": 2, "b": 3, "power": 1, "levels": 4}))
    assert out["n"] == 81
    assert len(out["costs"]) == 4


# --- errors -----------------------------------------------------------------

def test_a_zero_is_65(tmp_path):
    path = write(tmp_path, {"a": 0, "b": 2, "power": 1})
    assert run("solve", path).returncode == 65


def test_b_one_is_65(tmp_path):
    path = write(tmp_path, {"a": 2, "b": 1, "power": 1})
    assert run("solve", path).returncode == 65


def test_negative_power_is_65(tmp_path):
    path = write(tmp_path, {"a": 2, "b": 2, "power": -1})
    assert run("solve", path).returncode == 65


def test_non_numeric_power_is_65(tmp_path):
    path = write(tmp_path, {"a": 2, "b": 2, "power": "n log n"})
    assert run("solve", path).returncode == 65


def test_levels_zero_is_65(tmp_path):
    path = write(tmp_path, {"a": 2, "b": 2, "power": 1, "levels": 0})
    assert run("levels", path).returncode == 65


def test_levels_too_deep_is_65(tmp_path):
    path = write(tmp_path, {"a": 2, "b": 2, "power": 1, "levels": 21})
    assert run("levels", path).returncode == 65


def test_missing_n_is_65(tmp_path):
    path = write(tmp_path, {"a": 2, "b": 2, "power": 1})
    assert run("table", path).returncode == 65


def test_unknown_operation_is_70():
    assert run("prove", FIX / "merge.json").returncode == 70


def test_usage_is_64():
    assert run().returncode == 64


def test_error_keeps_stdout_clean(tmp_path):
    path = write(tmp_path, {"a": 2, "b": 1, "power": 1})
    proc = run("solve", path)
    assert proc.returncode == 65
    assert proc.stdout.strip() == ""
    assert proc.stderr.startswith("error:")
