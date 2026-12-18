"""Hidden tests for FDE-130 Lab 7 — paths.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "paths.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/paths.py"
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


def graph(tmp_path, *lines):
    path = tmp_path / "graph.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


# --- bfs --------------------------------------------------------------------

def test_bfs_counts_hops_not_weights():
    out = result("bfs", "api", FIX / "services.txt")
    assert out["dist"] == {"api": 0, "auth": 1, "db": 1}


def test_bfs_respects_direction():
    out = result("bfs", "db", FIX / "services.txt")
    assert out["dist"] == {"db": 0}


def test_bfs_finds_only_its_component():
    out = result("bfs", "batch", FIX / "services.txt")
    assert out["dist"] == {"batch": 0, "cache": 1}


def test_bfs_order(tmp_path):
    path = graph(tmp_path, "a b", "a c", "b d", "c e")
    out = result("bfs", "a", path)
    assert out["order"] == ["a", "b", "c", "d", "e"]
    assert out["dist"] == {"a": 0, "b": 1, "c": 1, "d": 2, "e": 2}


def test_bfs_handles_cycles(tmp_path):
    path = graph(tmp_path, "a b", "b c", "c a")
    out = result("bfs", "a", path)
    assert out["dist"] == {"a": 0, "b": 1, "c": 2}
    assert len(out["order"]) == 3


def test_bfs_neighbour_order_is_alphabetical(tmp_path):
    path = graph(tmp_path, "s z", "s a", "s m")
    assert result("bfs", "s", path)["order"] == ["s", "a", "m", "z"]


# --- dfs --------------------------------------------------------------------

def test_dfs_preorder(tmp_path):
    path = graph(tmp_path, "a b", "a c", "b d", "c e")
    out = result("dfs", "a", path)
    assert out["order"] == ["a", "b", "d", "c", "e"]


def test_dfs_differs_from_bfs_on_the_same_graph(tmp_path):
    path = graph(tmp_path, "a b", "a c", "b d", "c e")
    assert result("dfs", "a", path)["order"] != result("bfs", "a", path)["order"]


def test_dfs_pushes_deep_first_alphabetically(tmp_path):
    path = graph(tmp_path, "r a", "r b", "a aa", "aa aaa")
    assert result("dfs", "r", path)["order"] == ["r", "a", "aa", "aaa", "b"]


def test_dfs_visits_each_node_once_with_cycle(tmp_path):
    path = graph(tmp_path, "a b", "b a", "b c")
    assert result("dfs", "a", path)["order"] == ["a", "b", "c"]


# --- dijkstra ---------------------------------------------------------------

def test_dijkstra_prefers_cost_over_hops():
    out = result("dijkstra", "a", "c", FIX / "shortcut.txt")
    assert out == {"start": "a", "end": "c", "cost": 2, "path": ["a", "b", "c"]}


def test_dijkstra_direct_edge_when_cheaper(tmp_path):
    path = graph(tmp_path, "a b 9", "b c 1", "a c 3")
    assert result("dijkstra", "a", "c", path)["cost"] == 3


def test_dijkstra_unreachable():
    out = result("dijkstra", "api", "batch", FIX / "services.txt")
    assert out == {"start": "api", "end": "batch", "cost": None, "path": []}


def test_dijkstra_self_is_zero():
    out = result("dijkstra", "api", "api", FIX / "services.txt")
    assert out["cost"] == 0
    assert out["path"] == ["api"]


def test_dijkstra_path_includes_endpoints():
    out = result("dijkstra", "api", "db", FIX / "services.txt")
    assert out["path"][0] == "api" and out["path"][-1] == "db"
    assert out["cost"] == 5


def test_dijkstra_matches_brute_force(tmp_path):
    import itertools
    import random
    random.seed(21)
    names = ["a", "b", "c", "d", "e"]
    edges = []
    weights = {}
    for a, b in itertools.permutations(names, 2):
        if random.random() < 0.5:
            w = random.randrange(1, 10)
            edges.append(f"{a} {b} {w}")
            weights[(a, b)] = w
    path = graph(tmp_path, *edges)

    def best(cur, target, seen, cost):
        if cur == target:
            return cost
        options = []
        for (src, dst), w in weights.items():
            if src == cur and dst not in seen:
                found = best(dst, target, seen | {dst}, cost + w)
                if found is not None:
                    options.append(found)
        return min(options) if options else None

    assert best("a", "e", {"a"}, 0) is not None
    out = result("dijkstra", "a", "e", path)
    assert out["cost"] == best("a", "e", {"a"}, 0)


# --- topo -------------------------------------------------------------------

def test_topo_orders_edges_forward():
    out = result("topo", FIX / "dag.txt")
    order = out["order"]
    positions = {name: i for i, name in enumerate(order)}
    for source, target in [("build", "test"), ("build", "lint"), ("test", "deploy"),
                           ("lint", "deploy"), ("deploy", "notify")]:
        assert positions[source] < positions[target]
    assert len(order) == 5


def test_topo_breaks_ties_alphabetically():
    assert result("topo", FIX / "dag.txt")["order"] == [
        "build", "lint", "test", "deploy", "notify"]


def test_topo_cycle_exits_72():
    proc = run("topo", FIX / "cyclic.txt")
    assert proc.returncode == 72
    assert proc.stdout == ""
    assert "cycle through" in proc.stderr


def test_topo_independent_nodes_are_alphabetical(tmp_path):
    path = graph(tmp_path, "c", "a", "b")
    assert result("topo", path)["order"] == ["a", "b", "c"]


def test_topo_empty_graph(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("# nothing\n", encoding="utf-8")
    assert result("topo", path) == {"order": []}


# --- errors -----------------------------------------------------------------

def test_unknown_start_exits_66():
    proc = run("bfs", "nowhere", FIX / "services.txt")
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such node" in proc.stderr


def test_unknown_end_exits_66():
    assert run("dijkstra", "api", "nowhere", FIX / "services.txt").returncode == 66


@pytest.mark.parametrize("line", ["a b x", "a b 0", "a b -3", "a b c d"])
def test_bad_edge_line_exits_71(tmp_path, line):
    path = tmp_path / "graph.txt"
    path.write_text(f"ok good 1\n{line}\n", encoding="utf-8")
    proc = run("bfs", "ok", path)
    assert proc.returncode == 71
    assert proc.stdout == ""
    assert "line 2" in proc.stderr


def test_missing_file_exits_65(tmp_path):
    assert run("bfs", "a", tmp_path / "nope.txt").returncode == 65
    assert run("topo", tmp_path / "nope.txt").returncode == 65


def test_missing_arguments_exit_2():
    assert run().returncode == 2
    assert run("bfs").returncode == 2
    assert run("dijkstra", "a", "b").returncode == 2


# --- scale ------------------------------------------------------------------

def test_big_graph_is_fast_enough():
    out = result("dijkstra", "n0000", "n2500", FIX / "big.txt")
    assert out["cost"] is not None
    assert out["path"][0] == "n0000" and out["path"][-1] == "n2500"
    bfs_out = result("bfs", "n0000", FIX / "big.txt")
    assert len(bfs_out["dist"]) == 5000
