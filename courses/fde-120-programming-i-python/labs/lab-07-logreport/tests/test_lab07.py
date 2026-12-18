"""Hidden tests for FDE-120 Lab 7 — the logreport package."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SUBMISSION = LAB / "submission"
FIXTURES = LAB / "fixtures"
LOG = FIXTURES / "service.log"

sys.path.insert(0, str(SUBMISSION))

logreport = pytest.importorskip("logreport")
parser_mod = pytest.importorskip("logreport.parser")
report_mod = pytest.importorskip("logreport.report")


def run_module(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH=str(SUBMISSION))
    return subprocess.run(
        [sys.executable, "-m", "logreport", *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(SUBMISSION), env=env,
    )


def test_package_exports():
    for name in ("Entry", "LogError", "Report", "load", "parse_line"):
        assert hasattr(logreport, name)
    assert isinstance(logreport.__version__, str)


def test_package_is_split_into_modules():
    for name in ("__init__.py", "__main__.py", "parser.py", "report.py", "cli.py"):
        assert (SUBMISSION / "logreport" / name).is_file(), name


def test_parse_line_returns_entry():
    entry = logreport.parse_line("2026-03-04T09:13:02Z ERROR payment: gateway timeout")
    assert entry.timestamp == "2026-03-04T09:13:02Z"
    assert entry.level == "ERROR"
    assert entry.service == "payment"
    assert entry.message == "gateway timeout"
    assert entry.as_dict()["service"] == "payment"


def test_parse_line_rejects_junk():
    assert logreport.parse_line("not a log line") is None
    assert logreport.parse_line("") is None
    assert logreport.parse_line("2026-03-04T09:13:02Z TRACE api: nope") is None


def test_entry_is_immutable():
    entry = logreport.parse_line("2026-03-04T09:13:02Z INFO api: ok")
    with pytest.raises(Exception):
        entry.level = "ERROR"


def test_load_counts_malformed():
    entries, malformed = logreport.load(LOG)
    assert len(entries) == 6
    assert malformed == 1


def test_load_missing_file():
    with pytest.raises(FileNotFoundError):
        logreport.load(LAB / "nope.log")


def test_load_empty_file_raises_logerror(tmp_path):
    empty = tmp_path / "empty.log"
    empty.write_text("\n\n", encoding="utf-8")
    with pytest.raises(logreport.LogError):
        logreport.load(empty)


def test_report_counts_has_all_levels():
    entries, malformed = logreport.load(LOG)
    report = logreport.Report(entries, malformed, "service.log")
    assert report.counts() == {"DEBUG": 1, "INFO": 2, "WARN": 1, "ERROR": 2}
    assert len(report) == 6
    assert len(report.errors()) == 2


def test_report_top_messages():
    entries, _ = logreport.load(LOG)
    report = logreport.Report(entries)
    assert report.top_messages(2) == [("gateway timeout", 2), ("queue depth 120", 1)]


def test_report_services_ordering():
    entries, _ = logreport.load(LOG)
    report = logreport.Report(entries)
    assert report.services()[:2] == [("api", 2), ("payment", 2)]
    assert [name for name, _ in report.services()] == ["api", "payment", "cache", "worker"]


def test_report_as_dict_shape():
    entries, malformed = logreport.load(LOG)
    data = logreport.Report(entries, malformed, "service.log").as_dict()
    assert data["source"] == "service.log"
    assert data["lines"] == 7
    assert data["levels"]["ERROR"] == 2
    assert data["top"][0] == {"message": "gateway timeout", "count": 2}
    assert data["services"]["api"] == 2


def test_cli_text_output():
    proc = run_module(LOG)
    assert proc.returncode == 0, proc.stderr
    lines = proc.stdout.splitlines()
    assert lines[0] == "Log report for service.log"
    assert lines[1] == "lines: 7  parsed: 6  malformed: 1"
    assert "    2  gateway timeout" in proc.stdout


def test_cli_json_output():
    proc = run_module(LOG, "--json")
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    assert data["parsed"] == 6
    assert data["top"][0]["count"] == 2


def test_cli_top_flag():
    proc = run_module(LOG, "--top", "1")
    assert "Top messages (1):" in proc.stdout
    assert "queue depth 120" not in proc.stdout


def test_cli_missing_file_exits_66(tmp_path):
    proc = run_module(tmp_path / "nope.log")
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such file" in proc.stderr


def test_cli_top_zero_exits_2():
    proc = run_module(LOG, "--top", "0")
    assert proc.returncode == 2
    assert proc.stdout == ""


def test_no_third_party_imports():
    for path in (SUBMISSION / "logreport").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        for banned in ("import requests", "import pandas", "import numpy"):
            assert banned not in text, path.name
