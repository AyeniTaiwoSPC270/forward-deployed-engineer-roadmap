"""Hidden tests for FDE-120 Lab 6 — merge.py."""

import csv
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "merge.py"
FIXTURES = LAB / "fixtures"
PRIMARY = FIXTURES / "primary.csv"
SECONDARY = FIXTURES / "secondary.csv"
HEADER = "email,name,signup_date\n"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/merge.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def merged(tmp_path, *args):
    out = tmp_path / "out.csv"
    proc = run(*args, "--out", out)
    assert proc.returncode == 0, proc.stderr
    with out.open(encoding="utf-8", newline="") as fh:
        return proc, list(csv.DictReader(fh))


def test_report_numbers(tmp_path):
    proc, _ = merged(tmp_path, PRIMARY, SECONDARY)
    assert proc.stdout.splitlines()[:5] == [
        "primary: 3 rows",
        "secondary: 3 rows",
        "merged: 4 contacts",
        "duplicates: 2",
        "rejected: 1",
    ]
    assert proc.stdout.strip().endswith("wrote out.csv")


def test_output_columns_and_order(tmp_path):
    _, rows = merged(tmp_path, PRIMARY, SECONDARY)
    assert list(rows[0].keys()) == ["email", "name", "sources", "signup_date"]
    assert [r["email"] for r in rows] == [
        "ada@example.com", "alan@example.com", "edsger@example.com", "grace@example.com",
    ]


def test_sources_values(tmp_path):
    _, rows = merged(tmp_path, PRIMARY, SECONDARY)
    sources = {r["email"]: r["sources"] for r in rows}
    assert sources["ada@example.com"] == "primary"
    assert sources["edsger@example.com"] == "secondary"
    assert sources["alan@example.com"] == "both"
    assert sources["grace@example.com"] == "both"


def test_newer_record_supplies_the_name(tmp_path):
    _, rows = merged(tmp_path, PRIMARY, SECONDARY)
    names = {r["email"]: r["name"] for r in rows}
    assert names["grace@example.com"] == "Grace B. Hopper"
    assert names["alan@example.com"] == "Alan Turing"


def test_earliest_signup_date_is_kept(tmp_path):
    _, rows = merged(tmp_path, PRIMARY, SECONDARY)
    dates = {r["email"]: r["signup_date"] for r in rows}
    assert dates["alan@example.com"] == "2024-12-01"
    assert dates["grace@example.com"] == "2025-02-11"


def test_email_normalised_and_trimmed(tmp_path):
    _, rows = merged(tmp_path, PRIMARY, SECONDARY)
    emails = [r["email"] for r in rows]
    assert "grace@example.com" in emails
    assert all(e == e.strip().lower() for e in emails)


def test_empty_email_rows_are_rejected(tmp_path):
    _, rows = merged(tmp_path, PRIMARY, SECONDARY)
    assert all(r["email"] for r in rows)


def test_tie_on_date_prefers_primary(tmp_path):
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    a.write_text(HEADER + "x@example.com,From Primary,2025-01-01\n", encoding="utf-8")
    b.write_text(HEADER + "X@Example.com,From Secondary,2025-01-01\n", encoding="utf-8")
    _, rows = merged(tmp_path, a, b)
    assert rows[0]["name"] == "From Primary"
    assert rows[0]["sources"] == "both"


def test_same_email_twice_in_one_file_collapses(tmp_path):
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    a.write_text(
        HEADER + "y@example.com,Old Name,2024-01-01\ny@example.com,New Name,2024-06-01\n",
        encoding="utf-8",
    )
    b.write_text(HEADER + "z@example.com,Other,2024-02-02\n", encoding="utf-8")
    proc, rows = merged(tmp_path, a, b)
    assert len(rows) == 2
    assert "duplicates: 1" in proc.stdout
    assert {r["email"]: r["name"] for r in rows}["y@example.com"] == "New Name"


def test_without_out_writes_csv_to_stdout():
    proc = run(PRIMARY, SECONDARY)
    assert proc.returncode == 0
    lines = proc.stdout.strip().splitlines()
    assert lines[0] == "email,name,sources,signup_date"
    assert len(lines) == 5
    assert "primary:" not in proc.stdout


def test_unicode_names_preserved(tmp_path):
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    a.write_text(HEADER + "z@example.com,Zoë Ångström,2025-01-01\n", encoding="utf-8")
    b.write_text(HEADER + "q@example.com,Q,2025-01-01\n", encoding="utf-8")
    _, rows = merged(tmp_path, a, b)
    assert {r["email"]: r["name"] for r in rows}["z@example.com"] == "Zoë Ångström"


def test_bad_date_names_file_and_row(tmp_path):
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    a.write_text(HEADER + "ok@example.com,Fine,2025-01-01\n", encoding="utf-8")
    b.write_text(HEADER + "x@example.com,Broken,31/01/2025\n", encoding="utf-8")
    proc = run(a, b)
    assert proc.returncode == 65
    assert proc.stdout == ""
    assert "secondary row 2" in proc.stderr


def test_missing_column(tmp_path):
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    a.write_text("email,name\nx@example.com,X\n", encoding="utf-8")
    b.write_text(HEADER + "y@example.com,Y,2025-01-01\n", encoding="utf-8")
    proc = run(a, b)
    assert proc.returncode == 65
    assert "missing column signup_date" in proc.stderr


def test_missing_file_exits_66(tmp_path):
    proc = run(tmp_path / "nope.csv", SECONDARY)
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such file" in proc.stderr


def test_no_third_party_imports():
    text = SCRIPT.read_text(encoding="utf-8")
    for banned in ("import requests", "import pandas", "import numpy"):
        assert banned not in text
