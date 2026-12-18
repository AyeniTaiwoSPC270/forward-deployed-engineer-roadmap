"""Hidden tests for FDE-120 Lab 5 — dig.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "dig.py"
DATA = LAB / "fixtures" / "response.json"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/dig.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def out(*args):
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def test_scalar_string():
    assert out(DATA, "owner.name").strip() == "Zoë Ångström"


def test_number_is_printed_plain():
    assert out(DATA, "limits.rps").strip() == "50"


def test_boolean_and_null():
    assert out(DATA, "features.refunds").strip() == "true"
    assert out(DATA, "features.invoices").strip() == "null"


def test_list_index():
    assert out(DATA, "regions.1").strip() == "us-east-1"
    assert out(DATA, "regions.0").strip() == "eu-west-1"


def test_object_is_pretty_printed_json():
    text = out(DATA, "owner")
    data = json.loads(text)
    assert data == {"name": "Zoë Ångström", "email": "zoe@example.com"}
    assert "\n  " in text


def test_empty_path_returns_whole_document():
    data = json.loads(out(DATA))
    assert data["service"] == "billing"
    assert data["limits"]["tiers"]["paid"] == 50


def test_dotted_path_through_three_levels():
    assert out(DATA, "limits.tiers.free").strip() == "5"


def test_missing_key_names_the_segment():
    proc = run(DATA, "limits.nope")
    assert proc.returncode == 65
    assert proc.stdout == ""
    assert "no such key: nope" in proc.stderr
    assert "limits.nope" in proc.stderr


def test_index_out_of_range():
    proc = run(DATA, "regions.9")
    assert proc.returncode == 65
    assert "index out of range" in proc.stderr


def test_non_numeric_index_on_list():
    proc = run(DATA, "regions.first")
    assert proc.returncode == 65
    assert "expected an index" in proc.stderr


def test_descend_into_scalar():
    proc = run(DATA, "limits.rps.extra")
    assert proc.returncode == 65
    assert "cannot descend into int" in proc.stderr


def test_default_covers_missing_key():
    assert out(DATA, "limits.nope", "--default", "unknown").strip() == "unknown"


def test_default_is_not_used_on_success():
    assert out(DATA, "limits.rps", "--default", "unknown").strip() == "50"


def test_list_keys_of_object():
    assert out(DATA, "owner", "--list").split() == ["name", "email"]


def test_list_of_array():
    assert out(DATA, "regions", "--list").split() == ["eu-west-1", "us-east-1"]


def test_list_on_scalar_fails():
    proc = run(DATA, "version", "--list")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_invalid_json_reports_position(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"a": 1,}\n', encoding="utf-8")
    proc = run(bad, "a")
    assert proc.returncode == 65
    assert proc.stdout == ""
    assert "invalid json" in proc.stderr
    assert "line 1" in proc.stderr


def test_missing_file_exits_66(tmp_path):
    proc = run(tmp_path / "nope.json", "a")
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such file" in proc.stderr


def test_double_dots_are_ignored(tmp_path):
    path = tmp_path / "a.json"
    path.write_text('{"a": {"b": 7}}', encoding="utf-8")
    assert out(path, "a..b").strip() == "7"


def test_no_third_party_imports():
    text = SCRIPT.read_text(encoding="utf-8")
    for banned in ("import requests", "import pandas", "import numpy"):
        assert banned not in text
