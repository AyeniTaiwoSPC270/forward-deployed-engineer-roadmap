"""Hidden tests for FDE-200 Lab 4 — selectors.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "selectors.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/selectors.py"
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


def write(tmp_path, payload, name="dom.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def node(key, tag, children=None, **extra):
    data = {"key": key, "tag": tag, "children": children or []}
    data.update(extra)
    return data


DOM = node("root", "div", [
    node("nav", "nav", [node("link", "a", href="/")]),
    node("main", "main", [
        node("card", "article", [node("title", "h2")], classes=["card", "wide"]),
        node("aside", "aside", [node("note", "p", classes=["note"])]),
    ]),
], id="app", classes=["page"])


def test_tag_selector(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "p")["matches"] == ["note"]


def test_class_selector(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, ".note")["matches"] == ["note"]


def test_id_selector(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "#app")["matches"] == ["root"]


def test_compound_selector(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "article.card.wide")["matches"] == ["card"]


def test_compound_requires_all_classes(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, ".card.missing")["matches"] == []


def test_descendant_combinator(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "main p")["matches"] == ["note"]


def test_descendant_needs_an_ancestor(tmp_path):
    dom = write(tmp_path, node("solo", "p"))
    assert result(dom, "div p")["matches"] == []


def test_descendant_matches_deep_nodes(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "div a")["matches"] == ["link"]


def test_child_combinator(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "main > article")["matches"] == ["card"]


def test_child_combinator_rejects_grandchild(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "main > p")["matches"] == []


def test_mixed_combinators(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "div > main article > h2")["matches"] == ["title"]


def test_matches_come_in_document_order(tmp_path):
    dom = write(tmp_path, {"key": "a", "tag": "div", "children": [
        {"key": "b", "tag": "p", "children": []},
        {"key": "c", "tag": "section", "children": [
            {"key": "d", "tag": "p", "children": []}]},
    ]})
    assert result(dom, "p")["matches"] == ["b", "d"]


def test_universal_keeps_everything(tmp_path):
    dom = write(tmp_path, DOM)
    assert len(result(dom, "*")["matches"]) == 8


def test_no_match_returns_empty_list(tmp_path):
    dom = write(tmp_path, DOM)
    assert result(dom, "table")["matches"] == []


def test_bad_selector_is_70(tmp_path):
    dom = write(tmp_path, DOM)
    assert run(dom, ">>").returncode == 70


def test_bad_compound_is_70(tmp_path):
    dom = write(tmp_path, DOM)
    assert run(dom, "p[").returncode == 70


def test_missing_arguments_is_64():
    assert run().returncode == 64


def test_invalid_dom_is_65(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"children": []}), encoding="utf-8")
    assert run(path, "p").returncode == 65


def test_error_keeps_stdout_clean(tmp_path):
    dom = write(tmp_path, DOM)
    proc = run(dom, "p >")
    assert proc.returncode == 70
    assert proc.stdout.strip() == ""
