"""Hidden tests for FDE-225 Lab 4 — mutate.py."""

import ast
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "mutate.py"

S1 = """def f(x):
    if x < 10:
        return 1
    return 0
"""


def run(tmp_path, payload):
    target = tmp_path / "input.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def mutate(tmp_path, source):
    proc = run(tmp_path, {"source": source})
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_count_and_order_for_a_small_module(tmp_path):
    data = mutate(tmp_path, S1)
    assert data["count"] == 6
    assert [(m["line"], m["operator"]) for m in data["mutants"]] == [
        (2, "compare_lt_to_le"),
        (2, "const_int_plus_one"),
        (3, "return_none"),
        (3, "const_int_plus_one"),
        (4, "return_none"),
        (4, "const_int_plus_one"),
    ]


def test_ids_are_sequential(tmp_path):
    data = mutate(tmp_path, S1)
    assert [m["id"] for m in data["mutants"]] == [f"m-{i:03d}" for i in range(1, 7)]


def test_every_mutant_compiles(tmp_path):
    for mutant in mutate(tmp_path, S1)["mutants"]:
        compile(mutant["source"], "<m>", "exec")


def test_compare_mutant_flips_one_operator(tmp_path):
    mutant = mutate(tmp_path, S1)["mutants"][0]
    assert "x <= 10" in mutant["source"]


def test_int_mutant_changes_the_literal(tmp_path):
    mutant = mutate(tmp_path, S1)["mutants"][1]
    assert "11" in mutant["source"]


def test_return_none_mutant(tmp_path):
    mutant = mutate(tmp_path, S1)["mutants"][2]
    tree = ast.parse(mutant["source"])
    returns = [n for n in ast.walk(tree) if isinstance(n, ast.Return)]
    assert any(isinstance(r.value, ast.Constant) and r.value.value is None for r in returns)


def test_exactly_one_node_differs(tmp_path):
    """Compare the ASTs of original and compare-mutant: one op changes."""
    mutant = mutate(tmp_path, S1)["mutants"][0]
    before = ast.dump(ast.parse(S1))
    after = ast.dump(ast.parse(mutant["source"]))
    assert before != after
    assert before.replace("Lt()", "LtE()") == after


def test_deterministic_across_runs(tmp_path):
    a = run(tmp_path, {"source": S1})
    b = run(tmp_path, {"source": S1})
    assert a.stdout == b.stdout


def test_boolean_operators_are_mutated(tmp_path):
    data = mutate(tmp_path, "def f(a, b):\n    return a and b\n")
    operators = [m["operator"] for m in data["mutants"]]
    assert "bool_and_to_or" in operators


def test_booleans_are_mutated_but_not_ints(tmp_path):
    data = mutate(tmp_path, "def f():\n    return True\n")
    assert "const_true_to_false" in [m["operator"] for m in data["mutants"]]
    data = mutate(tmp_path, "def f():\n    return False\n")
    assert "const_false_to_true" in [m["operator"] for m in data["mutants"]]


def test_return_none_is_not_mutated(tmp_path):
    data = mutate(tmp_path, "def f():\n    return None\n")
    assert data["count"] == 0


def test_return_zero_is_mutated(tmp_path):
    data = mutate(tmp_path, "def f():\n    return 0\n")
    assert [m["operator"] for m in data["mutants"]] == [
        "return_none",
        "const_int_plus_one",
    ]


def test_nested_functions_are_visited(tmp_path):
    data = mutate(tmp_path, "def outer():\n    def inner(y):\n        return y + 1\n    return inner\n")
    assert "arith_add_to_sub" in [m["operator"] for m in data["mutants"]]


def test_chained_comparison_is_not_mutated(tmp_path):
    data = mutate(tmp_path, "def f(x):\n    return 0 < x < 10\n")
    operators = [m["operator"] for m in data["mutants"]]
    assert "compare_lt_to_le" not in operators
    assert operators.count("const_int_plus_one") == 2


def test_score_boundaries(tmp_path):
    for killed, total, verdict in [(9, 10, "strong"), (10, 10, "strong"), (6, 10, "weak"), (5, 10, "poor")]:
        proc = run(tmp_path, {"killed": killed, "total": total})
        assert proc.returncode == 0
        body = json.loads(proc.stdout)
        assert body["verdict"] == verdict
        assert body["score"] == pytest.approx(killed / total)


def test_score_reports_raw_numbers_and_empty(tmp_path):
    body = json.loads(run(tmp_path, {"killed": 3, "total": 4}).stdout)
    assert (body["killed"], body["total"]) == (3, 4)
    body = json.loads(run(tmp_path, {"killed": 0, "total": 0}).stdout)
    assert body == {"score": None, "killed": 0, "total": 0, "verdict": "empty"}


def test_syntax_error_exits_two(tmp_path):
    proc = run(tmp_path, {"source": "def f(:"})
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert proc.stderr.startswith("syntax error:")


def test_invalid_input_exits_two(tmp_path):
    proc = run(tmp_path, {"nonsense": 1})
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert "invalid input" in proc.stderr


def test_missing_file_exits_two(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path / "nope.json")],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )
    assert proc.returncode == 2
    assert "invalid input" in proc.stderr
