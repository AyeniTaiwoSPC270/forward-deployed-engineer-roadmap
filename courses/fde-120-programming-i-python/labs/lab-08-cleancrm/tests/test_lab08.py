"""Hidden tests for FDE-120 Lab 8 — cleancrm.py."""

import csv
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "cleancrm.py"
FIXTURES = LAB / "fixtures"
DIRTY = FIXTURES / "contacts_dirty.csv"
HEADER = "name,email,phone,company\n"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/cleancrm.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def cleaned(tmp_path, path=DIRTY):
    out = tmp_path / "out"
    proc = run(path, "--out-dir", out)
    assert proc.returncode == 0, proc.stderr
    with (out / "contacts.csv").open(encoding="utf-8", newline="") as fh:
        contacts = list(csv.DictReader(fh))
    with (out / "rejects.csv").open(encoding="utf-8", newline="") as fh:
        rejects = list(csv.DictReader(fh))
    return proc, contacts, rejects


def test_report_numbers(tmp_path):
    proc, _, _ = cleaned(tmp_path)
    assert proc.stdout.splitlines() == [
        "rows: 8", "accepted: 4", "rejected: 4", "duplicates: 1",
        "wrote contacts.csv, rejects.csv",
    ]


def test_contacts_columns_and_rows(tmp_path):
    _, contacts, _ = cleaned(tmp_path)
    assert list(contacts[0].keys()) == ["email", "name", "phone", "company"]
    assert [c["email"] for c in contacts] == [
        "ada@example.com", "grace@example.com", "zoe@example.se", "barbara@example.com",
    ]


def test_name_and_company_whitespace_collapsed(tmp_path):
    _, contacts, _ = cleaned(tmp_path)
    assert contacts[0]["name"] == "Ada Lovelace"
    assert contacts[0]["company"] == "Analytical Engines Ltd"


def test_email_lowercased(tmp_path):
    _, contacts, _ = cleaned(tmp_path)
    assert contacts[0]["email"] == "ada@example.com"


def test_phone_formats(tmp_path):
    _, contacts, _ = cleaned(tmp_path)
    phones = {c["email"]: c["phone"] for c in contacts}
    assert phones["ada@example.com"] == "+15550109999"
    assert phones["grace@example.com"] == "+15550101234"
    assert phones["zoe@example.se"] == "+468123456"
    assert phones["barbara@example.com"] == "+15550105555"


def test_rejects_have_reasons_and_rows(tmp_path):
    _, _, rejects = cleaned(tmp_path)
    rows = {r["row"]: r["reason"] for r in rejects}
    assert rows == {"4": "invalid email", "5": "invalid phone", "6": "missing name", "7": "duplicate"}


def test_rejects_keep_original_values(tmp_path):
    _, _, rejects = cleaned(tmp_path)
    alan = next(r for r in rejects if r["row"] == "4")
    assert alan["email"] == "alan@@example.com"
    assert alan["phone"] == "+44 20 7946 0958"
    edsger = next(r for r in rejects if r["row"] == "5")
    assert edsger["name"] == " Edsger  Dijkstra"


def test_rejects_header(tmp_path):
    _, _, rejects = cleaned(tmp_path)
    assert list(rejects[0].keys()) == ["row", "reason", "name", "email", "phone", "company"]


def test_duplicate_keeps_first_occurrence(tmp_path):
    _, contacts, rejects = cleaned(tmp_path)
    assert sum(c["email"] == "ada@example.com" for c in contacts) == 1
    dup = next(r for r in rejects if r["reason"] == "duplicate")
    assert dup["row"] == "7"


def test_unicode_preserved(tmp_path):
    _, contacts, _ = cleaned(tmp_path)
    assert {c["email"]: c["name"] for c in contacts}["zoe@example.se"] == "Zoë Ångström"


def test_email_without_tld_rejected(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text(HEADER + "Jo Bloggs,jo@localhost,5550101234,\n", encoding="utf-8")
    _, contacts, rejects = cleaned(tmp_path, path)
    assert contacts == []
    assert rejects[0]["reason"] == "invalid email"


def test_email_with_spaces_rejected(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text(HEADER + "Jo Bloggs,jo @example.com,5550101234,\n", encoding="utf-8")
    _, _, rejects = cleaned(tmp_path, path)
    assert rejects[0]["reason"] == "invalid email"


def test_one_character_name_rejected(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text(HEADER + "J,jo@example.com,5550101234,\n", encoding="utf-8")
    _, _, rejects = cleaned(tmp_path, path)
    assert rejects[0]["reason"] == "missing name"


def test_uk_international_number(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text(HEADER + "Jo Bloggs,jo@example.co.uk,+44 20 7946 0958,\n", encoding="utf-8")
    _, contacts, _ = cleaned(tmp_path, path)
    assert contacts[0]["phone"] == "+442079460958"


def test_short_international_number_rejected(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text(HEADER + "Jo Bloggs,jo@example.com,+44123,\n", encoding="utf-8")
    _, _, rejects = cleaned(tmp_path, path)
    assert rejects[0]["reason"] == "invalid phone"


def test_out_dir_is_created(tmp_path):
    out = tmp_path / "nested" / "deeper"
    proc = run(DIRTY, "--out-dir", out)
    assert proc.returncode == 0
    assert (out / "contacts.csv").is_file()
    assert (out / "rejects.csv").is_file()


def test_missing_file_exits_66(tmp_path):
    proc = run(tmp_path / "nope.csv", "--out-dir", tmp_path / "out")
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such file" in proc.stderr


def test_missing_column_exits_65(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("name,email,phone\nJo,jo@example.com,5550101234\n", encoding="utf-8")
    proc = run(path, "--out-dir", tmp_path / "out")
    assert proc.returncode == 65
    assert "missing column company" in proc.stderr


def test_empty_file_exits_65(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("", encoding="utf-8")
    proc = run(path, "--out-dir", tmp_path / "out")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_no_output_written_on_failure(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("", encoding="utf-8")
    out = tmp_path / "out"
    run(path, "--out-dir", out)
    assert not (out / "contacts.csv").exists()


def test_no_third_party_imports():
    text = SCRIPT.read_text(encoding="utf-8")
    for banned in ("import requests", "import pandas", "import numpy"):
        assert banned not in text
