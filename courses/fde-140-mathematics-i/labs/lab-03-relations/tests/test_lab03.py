"""Hidden tests for FDE-140 Lab 3 — relations.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "relations.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/relations.py"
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


# --- classification ---------------------------------------------------------

def test_equivalence_relation_is_classified():
    out = result("classify", FIX / "equivalence.json")
    assert out["reflexive"] is True
    assert out["symmetric"] is True
    assert out["transitive"] is True
    assert out["equivalence"] is True
    assert out["partial_order"] is False


def test_partial_order_is_classified():
    out = result("classify", FIX / "order.json")
    assert out["reflexive"] is True
    assert out["antisymmetric"] is True
    assert out["transitive"] is True
    assert out["partial_order"] is True
    assert out["equivalence"] is False


def test_missing_reflexive_pair_is_detected():
    out = result("classify", FIX / "not_reflexive.json")
    assert out["reflexive"] is False
    assert out["equivalence"] is False


def test_not_symmetric():
    assert result("classify", FIX / "order.json")["symmetric"] is False


def test_cycle_breaks_antisymmetry_and_order(tmp_path):
    path = write(tmp_path, {"elements": ["a", "b"], "pairs": [["a", "a"], ["b", "b"],
                                                              ["a", "b"], ["b", "a"]]})
    out = result("classify", path)
    assert out["antisymmetric"] is False
    assert out["partial_order"] is False


def test_transitive_failure_is_detected(tmp_path):
    path = write(tmp_path, {"elements": ["a", "b", "c"],
                            "pairs": [["a", "a"], ["b", "b"], ["c", "c"],
                                      ["a", "b"], ["b", "c"]]})
    out = result("classify", path)
    assert out["transitive"] is False
    assert out["reflexive"] is True


def test_empty_relation_on_one_element_is_equivalence(tmp_path):
    path = write(tmp_path, {"elements": ["a"], "pairs": []})
    out = result("classify", path)
    assert out["reflexive"] is False


# --- equivalence classes ----------------------------------------------------

def test_classes_partition():
    out = result("classes", FIX / "equivalence.json")
    assert out["classes"] == [["a", "b"], ["c", "d"], ["e"]]


def test_classes_order_does_not_depend_on_input_order(tmp_path):
    one = write(tmp_path, {"elements": ["a", "b", "c"],
                           "pairs": [["a", "a"], ["b", "b"], ["c", "c"],
                                     ["a", "b"], ["b", "a"]]}, "one.json")
    two = write(tmp_path, {"elements": ["c", "b", "a"],
                           "pairs": [["c", "c"], ["b", "b"], ["a", "a"],
                                     ["b", "a"], ["a", "b"]]}, "two.json")
    assert result("classes", one)["classes"] == result("classes", two)["classes"]


def test_classes_requires_an_equivalence_relation():
    proc = run("classes", FIX / "order.json")
    assert proc.returncode == 71
    assert "equivalence" in proc.stderr


def test_transitive_merge_of_pairs(tmp_path):
    pairs = [[x, y] for x in "abcd" for y in "abcd"]
    path = write(tmp_path, {"elements": ["a", "b", "c", "d"], "pairs": pairs})
    out = result("classes", path)
    assert out["classes"] == [["a", "b", "c", "d"]]


# --- closures ---------------------------------------------------------------

def test_reflexive_closure_adds_self_pairs():
    out = result("closure", FIX / "not_reflexive.json")
    assert ["a", "a"] in out["reflexive"]
    assert ["b", "b"] in out["reflexive"]


def test_symmetric_closure_adds_reverse_pairs():
    out = result("closure", FIX / "order.json")
    assert ["b", "a"] in out["symmetric"]


def test_transitive_closure_adds_chain():
    out = result("closure", FIX / "chain.json")
    assert ["a", "c"] in out["transitive"]
    assert out["cardinality"] == 6


def test_transitive_closure_is_sorted():
    out = result("closure", FIX / "chain.json")
    assert out["transitive"] == [["a", "a"], ["a", "b"], ["a", "c"],
                                 ["b", "b"], ["b", "c"], ["c", "c"]]


def test_transitive_closure_of_disjoint_pairs(tmp_path):
    path = write(tmp_path, {"elements": ["a", "b"], "pairs": [["a", "b"]]})
    out = result("closure", path)
    assert out["transitive"] == [["a", "b"]]


def test_transitive_closure_of_cycle_is_complete(tmp_path):
    path = write(tmp_path, {"elements": ["a", "b", "c"],
                            "pairs": [["a", "b"], ["b", "c"], ["c", "a"]]})
    out = result("closure", path)
    assert out["cardinality"] == 9


# --- topological order ------------------------------------------------------

def test_topo_order_respects_edges():
    out = result("toposort", FIX / "dag.json")
    order = out["order"]
    for before, after in [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")]:
        assert order.index(before) < order.index(after)


def test_topo_order_is_alphabetical_among_ready_nodes():
    out = result("toposort", FIX / "dag.json")
    assert out["order"] == ["a", "b", "c", "d"]


def test_topo_order_detects_cycle():
    proc = run("toposort", FIX / "cycle.json")
    assert proc.returncode == 72
    assert "cycle" in proc.stderr


def test_topo_order_reports_the_stuck_nodes():
    proc = run("toposort", FIX / "cycle.json")
    assert "a" in proc.stderr and "b" in proc.stderr


def test_topo_order_with_no_edges_is_sorted(tmp_path):
    path = write(tmp_path, {"elements": ["c", "a", "b"], "pairs": []})
    assert result("toposort", path)["order"] == ["a", "b", "c"]


# --- errors -----------------------------------------------------------------

def test_member_outside_elements_is_65(tmp_path):
    path = write(tmp_path, {"elements": ["a"], "pairs": [["a", "z"]]})
    assert run("classify", path).returncode == 65


def test_bad_pair_shape_is_65(tmp_path):
    path = write(tmp_path, {"elements": ["a"], "pairs": [["a"]]})
    assert run("classify", path).returncode == 65


def test_duplicate_elements_is_65(tmp_path):
    path = write(tmp_path, {"elements": ["a", "a"], "pairs": []})
    assert run("classify", path).returncode == 65


def test_unknown_operation_is_70():
    assert run("merge", FIX / "equivalence.json").returncode == 70


def test_usage_is_64():
    assert run().returncode == 64


def test_error_keeps_stdout_clean(tmp_path):
    path = write(tmp_path, {"elements": ["a"], "pairs": [["a", "b"]]})
    proc = run("classify", path)
    assert proc.returncode == 65
    assert proc.stdout.strip() == ""
