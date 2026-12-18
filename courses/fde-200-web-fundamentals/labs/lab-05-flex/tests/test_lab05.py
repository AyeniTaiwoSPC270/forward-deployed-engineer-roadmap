"""Hidden tests for FDE-200 Lab 5 — flex.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "flex.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/flex.py"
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


def test_equal_flex_one(tmp_path):
    path = write(tmp_path, {"container": 600,
                            "items": [{"basis": 0, "grow": 1}, {"basis": 0, "grow": 1}]})
    out = result(path)
    assert out["widths"] == [300, 300]
    assert out["mode"] == "grow"


def test_grow_ratio_two_to_one(tmp_path):
    path = write(tmp_path, {"container": 900,
                            "items": [{"basis": 0, "grow": 1}, {"basis": 0, "grow": 2}]})
    assert result(path)["widths"] == [300, 600]


def test_gap_reduces_free_space(tmp_path):
    path = write(tmp_path, {"container": 600, "gap": 16,
                            "items": [{"basis": 0, "grow": 1}, {"basis": 0, "grow": 1}]})
    out = result(path)
    assert out["free"] == 584
    assert out["widths"] == [292, 292]


def test_flex_auto_starts_from_content(tmp_path):
    path = write(tmp_path, {"container": 600,
                            "items": [{"basis": 100, "grow": 1}, {"basis": 100, "grow": 1}]})
    assert result(path)["widths"] == [300, 300]


def test_no_grow_keeps_basis(tmp_path):
    path = write(tmp_path, {"container": 600,
                            "items": [{"basis": 100}, {"basis": 100}]})
    out = result(path)
    assert out["widths"] == [100, 100]
    assert out["mode"] == "none"


def test_shrink_weighted_by_size(tmp_path):
    path = write(tmp_path, {"container": 300,
                            "items": [{"basis": 200, "shrink": 1}, {"basis": 200, "shrink": 1}]})
    out = result(path)
    assert out["free"] == -100
    assert out["widths"] == [150, 150]
    assert out["mode"] == "shrink"


def test_shrink_zero_prevents_shrinking(tmp_path):
    path = write(tmp_path, {"container": 300,
                            "items": [{"basis": 200, "shrink": 0}, {"basis": 200, "shrink": 1}]})
    out = result(path)
    assert out["widths"] == [200, 100]


def test_uneven_shrink_by_basis(tmp_path):
    path = write(tmp_path, {"container": 300,
                            "items": [{"basis": 300}, {"basis": 100}]})
    out = result(path)
    assert out["widths"] == [225, 75]


def test_remainder_goes_left(tmp_path):
    path = write(tmp_path, {"container": 10,
                            "items": [{"basis": 0, "grow": 1}, {"basis": 0, "grow": 1},
                                      {"basis": 0, "grow": 1}]})
    out = result(path)
    assert out["widths"] == [4, 3, 3]
    assert sum(out["widths"]) == 10


def test_overflow_when_shrink_is_zero(tmp_path):
    path = write(tmp_path, {"container": 100,
                            "items": [{"basis": 80, "shrink": 0}, {"basis": 80, "shrink": 0}]})
    assert result(path)["overflow"] is True


def test_single_item_grows_to_fill(tmp_path):
    path = write(tmp_path, {"container": 500, "items": [{"basis": 100, "grow": 1}]})
    assert result(path)["widths"] == [500]


def test_three_equal_items_with_gap(tmp_path):
    path = write(tmp_path, {"container": 1000, "gap": 20,
                            "items": [{"basis": 0, "grow": 1}] * 3})
    out = result(path)
    assert out["widths"] == [320, 320, 320]
    assert out["free"] == 960


def test_negative_free_with_no_shrink_weights(tmp_path):
    path = write(tmp_path, {"container": 100,
                            "items": [{"basis": 200, "shrink": 0}]})
    out = result(path)
    assert out["widths"] == [200]
    assert out["overflow"] is True


def test_negative_container_is_65(tmp_path):
    path = write(tmp_path, {"container": -1, "items": [{"basis": 0}]})
    assert run(path).returncode == 65


def test_empty_items_is_65(tmp_path):
    path = write(tmp_path, {"container": 100, "items": []})
    assert run(path).returncode == 65


def test_non_numeric_grow_is_65(tmp_path):
    path = write(tmp_path, {"container": 100, "items": [{"basis": 0, "grow": "lots"}]})
    assert run(path).returncode == 65


def test_usage_is_64():
    assert run().returncode == 64
