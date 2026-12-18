"""P1 · datapeek — 15 points.

CLI contract (part of the brief):

    datapeek <file.csv> [--json]

    default : a human-readable report — row count, column count, and per column:
              name, guessed type (int | float | date | text), nulls and null %,
              and the top 5 values
    --json  : {"rows": int, "columns": int, "duplicates": int,
               "column_details": [
                 {"name": str, "type": "int|float|date|text",
                  "nulls": int, "null_pct": float, "top_values": [...]}
               ]}

Both forms must stream: a 100 MB file must not be read into memory at once.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import work_root

POINTS = 15

ALLOWED_TYPES = {"int", "integer", "float", "number", "date", "datetime", "text", "string", "str"}


@pytest.fixture(scope="module")
def entry() -> list[str]:
    """How to invoke datapeek: installed console script, or `python -m datapeek`."""
    probe = subprocess.run(
        [sys.executable, "-c", "import datapeek, sys; print(datapeek.__file__)"],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if probe.returncode == 0:
        return [sys.executable, "-m", "datapeek"]
    pytest.skip("datapeek is not installed — run `pip install -e .` in P1/ (see the brief)")


def run(entry: list[str], *args: str, timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run([*entry, *args], capture_output=True, text=True, timeout=timeout)


def test_project_declares_a_console_script():
    p1 = work_root() / "P1"
    if not p1.is_dir():
        pytest.skip(f"no P1 at {p1}")
    manifests = [p1 / "pyproject.toml", p1 / "setup.py", p1 / "setup.cfg"]
    found = [m for m in manifests if m.exists()]
    assert found, "no pyproject.toml/setup.py — `pip install -e .` cannot install a command"
    text = "".join(m.read_text(encoding="utf-8") for m in found)
    assert "datapeek" in text, "the console script entry point is not declared"


def test_reports_row_and_column_counts(entry, tickets_csv):
    proc = run(entry, str(tickets_csv))
    assert proc.returncode == 0, proc.stderr
    out = proc.stdout
    assert "501" in out, f"row count (501) missing from the report:\n{out[:400]}"
    assert "5" in out, "column count (5) missing from the report"


def test_json_shape(entry, tickets_csv):
    proc = run(entry, str(tickets_csv), "--json")
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    for key in ("rows", "columns", "duplicates", "column_details"):
        assert key in data, f"missing key {key!r} in JSON output"
    assert data["rows"] == 501
    assert data["columns"] == 5
    assert isinstance(data["column_details"], list) and len(data["column_details"]) == 5
    for col in data["column_details"]:
        for key in ("name", "type", "nulls", "null_pct", "top_values"):
            assert key in col, f"column entry missing {key!r}: {col}"


def test_type_inference(entry, tickets_csv):
    data = json.loads(run(entry, str(tickets_csv), "--json").stdout)
    types = {c["name"]: c["type"].lower() for c in data["column_details"]}
    assert types.get("id") in {"int", "integer"}, f"id should be int, got {types.get('id')}"
    assert types.get("created") in {"date", "datetime"}, f"created should be date, got {types.get('created')}"
    assert types.get("title") in {"text", "string", "str"}, f"title should be text, got {types.get('title')}"


def test_null_counts_and_duplicates(entry, messy_csv):
    data = json.loads(run(entry, str(messy_csv), "--json").stdout)
    cols = {c["name"]: c for c in data["column_details"]}
    assert cols["name"]["nulls"] == 2, f"expected 2 nulls in name, got {cols['name']['nulls']}"
    assert cols["score"]["nulls"] == 1, f"expected 1 null in score, got {cols['score']['nulls']}"
    assert cols["name"]["null_pct"] == pytest.approx(2 / 7 * 100, abs=0.5), (
        f"null_pct should be a percentage, got {cols['name']['null_pct']}"
    )
    assert data["duplicates"] >= 2, f"expected at least 2 duplicate rows, got {data['duplicates']}"


def test_top_values_are_limited_to_five(entry, tickets_csv):
    data = json.loads(run(entry, str(tickets_csv), "--json").stdout)
    for col in data["column_details"]:
        assert len(col["top_values"]) <= 5, (
            f"{col['name']} lists {len(col['top_values'])} top values; the brief says 5"
        )


def test_streams_instead_of_reading_everything():
    p1 = work_root() / "P1"
    if not p1.is_dir():
        pytest.skip("no P1")
    sources = list(p1.rglob("*.py"))
    offenders = []
    for f in sources:
        text = f.read_text(encoding="utf-8", errors="replace")
        if ".read()" in text or ".readlines()" in text:
            offenders.append(f.name)
    assert not offenders, (
        f"{offenders} read the whole file into memory; iterate over the file object instead"
    )


def test_large_file_finishes_quickly(entry, tmp_path):
    big = tmp_path / "big.csv"
    with big.open("w", encoding="utf-8", newline="") as fh:
        fh.write("id,status,note\n")
        for i in range(200_000):
            fh.write(f"{i},open,note {i}\n")
    import time

    start = time.perf_counter()
    proc = run(entry, str(big), "--json", timeout=90)
    elapsed = time.perf_counter() - start
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["rows"] == 200_000
    assert elapsed < 30, f"200k rows took {elapsed:.1f}s — expected streaming, under 30s"
