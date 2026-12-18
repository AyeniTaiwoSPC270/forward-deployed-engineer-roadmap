"""Hidden tests for FDE-120 Lab 2 — textkit.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "textkit.py"
FIXTURES = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/textkit.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def out(*args):
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


@pytest.mark.parametrize("text,expected", [
    ("  Café Münster  ", "cafe-munster"),
    ("Ångström 2.0", "angstrom-2-0"),
    ("Hello, World!", "hello-world"),
    ("a   b", "a-b"),
    ("don't", "don-t"),
    ("Already Slugged", "already-slugged"),
    ("x_y", "x-y"),
])
def test_slug(text, expected):
    assert out("slug", text).strip() == expected


def test_slug_dash_input_needs_terminator():
    assert out("slug", "--", "--Already-Slugged--").strip() == "already-slugged"
    assert out("slug", "--", "---").strip() == ""


def test_slug_is_ascii():
    result = out("slug", "Ça va très bien").strip()
    assert result == "ca-va-tres-bien"
    assert result.isascii()


def test_fold_shape_and_numbers():
    data = json.loads(out("fold", FIXTURES / "names.txt"))
    assert data["count"] == 5
    assert [row["line"] for row in data["lines"]] == [1, 2, 3, 4, 6]


def test_fold_accents():
    data = json.loads(out("fold", FIXTURES / "names.txt"))
    rows = data["lines"]
    assert rows[0]["folded"] == "Cafe Munster"
    assert rows[1]["folded"] == "Angstrom 2.0"
    assert rows[2]["folded"] == "  Hello, World!  "


def test_fold_keeps_original_untouched():
    data = json.loads(out("fold", FIXTURES / "names.txt"))
    assert data["lines"][0]["original"] == "Café Münster"


def test_stats_fields():
    data = json.loads(out("stats", FIXTURES / "names.txt"))
    assert data["words"] == 10
    assert data["lines"] == 6
    assert data["unique_words"] == 10
    assert data["longest_word"] == "Ångström"
    assert data["mean_word_length"] == 5.3


def test_stats_empty_file(tmp_path):
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    data = json.loads(out("stats", empty))
    assert data["words"] == 0
    assert data["longest_word"] == ""
    assert data["mean_word_length"] == 0.0
    assert data["unique_words"] == 0


def test_stats_replacement_chars(tmp_path):
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"ok\n\xff\xfe broken\n")
    data = json.loads(out("stats", bad))
    assert data["replacement_chars"] == 2
    assert data["words"] == 3


def test_missing_file_exits_66():
    proc = run("stats", LAB / "nope-does-not-exist.txt")
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such file" in proc.stderr


def test_fold_missing_file_exits_66():
    proc = run("fold", LAB / "nope.txt")
    assert proc.returncode == 66
    assert proc.stdout == ""


def test_wrap_width(tmp_path):
    long = tmp_path / "long.txt"
    long.write_text(" ".join(["word"] * 30), encoding="utf-8")
    text = out("wrap", 20, long)
    lines = [line for line in text.splitlines() if line]
    assert lines
    assert all(len(line) <= 20 for line in lines)
    assert " ".join(lines).split() == ["word"] * 30


def test_wrap_rejects_narrow_width(tmp_path):
    long = tmp_path / "long.txt"
    long.write_text("hello there", encoding="utf-8")
    proc = run("wrap", 5, long)
    assert proc.returncode == 64
    assert proc.stdout == ""


def test_unknown_command_exits_2():
    proc = run("bogus")
    assert proc.returncode == 2
    assert proc.stdout == ""


def test_no_third_party_imports():
    text = SCRIPT.read_text(encoding="utf-8")
    for banned in ("requests", "pandas", "numpy"):
        assert banned not in text
