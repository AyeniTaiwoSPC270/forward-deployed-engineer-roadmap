"""A1 · Data wrangling in pure Python — 20 points.

CLI contract (this is part of the brief):

    python wrangle.py <csv> --start YYYY-MM-DD --end YYYY-MM-DD [--json]

    default output : a fixed-width table, one row per region, sorted by total
                     revenue descending, with a header row and a total line
    --json output  : [{"region": "north", "total": 130.49}, ...] sorted the
                     same way, regions lowercased
    bad input      : exit code 2 and a message on stderr — never a traceback

Checked here: filtering, grouping, sorting, JSON shape, and the four failure
modes the brief names (missing file, bad date, empty result, non-numeric amount).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import submission

POINTS = 20


@pytest.fixture(scope="module")
def script() -> Path:
    return submission("A1", "wrangle.py")


def run(script: Path, *args: str, timeout: int = 30) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def run_json(script: Path, csv: Path, start: str, end: str) -> list[dict]:
    proc = run(script, str(csv), "--start", start, "--end", end, "--json")
    assert proc.returncode == 0, f"expected exit 0, got {proc.returncode}\nstderr:\n{proc.stderr}"
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        pytest.fail(f"stdout is not valid JSON ({exc}). Got:\n{proc.stdout[:500]}")
    assert isinstance(data, list), f"expected a list of regions, got {type(data).__name__}"
    return data


def test_filters_by_date_range(script, sales_csv):
    rows = run_json(script, sales_csv, "2027-01-01", "2027-01-31")
    regions = {r["region"].lower() for r in rows}
    # The 2026-12-31 row and the 2027-02-01 row are outside the window; East's
    # only in-window row is the unparseable one, so East must not appear.
    assert "west" not in regions, "a 2026 row leaked into a January window"
    assert "east" not in regions, "a non-numeric amount was counted instead of rejected"


def test_groups_by_region_case_insensitively(script, sales_csv):
    rows = run_json(script, sales_csv, "2027-01-01", "2027-01-31")
    assert len(rows) == len({r["region"].lower() for r in rows}), (
        "the same region appears twice with different casing — normalise before grouping"
    )
    north = [r for r in rows if r["region"].lower() == "north"]
    assert len(north) == 1, "North and NORTH must be one group"
    assert north[0]["total"] == pytest.approx(120.50 + 99.99, abs=0.01)


def test_sorted_by_total_descending(script, sales_csv):
    rows = run_json(script, sales_csv, "2027-01-01", "2027-01-31")
    totals = [r["total"] for r in rows]
    assert totals == sorted(totals, reverse=True), f"not sorted by total: {totals}"


def test_totals_are_numbers_not_strings(script, sales_csv):
    rows = run_json(script, sales_csv, "2027-01-01", "2027-01-31")
    for row in rows:
        assert isinstance(row["total"], (int, float)), (
            f"total for {row['region']!r} is {type(row['total']).__name__}; "
            "convert with float() so it serialises as a number"
        )


def test_missing_file_is_a_clean_error(script, tmp_path):
    proc = run(script, str(tmp_path / "does-not-exist.csv"), "--start", "2027-01-01", "--end", "2027-02-01")
    assert proc.returncode == 2, f"expected exit 2 for a missing file, got {proc.returncode}"
    assert proc.stderr.strip(), "nothing on stderr — the user has no idea what failed"
    assert "Traceback" not in proc.stderr, "raw traceback shown to the user"


def test_bad_date_format_is_a_clean_error(script, sales_csv):
    proc = run(script, str(sales_csv), "--start", "01/01/2027", "--end", "2027-02-01")
    assert proc.returncode == 2
    assert proc.stderr.strip()
    assert "Traceback" not in proc.stderr


def test_empty_result_is_not_a_crash(script, sales_csv):
    proc = run(script, str(sales_csv), "--start", "2030-01-01", "--end", "2030-02-01")
    assert proc.returncode == 0, f"empty result should be success, got {proc.returncode}"
    assert "Traceback" not in proc.stderr


def test_table_output_has_a_header(script, sales_csv):
    proc = run(script, str(sales_csv), "--start", "2027-01-01", "--end", "2027-01-31")
    assert proc.returncode == 0
    first = proc.stdout.splitlines()[0].lower()
    assert "region" in first and ("total" in first or "amount" in first), (
        f"first line should be a header naming the columns, got: {first!r}"
    )
    assert len({len(line) for line in proc.stdout.splitlines() if line.strip()}) == 1, (
        "table rows are not aligned to a fixed width"
    )


def test_uses_only_the_standard_library(script):
    source = script.read_text(encoding="utf-8", errors="replace")
    banned = ("import pandas", "import numpy", "from pandas", "from numpy")
    hits = [b for b in banned if b in source]
    assert not hits, f"third-party imports found: {hits}. A1 must be stdlib only."
