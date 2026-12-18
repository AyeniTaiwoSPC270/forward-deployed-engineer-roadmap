"""Hidden tests for FDE-120 Lab 4 — parselog.py."""

import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "parselog.py"
FIXTURES = LAB / "fixtures"
LOG = FIXTURES / "service.log"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/parselog.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def out(*args):
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def test_title_and_totals():
    lines = out(LOG).splitlines()
    assert lines[0] == "Log report for service.log"
    assert lines[1] == "lines: 9  parsed: 8  malformed: 1"


def test_level_counts_in_fixed_order():
    lines = out(LOG).splitlines()
    block = [line.split() for line in lines[2:6]]
    assert block == [["DEBUG", "1"], ["INFO", "3"], ["WARN", "1"], ["ERROR", "3"]]


def test_error_count():
    assert "Error count: 3" in out(LOG)


def test_top_messages_grouped_and_ranked():
    lines = out(LOG).splitlines()
    start = lines.index("Top messages (3):")
    assert lines[start + 1] == "    2  gateway timeout"
    assert lines[start + 2] == "    1  connection refused"
    assert lines[start + 3] == "    1  queue depth 120"


def test_top_limit():
    text = out(LOG, "--top", "1")
    lines = text.splitlines()
    start = lines.index("Top messages (1):")
    assert lines[start + 1].strip().endswith("gateway timeout")
    assert "connection refused" not in text


def test_services_summary():
    text = out(LOG)
    tail = text.split("Services:")[1]
    assert "api: 3" in tail
    assert tail.strip().splitlines()[0].strip() == "api: 3"


def test_malformed_reported_but_not_fatal():
    proc = run(LOG)
    assert proc.returncode == 0
    assert "malformed: 1" in proc.stdout


def test_strict_rejects_malformed():
    proc = run(LOG, "--strict")
    assert proc.returncode == 65
    assert proc.stdout == ""
    assert "malformed" in proc.stderr


def test_blank_lines_are_not_malformed(tmp_path):
    path = tmp_path / "spaced.log"
    path.write_text("\n2026-01-01T00:00:00Z INFO api: ok\n\n\n", encoding="utf-8")
    text = out(path)
    assert "lines: 1  parsed: 1  malformed: 0" in text


def test_no_warnings_or_errors_shows_none(tmp_path):
    path = tmp_path / "clean.log"
    path.write_text("2026-01-01T00:00:00Z INFO api: ok\n", encoding="utf-8")
    assert "  (none)" in out(path)


def test_messages_with_numbers_are_not_merged(tmp_path):
    path = tmp_path / "numbers.log"
    path.write_text(
        "2026-01-01T00:00:00Z ERROR db: timeout after 3s\n"
        "2026-01-01T00:00:01Z ERROR db: timeout after 9s\n",
        encoding="utf-8",
    )
    lines = out(path).splitlines()
    start = lines.index("Top messages (3):")
    assert lines[start + 1].strip().endswith("timeout after 3s")
    assert lines[start + 2].strip().endswith("timeout after 9s")


def test_levels_are_case_sensitive(tmp_path):
    path = tmp_path / "lower.log"
    path.write_text("2026-01-01T00:00:00Z info api: ok\n", encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0
    assert "malformed: 1" in proc.stdout


def test_missing_file_exits_66(tmp_path):
    proc = run(tmp_path / "nope.log")
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such file" in proc.stderr


def test_empty_file_exits_65(tmp_path):
    path = tmp_path / "empty.log"
    path.write_text("", encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_top_zero_exits_2():
    proc = run(LOG, "--top", "0")
    assert proc.returncode == 2
    assert proc.stdout == ""


def test_no_third_party_imports():
    text = SCRIPT.read_text(encoding="utf-8")
    for banned in ("import requests", "import pandas", "import numpy"):
        assert banned not in text
