"""Hidden tests for FDE-140 Lab 2 — logic.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "logic.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/logic.py"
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


# --- truth tables -----------------------------------------------------------

def test_table_has_four_rows():
    out = result("table", FIX / "implication.json")
    assert len(out["rows"]) == 4
    assert out["variables"] == ["p", "q"]


def test_implication_table_matches_definition():
    out = result("table", FIX / "implication.json")
    table = {(r["p"], r["q"]): r["value"] for r in out["rows"]}
    assert table == {(True, True): True, (True, False): False,
                     (False, True): True, (False, False): True}


def test_and_table(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p and q"})
    table = {(r["p"], r["q"]): r["value"] for r in result("table", path)["rows"]}
    assert table[(True, True)] is True
    assert sum(table.values()) == 1


def test_not_binds_tighter_than_and(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "not p and q"})
    table = {(r["p"], r["q"]): r["value"] for r in result("table", path)["rows"]}
    assert table[(False, True)] is True
    assert table[(True, True)] is False


def test_parentheses_override_precedence(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "not (p and q)"})
    table = {(r["p"], r["q"]): r["value"] for r in result("table", path)["rows"]}
    assert table[(False, False)] is True
    assert table[(True, True)] is False


def test_implication_is_right_associative(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q", "r"], "expr": "p -> q -> r"})
    out = result("table", path)
    model = next(row for row in out["rows"] if row["p"] and row["q"] and not row["r"])
    assert model["value"] is False
    model = next(row for row in out["rows"] if row["p"] and not row["q"] and not row["r"])
    assert model["value"] is True


def test_iff(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p <-> q"})
    table = {(r["p"], r["q"]): r["value"] for r in result("table", path)["rows"]}
    assert table[(True, True)] and table[(False, False)]
    assert not table[(True, False)]


def test_three_variables_gives_eight_rows(tmp_path):
    path = write(tmp_path, {"variables": ["a", "b", "c"], "expr": "a or b or c"})
    assert len(result("table", path)["rows"]) == 8


# --- eval -------------------------------------------------------------------

def test_eval_true():
    out = result("eval", FIX / "assignment.json")
    assert out["value"] is True


def test_eval_false(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p and q",
                            "assignment": {"p": True, "q": False}})
    assert result("eval", path)["value"] is False


def test_eval_vacuous_implication(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p -> q",
                            "assignment": {"p": False, "q": False}})
    assert result("eval", path)["value"] is True


def test_eval_incomplete_assignment_is_65(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p or q",
                            "assignment": {"p": True}})
    assert run("eval", path).returncode == 65


def test_eval_non_boolean_assignment_is_65(tmp_path):
    path = write(tmp_path, {"variables": ["p"], "expr": "p", "assignment": {"p": "yes"}})
    assert run("eval", path).returncode == 65


# --- satisfiability ---------------------------------------------------------

def test_contradiction_is_unsatisfiable():
    out = result("sat", FIX / "contradiction.json")
    assert out["satisfiable"] is False
    assert out["model"] is None


def test_tautology_is_satisfiable():
    out = result("sat", FIX / "tautology.json")
    assert out["satisfiable"] is True
    assert set(out["model"]) == {"p", "q"}


def test_sat_finds_a_model_for_and(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p and not q"})
    out = result("sat", path)
    assert out["model"] == {"p": True, "q": False}


def test_sat_model_actually_satisfies(tmp_path):
    path = write(tmp_path, {"variables": ["a", "b", "c"],
                            "expr": "(a or b) and (not a or c) and (b -> not c)"})
    out = result("sat", path)
    assert out["satisfiable"] is True
    a, b, c = out["model"]["a"], out["model"]["b"], out["model"]["c"]
    assert (a or b) and (not a or c) and ((not b) or (not c))


# --- classify ---------------------------------------------------------------

def test_classify_tautology():
    assert result("classify", FIX / "tautology.json")["kind"] == "tautology"


def test_classify_contradiction():
    assert result("classify", FIX / "contradiction.json")["kind"] == "contradiction"


def test_classify_contingency():
    out = result("classify", FIX / "implication.json")
    assert out["kind"] == "contingency"
    assert out["counterexample"] == {"p": True, "q": False}


def test_classify_excluded_middle(tmp_path):
    path = write(tmp_path, {"variables": ["p"], "expr": "p or not p"})
    assert result("classify", path)["kind"] == "tautology"


# --- equivalence ------------------------------------------------------------

def test_contrapositive_is_equivalent(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p -> q",
                            "expr2": "not q -> not p"})
    out = result("equivalent", path)
    assert out["equivalent"] is True
    assert out["counterexample"] is None


def test_converse_is_not_equivalent(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p -> q",
                            "expr2": "q -> p"})
    out = result("equivalent", path)
    assert out["equivalent"] is False
    assert out["counterexample"] in ({"p": False, "q": True},)


def test_de_morgan_equivalence(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "not (p or q)",
                            "expr2": "not p and not q"})
    assert result("equivalent", path)["equivalent"] is True


def test_implication_rewrite(tmp_path):
    path = write(tmp_path, {"variables": ["p", "q"], "expr": "p -> q",
                            "expr2": "not p or q"})
    assert result("equivalent", path)["equivalent"] is True


# --- errors -----------------------------------------------------------------

def test_undeclared_variable_is_65(tmp_path):
    path = write(tmp_path, {"variables": ["p"], "expr": "q"})
    assert run("table", path).returncode == 65


def test_unbalanced_parenthesis_is_65(tmp_path):
    path = write(tmp_path, {"variables": ["p"], "expr": "(p and p"})
    assert run("table", path).returncode == 65


def test_empty_variable_list_is_65(tmp_path):
    path = write(tmp_path, {"variables": [], "expr": "p"})
    assert run("table", path).returncode == 65


def test_duplicate_variables_is_65(tmp_path):
    path = write(tmp_path, {"variables": ["p", "p"], "expr": "p"})
    assert run("table", path).returncode == 65


def test_unknown_operation_is_70():
    assert run("prove", FIX / "implication.json").returncode == 70


def test_usage_is_64():
    assert run().returncode == 64


def test_missing_expr2_is_65(tmp_path):
    path = write(tmp_path, {"variables": ["p"], "expr": "p"})
    assert run("equivalent", path).returncode == 65


def test_error_keeps_stdout_clean(tmp_path):
    path = write(tmp_path, {"variables": ["p"], "expr": "p and"})
    proc = run("table", path)
    assert proc.returncode == 65
    assert proc.stdout.strip() == ""
    assert proc.stderr.startswith("error:")
