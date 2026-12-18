"""Hidden tests for FDE-200 Lab 2 — boxes.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "boxes.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/boxes.py"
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


# --- widths -----------------------------------------------------------------

def test_content_box_adds_padding_and_border(tmp_path):
    path = write(tmp_path, {"container": 800, "box_sizing": "content-box",
                            "row": [{"width": 400, "padding": 20, "border": 2}]})
    assert result(path)["widths"] == [444]


def test_border_box_keeps_the_width(tmp_path):
    path = write(tmp_path, {"container": 800, "box_sizing": "border-box",
                            "row": [{"width": 400, "padding": 20, "border": 2}]})
    assert result(path)["widths"] == [400]


def test_margins_are_added_to_occupied_width(tmp_path):
    path = write(tmp_path, {"container": 800,
                            "row": [{"width": 100, "margin_left": 10, "margin_right": 6}]})
    assert result(path)["widths"] == [116]


def test_two_boxes_total(tmp_path):
    path = write(tmp_path, {"container": 1000,
                            "row": [{"width": 400, "padding": 10}, {"width": 400, "padding": 10}]})
    out = result(path)
    assert out["total"] == 840
    assert out["overflow"] is False


def test_overflow_is_detected(tmp_path):
    path = write(tmp_path, {"container": 500,
                            "row": [{"width": 300, "padding": 10}, {"width": 300, "padding": 10}]})
    assert result(path)["overflow"] is True


def test_percentage_style_width_is_the_number_given(tmp_path):
    path = write(tmp_path, {"container": 320,
                            "row": [{"width": 320, "padding": 16}]})
    out = result(path)
    assert out["widths"] == [352]
    assert out["overflow"] is True


# --- margin collapsing ------------------------------------------------------

def test_adjacent_margins_collapse_to_the_larger(tmp_path):
    path = write(tmp_path, {"container": 800, "column": [
        {"height": 40, "margin_bottom": 16},
        {"height": 40, "margin_top": 24},
    ]})
    assert result(path)["gaps"] == [24]


def test_equal_margins_do_not_add(tmp_path):
    path = write(tmp_path, {"container": 800, "column": [
        {"height": 40, "margin_bottom": 24},
        {"height": 40, "margin_top": 24},
    ]})
    assert result(path)["gaps"] == [24]


def test_negative_and_positive_margins_sum(tmp_path):
    path = write(tmp_path, {"container": 800, "column": [
        {"height": 40, "margin_bottom": 24},
        {"height": 40, "margin_top": -8},
    ]})
    assert result(path)["gaps"] == [16]


def test_two_negative_margins_take_the_more_negative(tmp_path):
    path = write(tmp_path, {"container": 800, "column": [
        {"height": 40, "margin_bottom": -8},
        {"height": 40, "margin_top": -20},
    ]})
    assert result(path)["gaps"] == [-20]


def test_height_includes_first_top_margin_and_gaps(tmp_path):
    path = write(tmp_path, {"container": 800, "column": [
        {"height": 40, "margin_top": 10, "margin_bottom": 16},
        {"height": 40, "margin_top": 24, "margin_bottom": 30},
    ]})
    out = result(path)
    assert out["height"] == 10 + 40 + 24 + 40


def test_single_box_height(tmp_path):
    path = write(tmp_path, {"container": 800, "column": [{"height": 120, "margin_top": 8}]})
    assert result(path)["height"] == 128


def test_empty_column_height_is_zero(tmp_path):
    path = write(tmp_path, {"container": 800, "column": []})
    out = result(path)
    assert out["height"] == 0
    assert out["gaps"] == []


def test_three_boxes_two_gaps(tmp_path):
    path = write(tmp_path, {"container": 800, "column": [
        {"height": 10, "margin_bottom": 4},
        {"height": 10, "margin_top": 12, "margin_bottom": 12},
        {"height": 10, "margin_top": 6},
    ]})
    assert result(path)["gaps"] == [12, 12]


# --- errors -----------------------------------------------------------------

def test_zero_or_negative_width_is_65(tmp_path):
    path = write(tmp_path, {"container": 800, "row": [{"width": -1}]})
    assert run(path).returncode == 65


def test_bad_box_sizing_is_65(tmp_path):
    path = write(tmp_path, {"container": 800, "box_sizing": "weird"})
    assert run(path).returncode == 65


def test_missing_container_is_65(tmp_path):
    path = write(tmp_path, {"row": []})
    assert run(path).returncode == 65


def test_border_box_narrower_than_padding_is_65(tmp_path):
    path = write(tmp_path, {"container": 800, "box_sizing": "border-box",
                            "row": [{"width": 10, "padding": 20}]})
    assert run(path).returncode == 65


def test_usage_is_64():
    assert run().returncode == 64


def test_error_keeps_stdout_clean(tmp_path):
    path = write(tmp_path, {"container": "wide"})
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout.strip() == ""
