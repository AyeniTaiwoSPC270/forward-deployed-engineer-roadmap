"""Hidden tests for FDE-200 Lab 3 — cascade.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "cascade.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/cascade.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def result(path):
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def write(tmp_path, payload, name="input.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


ELEMENT = {"tag": "p", "id": "intro", "classes": ["note"]}


def test_specificity_counts():
    out = result(FIX / "simple.json")
    assert out["computed"]["color"]["specificity"] == [0, 1, 1]


def test_id_beats_class_and_type():
    out = result(write(FIX, {
        "rules": [
            {"selector": "p", "declarations": {"color": "black"}},
            {"selector": ".note", "declarations": {"color": "blue"}},
            {"selector": "#intro", "declarations": {"color": "red"}},
            {"selector": "p.note", "declarations": {"color": "purple"}},
        ],
        "element": ELEMENT,
    }, "a.json"))
    assert out["computed"]["color"]["value"] == "red"


def test_source_order_breaks_ties(tmp_path):
    path = write(tmp_path, {
        "rules": [
            {"selector": ".note", "declarations": {"color": "blue"}},
            {"selector": ".note", "declarations": {"color": "orange"}},
        ],
        "element": ELEMENT,
    })
    out = result(path)
    assert out["computed"]["color"]["value"] == "orange"


def test_inline_beats_author_rules(tmp_path):
    path = write(tmp_path, {
        "rules": [{"selector": "#intro", "declarations": {"color": "red"}}],
        "element": dict(ELEMENT, inline={"color": "green"}),
    })
    out = result(path)
    assert out["computed"]["color"]["value"] == "green"
    assert out["computed"]["color"]["source"] == "inline"


def test_important_beats_inline(tmp_path):
    path = write(tmp_path, {
        "rules": [{"selector": "p", "declarations": {"color": "red"}, "important": True}],
        "element": dict(ELEMENT, inline={"color": "green"}),
    })
    assert result(path)["computed"]["color"]["value"] == "red"


def test_important_beats_higher_specificity(tmp_path):
    path = write(tmp_path, {
        "rules": [
            {"selector": "#intro", "declarations": {"color": "red"}},
            {"selector": "p", "declarations": {"color": "navy"}, "important": True},
        ],
        "element": ELEMENT,
    })
    out = result(path)["computed"]["color"]
    assert out["value"] == "navy" and out["important"] is True


def test_unmatched_rules_are_ignored(tmp_path):
    path = write(tmp_path, {
        "rules": [
            {"selector": "div", "declarations": {"color": "red"}},
            {"selector": "p", "declarations": {"color": "black"}},
        ],
        "element": ELEMENT,
    })
    out = result(path)
    assert out["matched"] == 1
    assert out["computed"]["color"]["value"] == "black"


def test_element_must_have_all_classes(tmp_path):
    path = write(tmp_path, {
        "rules": [{"selector": ".note.extra", "declarations": {"color": "red"}}],
        "element": ELEMENT,
    })
    out = result(path)
    assert out["matched"] == 0
    assert out["computed"] == {}


def test_properties_are_independent(tmp_path):
    path = write(tmp_path, {
        "rules": [
            {"selector": "#intro", "declarations": {"color": "red"}},
            {"selector": ".note", "declarations": {"font-weight": "bold"}},
        ],
        "element": ELEMENT,
    })
    out = result(path)["computed"]
    assert out["color"]["value"] == "red"
    assert out["font-weight"]["value"] == "bold"


def test_specificity_tuple_is_reported_for_the_winner(tmp_path):
    path = write(tmp_path, {
        "rules": [
            {"selector": "p.note", "declarations": {"color": "purple"}},
            {"selector": "#intro.note", "declarations": {"color": "teal"}},
        ],
        "element": ELEMENT,
    })
    assert result(path)["computed"]["color"]["specificity"] == [1, 1, 0]


def test_class_only_selector(tmp_path):
    path = write(tmp_path, {
        "rules": [{"selector": ".note", "declarations": {"border": "1px"}}],
        "element": {"tag": "div", "classes": ["note"]},
    })
    out = result(path)
    assert out["matched"] == 1
    assert out["computed"]["border"]["specificity"] == [0, 1, 0]


def test_unknown_property_is_passed_through(tmp_path):
    path = write(tmp_path, {
        "rules": [{"selector": "p", "declarations": {"--gap": "8px"}}],
        "element": ELEMENT,
    })
    assert result(path)["computed"]["--gap"]["value"] == "8px"


def test_combinator_is_rejected_as_65(tmp_path):
    path = write(tmp_path, {
        "rules": [{"selector": "div p", "declarations": {"color": "red"}}],
        "element": ELEMENT,
    })
    assert run(path).returncode == 65


def test_missing_element_is_65(tmp_path):
    path = write(tmp_path, {"rules": []})
    assert run(path).returncode == 65


def test_bad_important_is_65(tmp_path):
    path = write(tmp_path, {
        "rules": [{"selector": "p", "declarations": {}, "important": "yes"}],
        "element": ELEMENT,
    })
    assert run(path).returncode == 65


def test_usage_is_64():
    assert run().returncode == 64


def test_error_keeps_stdout_clean(tmp_path):
    path = write(tmp_path, {"rules": "nope", "element": ELEMENT})
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout.strip() == ""
