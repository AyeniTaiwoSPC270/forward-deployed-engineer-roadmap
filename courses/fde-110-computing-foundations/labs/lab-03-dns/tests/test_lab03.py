"""Hidden tests for FDE-110 Lab 3 — dnscheck.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "dnscheck.py"
FIXTURES = LAB / "fixtures"


def run(zone, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(zone), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
    )


def report(zone):
    proc = run(zone)
    assert proc.returncode in (0, 1), proc.stderr
    return proc, json.loads(proc.stdout)


def kinds(issues, line=None):
    return [i["kind"] for i in issues if line is None or i["line"] == line]


def write(tmp_path, text):
    path = tmp_path / "zone.txt"
    path.write_text(text, encoding="utf-8")
    return path


def test_good_zone_is_clean():
    proc, got = report(FIXTURES / "good.zone")
    assert got["ok"] is True
    assert got["issues"] == []
    assert got["records"] == 7
    assert proc.returncode == 0


def test_bad_zone_reports_each_kind():
    proc, got = report(FIXTURES / "bad.zone")
    assert got["ok"] is False
    assert proc.returncode == 1
    assert "cname_at_apex" in kinds(got["issues"])
    assert "cname_conflict" in kinds(got["issues"])
    assert "cname_loop" in kinds(got["issues"])
    assert "bad_a" in kinds(got["issues"], 6)
    assert "missing_target" in kinds(got["issues"], 7)
    assert "duplicate" in kinds(got["issues"], 10)


def test_issues_are_sorted_by_line():
    _, got = report(FIXTURES / "bad.zone")
    lines = [i["line"] for i in got["issues"]]
    assert lines == sorted(lines)


def test_duplicate_is_reported_once_on_later_line():
    _, got = report(FIXTURES / "bad.zone")
    dups = [i for i in got["issues"] if i["kind"] == "duplicate"]
    assert len(dups) == 1
    assert dups[0]["line"] == 10


def test_cname_loop_includes_both_participants():
    _, got = report(FIXTURES / "bad.zone")
    loop_names = {i["name"] for i in got["issues"] if i["kind"] == "cname_loop"}
    assert "api.example.com." in loop_names
    assert "www.example.com." in loop_names


def test_relative_and_absolute_names_are_equivalent(tmp_path):
    zone = write(
        tmp_path,
        "$ORIGIN example.com.\n"
        "@ 300 IN NS ns1.example.com.\n"
        "ns1 300 IN A 192.0.2.1\n"
        "www 300 IN CNAME target\n"
        "target 300 IN A 192.0.2.2\n"
        "alias 300 IN CNAME target.example.com.\n",
    )
    proc, got = report(zone)
    assert got["issues"] == [], got["issues"]
    assert proc.returncode == 0


def test_missing_address_for_mx_target(tmp_path):
    zone = write(
        tmp_path,
        "$ORIGIN example.com.\n"
        "@ 300 IN NS ns1.example.com.\n"
        "ns1 300 IN A 192.0.2.1\n"
        "@ 300 IN MX 10 mail.example.com.\n",
    )
    _, got = report(zone)
    assert [i["kind"] for i in got["issues"]] == ["missing_target"]
    assert got["issues"][0]["line"] == 4


def test_mx_target_with_cname_counts_as_present(tmp_path):
    zone = write(
        tmp_path,
        "$ORIGIN example.com.\n"
        "@ 300 IN NS ns1.example.com.\n"
        "ns1 300 IN A 192.0.2.1\n"
        "@ 300 IN MX 10 mail.example.com.\n"
        "mail 300 IN CNAME ns1.example.com.\n",
    )
    _, got = report(zone)
    assert got["issues"] == []


def test_no_ns_at_apex(tmp_path):
    zone = write(
        tmp_path,
        "$ORIGIN example.com.\n@ 300 IN A 192.0.2.1\nns1 300 IN NS ns2.example.com.\nns2 300 IN A 192.0.2.2\n",
    )
    _, got = report(zone)
    assert "no_ns" in kinds(got["issues"])


def test_unknown_type_is_an_issue_not_a_crash(tmp_path):
    zone = write(
        tmp_path,
        "$ORIGIN example.com.\n@ 300 IN NS ns1.example.com.\nns1 300 IN A 192.0.2.1\nsrv 300 IN WKS 10 1 2\n",
    )
    proc, got = report(zone)
    assert "unknown_type" in kinds(got["issues"])
    assert proc.returncode == 1


def test_comments_and_blank_lines_do_not_count():
    proc, got = report(FIXTURES / "good.zone")
    assert got["records"] == 7


def test_missing_file_exits_66():
    proc = run(FIXTURES / "nope.zone")
    assert proc.returncode == 66
    assert proc.stdout == ""


def test_missing_argument_exits_64():
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)], capture_output=True, text=True, encoding="utf-8"
    )
    assert proc.returncode == 64
    assert proc.stdout == ""


def test_stdout_is_json_even_when_dirty():
    proc = run(FIXTURES / "bad.zone")
    json.loads(proc.stdout)
    assert proc.stdout.count("\n") == 1
