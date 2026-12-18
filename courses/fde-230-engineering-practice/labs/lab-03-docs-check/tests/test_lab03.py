"""Hidden tests for FDE-230 Lab 3 — doccheck.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "doccheck.py"
sys.path.insert(0, str(LAB / "submission"))

from doccheck import check  # noqa: E402

GOOD_README = """# Project

## Quick start
Run it.

## Configuration
Nothing.

## Tests
`pytest`.

## Deploy
`make deploy`.
"""

GOOD_ADR = """# 7. Money as integer cents

Date: 2027-05-12
Status: Accepted

## Context
Floats round badly.

## Decision
Use cents.

## Consequences
Migration required.
"""


def make_repo(tmp_path, readme=GOOD_README, adr=None, extra=None):
    root = tmp_path / "repo"
    root.mkdir()
    if readme is not None:
        (root / "README.md").write_text(readme, encoding="utf-8")
    if adr is not None:
        adr_dir = root / "docs" / "adr"
        adr_dir.mkdir(parents=True)
        for name, text in adr.items():
            (adr_dir / name).write_text(text, encoding="utf-8")
    for name, text in (extra or {}).items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def codes(report):
    return [f["code"] for f in report["findings"]]


def run(tmp_path, target=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(target or tmp_path / "repo")],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    return proc


def test_clean_repo_passes(tmp_path):
    report = check(make_repo(tmp_path))
    assert report["findings"] == []
    assert report["status"] == "clean"
    assert report["exit"] == 0


def test_report_shape(tmp_path):
    report = check(make_repo(tmp_path))
    assert set(report) == {"summary", "findings", "status", "exit"}
    assert set(report["summary"]) == {"files", "checked_links", "blocking"}


def test_missing_readme_blocks(tmp_path):
    report = check(make_repo(tmp_path, readme=None))
    assert "missing_readme" in codes(report)
    finding = next(f for f in report["findings"] if f["code"] == "missing_readme")
    assert finding["severity"] == "blocking"
    assert finding["line"] == 0
    assert report["exit"] == 1


@pytest.mark.parametrize("heading", ["Quick start", "Configuration", "Tests", "Deploy"])
def test_missing_section_warns(tmp_path, heading):
    readme = GOOD_README.replace(f"## {heading}", "## Something else")
    report = check(make_repo(tmp_path, readme=readme))
    finding = next(f for f in report["findings"] if f["code"] == "missing_section")
    assert heading.lower() in finding["message"].lower()
    assert report["status"] == "clean"


def test_section_match_is_case_insensitive(tmp_path):
    readme = GOOD_README.replace("## Quick start", "## QUICK START")
    report = check(make_repo(tmp_path, readme=readme))
    assert "missing_section" not in codes(report)


def test_headings_in_code_fence_do_not_count(tmp_path):
    readme = "# Project\n\n```\n## Quick start\n## Tests\n## Deploy\n## Configuration\n```\n"
    report = check(make_repo(tmp_path, readme=readme))
    assert codes(report).count("missing_section") == 4


def test_broken_relative_link_blocks(tmp_path):
    readme = GOOD_README + "\nSee [the runbook](docs/runbooks/checkout.md).\n"
    report = check(make_repo(tmp_path, readme=readme))
    finding = next(f for f in report["findings"] if f["code"] == "broken_link")
    assert finding["severity"] == "blocking"
    assert finding["file"] == "README.md"
    assert finding["line"] == 15
    assert "docs/runbooks/checkout.md" in finding["message"]
    assert report["exit"] == 1


def test_existing_relative_link_passes(tmp_path):
    readme = GOOD_README + "\nSee [the ADR](docs/adr/0007-money.md).\n"
    report = check(
        make_repo(tmp_path, readme=readme, adr={"0007-money.md": GOOD_ADR})
    )
    assert "broken_link" not in codes(report)


def test_http_links_are_not_checked(tmp_path):
    readme = GOOD_README + "\nSee [docs](https://example.com/missing).\n"
    report = check(make_repo(tmp_path, readme=readme))
    assert "broken_link" not in codes(report)
    assert report["summary"]["checked_links"] == 0


def test_anchor_only_link_is_not_checked(tmp_path):
    readme = GOOD_README + "\nSee [deploy](#deploy).\n"
    report = check(make_repo(tmp_path, readme=readme))
    assert report["summary"]["checked_links"] == 0


def test_link_with_anchor_checks_the_file(tmp_path):
    readme = GOOD_README + "\nSee [section](docs/guide.md#setup).\n"
    report = check(make_repo(tmp_path, readme=readme))
    assert "broken_link" in codes(report)


def test_links_in_code_fences_are_ignored(tmp_path):
    readme = GOOD_README + "\n```\n[broken](nope.md)\n```\n"
    report = check(make_repo(tmp_path, readme=readme))
    assert "broken_link" not in codes(report)


def test_good_adr_passes(tmp_path):
    report = check(make_repo(tmp_path, adr={"0007-money.md": GOOD_ADR}))
    assert report["findings"] == []


def test_bad_adr_name_warns(tmp_path):
    report = check(make_repo(tmp_path, adr={"money.md": GOOD_ADR}))
    finding = next(f for f in report["findings"] if f["code"] == "bad_adr_name")
    assert finding["severity"] == "warning"
    assert report["status"] == "clean"


def test_adr_without_decision_warns(tmp_path):
    adr = GOOD_ADR.replace("## Decision", "## Plan")
    report = check(make_repo(tmp_path, adr={"0007-money.md": adr}))
    finding = next(f for f in report["findings"] if f["code"] == "adr_missing_heading")
    assert "Decision" in finding["message"]


def test_adr_missing_multiple_headings(tmp_path):
    report = check(make_repo(tmp_path, adr={"0007-money.md": "# 7. Money\n"}))
    assert codes(report).count("adr_missing_heading") == 3


def test_badly_named_adr_skips_heading_check(tmp_path):
    report = check(make_repo(tmp_path, adr={"money.md": "# 7. Money\n"}))
    assert "adr_missing_heading" not in codes(report)


def test_summary_counts(tmp_path):
    readme = GOOD_README + "\n[a](missing.md) [b](https://x.test)\n"
    root = make_repo(tmp_path, readme=readme, extra={"docs/guide.md": "# Guide\n"})
    report = check(root)
    assert report["summary"]["files"] == 2
    assert report["summary"]["checked_links"] == 1
    assert report["summary"]["blocking"] == 1


def test_findings_sorted(tmp_path):
    readme = GOOD_README + "\n[z](z.md)\n[a](a.md)\n"
    report = check(make_repo(tmp_path, readme=readme))
    keys = [(f["file"], f["line"], f["code"]) for f in report["findings"]]
    assert keys == sorted(keys)


def test_multiple_broken_links(tmp_path):
    readme = GOOD_README + "\n[a](a.md)\n[b](b.md)\n"
    report = check(make_repo(tmp_path, readme=readme))
    assert codes(report).count("broken_link") == 2


def test_cli_clean_exits_0(tmp_path):
    make_repo(tmp_path)
    proc = run(tmp_path)
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["status"] == "clean"


def test_cli_blocked_exits_1(tmp_path):
    make_repo(tmp_path, readme=None)
    proc = run(tmp_path)
    assert proc.returncode == 1
    assert json.loads(proc.stdout)["status"] == "blocked"


def test_cli_missing_directory_exits_2(tmp_path):
    proc = run(tmp_path, target=tmp_path / "nope")
    assert proc.returncode == 2
    assert proc.stdout.strip() == "null"
    assert "invalid input" in proc.stderr


def test_cli_usage_exits_2(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    assert proc.returncode == 2
    assert "usage" in proc.stderr
