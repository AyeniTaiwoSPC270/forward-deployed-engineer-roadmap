"""Hidden tests for FDE-140 Lab 1 — sets.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "sets.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/sets.py"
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


# --- the four operations ----------------------------------------------------

def test_union_sorted():
    out = result("union", FIX / "universe.json")
    assert out["result"] == ["a", "b", "c"]
    assert out["op"] == "union"


def test_intersection():
    assert result("intersection", FIX / "universe.json")["result"] == ["b"]


def test_intersection_disjoint_is_empty():
    assert result("intersection", FIX / "disjoint.json")["result"] == []


def test_difference_is_directional(tmp_path):
    assert result("difference", FIX / "universe.json")["result"] == ["a"]
    swapped = write(tmp_path, {"universe": ["a", "b", "c"], "a": ["b", "c"], "b": ["a", "b"]})
    assert result("difference", swapped)["result"] == ["c"]


def test_difference_disjoint():
    assert result("difference", FIX / "disjoint.json")["result"] == ["x"]


def test_symmetric_difference():
    assert result("symmetric", FIX / "universe.json")["result"] == ["a", "c"]


def test_symmetric_difference_with_self_is_empty(tmp_path):
    path = write(tmp_path, {"universe": ["a", "b"], "a": ["a", "b"], "b": ["a", "b"]})
    assert result("symmetric", path)["result"] == []


def test_complement_needs_the_universe():
    assert result("complement", FIX / "universe.json")["result"] == ["c", "d"]


def test_complement_of_universe_is_empty(tmp_path):
    path = write(tmp_path, {"universe": ["a"], "a": ["a"], "b": []})
    assert result("complement", path)["result"] == []


# --- subset and powerset ----------------------------------------------------

def test_subset_true(tmp_path):
    path = write(tmp_path, {"universe": ["a", "b"], "a": ["a"], "b": ["a", "b"]})
    assert result("subset", path)["result"] is True


def test_subset_false():
    assert result("subset", FIX / "universe.json")["result"] is False


def test_empty_set_is_a_subset(tmp_path):
    path = write(tmp_path, {"universe": ["a"], "a": [], "b": ["a"]})
    assert result("subset", path)["result"] is True


def test_powerset_of_two_elements(tmp_path):
    path = write(tmp_path, {"universe": ["a", "b"], "a": [], "b": []})
    out = result("powerset", path)
    assert out["cardinality"] == 4
    assert out["result"] == [[], ["a"], ["b"], ["a", "b"]]


def test_powerset_of_empty_set(tmp_path):
    path = write(tmp_path, {"universe": [], "a": [], "b": []})
    out = result("powerset", path)
    assert out["cardinality"] == 1
    assert out["result"] == [[]]


# --- identities -------------------------------------------------------------

def test_de_morgan_holds():
    out = result("identity", FIX / "universe.json", "de_morgan_union")
    assert out["holds"] is True
    assert out["counterexample"] is None


def test_absorption_holds():
    assert result("identity", FIX / "universe.json", "absorption_union")["holds"] is True


def test_symmetric_definition_holds():
    assert result("identity", FIX / "disjoint.json", "symmetric_definition")["holds"] is True


def test_wrong_identity_is_caught():
    out = result("identity", FIX / "universe.json", "wrong_de_morgan")
    assert out["holds"] is False
    assert out["counterexample"]["lhs"] != out["counterexample"]["rhs"]


def test_wrong_difference_is_caught():
    out = result("identity", FIX / "universe.json", "wrong_difference")
    assert out["holds"] is False
    assert "a" in out["counterexample"]


def test_identity_reports_name():
    out = result("identity", FIX / "universe.json", "difference_via_complement")
    assert out["name"] == "difference_via_complement"


# --- determinism and normalisation -----------------------------------------

def test_duplicates_collapse(tmp_path):
    path = write(tmp_path, {"universe": ["a", "b"], "a": ["a", "a", "b"], "b": ["b", "b"]})
    assert result("union", path)["result"] == ["a", "b"]


def test_input_order_does_not_matter(tmp_path):
    one = write(tmp_path, {"universe": ["c", "a", "b"], "a": ["b", "a"], "b": ["c"]}, "one.json")
    two = write(tmp_path, {"universe": ["a", "b", "c"], "a": ["a", "b"], "b": ["c"]}, "two.json")
    assert result("union", one) == result("union", two)


def test_numbers_sort_numerically():
    assert result("union", FIX / "numbers.json")["result"] == [1, 2, 3, 4]


# --- exit codes -------------------------------------------------------------

def test_member_outside_universe_is_65(tmp_path):
    path = write(tmp_path, {"universe": ["a"], "a": ["z"], "b": []})
    assert run("union", path).returncode == 65


def test_missing_key_is_65(tmp_path):
    path = write(tmp_path, {"universe": ["a"], "a": []})
    assert run("union", path).returncode == 65


def test_non_list_member_is_65(tmp_path):
    path = write(tmp_path, {"universe": ["a"], "a": [["nested"]], "b": []})
    assert run("union", path).returncode == 65


def test_invalid_json_is_65(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    assert run("union", path).returncode == 65


def test_missing_file_is_65(tmp_path):
    assert run("union", tmp_path / "absent.json").returncode == 65


def test_unknown_operation_is_70():
    assert run("explode", FIX / "universe.json").returncode == 70


def test_unknown_identity_is_70():
    assert run("identity", FIX / "universe.json", "no_such_identity").returncode == 70


def test_no_arguments_is_64():
    assert run().returncode == 64


def test_error_message_goes_to_stderr():
    proc = run("union", Path("does-not-exist.json"))
    assert proc.returncode == 65
    assert proc.stderr.strip()
    assert proc.stdout.strip() == ""
