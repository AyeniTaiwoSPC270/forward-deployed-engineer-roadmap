"""Hidden tests for FDE-120 Lab 3 — stockcheck.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "stockcheck.py"
FIXTURES = LAB / "fixtures"
HEADER = "sku,name,on_hand,reorder_point,daily_sales,unit_cost\n"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/stockcheck.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=str(LAB), env=env,
    )


def csv_file(tmp_path, body, name="data.csv"):
    path = tmp_path / name
    path.write_text(HEADER + body, encoding="utf-8")
    return path


def table(stdout):
    rows = [line for line in stdout.splitlines() if line.startswith("|") and "--" not in line]
    cells = [[c.strip() for c in row.strip("|").split("|")] for row in rows]
    return cells[1:]


def test_header_line_and_totals():
    proc = run(FIXTURES / "stock.csv")
    assert proc.returncode == 0, proc.stderr
    lines = proc.stdout.splitlines()
    assert lines[0] == "# Stock report"
    assert lines[2] == "5 SKUs · 3 need action · stock value $787.20"


def test_rows_sorted_by_days_cover():
    rows = table(run(FIXTURES / "stock.csv").stdout)
    assert [r[0] for r in rows] == ["A-100", "D-400", "B-200", "C-300", "E-500"]


def test_status_and_order_quantities():
    rows = {r[0]: r for r in table(run(FIXTURES / "stock.csv").stdout)}
    assert rows["A-100"][4] == "critical" and rows["A-100"][5] == "52"
    assert rows["D-400"][4] == "watch" and rows["D-400"][5] == "72"
    assert rows["B-200"][4] == "ok" and rows["B-200"][5] == "0"
    assert rows["C-300"][4] == "critical"
    assert rows["E-500"][4] == "ok"


def test_no_demand_shows_dash():
    rows = {r[0]: r for r in table(run(FIXTURES / "stock.csv").stdout)}
    assert rows["C-300"][3] == "—"
    assert rows["E-500"][3] == "—"


def test_final_total_line():
    proc = run(FIXTURES / "stock.csv")
    assert proc.stdout.rstrip().endswith("Order 124 units in total.")


def test_json_mode():
    proc = run(FIXTURES / "stock.csv", "--json")
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    assert data["count"] == 5
    first = data["items"][0]
    assert first["sku"] == "A-100"
    assert first["days_cover"] == 2.0
    assert first["order_qty"] == 52
    assert data["items"][-1]["days_cover"] is None


def test_exactly_at_reorder_point_is_critical(tmp_path):
    path = csv_file(tmp_path, "S-1,Bolt,5,5,1.0,1.00\n")
    row = table(run(path).stdout)[0]
    assert row[4] == "critical"


def test_watch_threshold_boundary(tmp_path):
    # 14.0 days is not below 14 -> ok; 13.9 is watch
    path = csv_file(tmp_path, "S-1,Bolt,14,0,1.0,1.00\nS-2,Nut,139,0,10.0,1.00\n")
    rows = {r[0]: r for r in table(run(path).stdout)}
    assert rows["S-1"][4] == "ok"
    assert rows["S-2"][4] == "watch"


def test_order_quantity_rounds_up(tmp_path):
    # 28 * 1.1 = 30.8 -> 31 target, 31 - 0 = 31
    path = csv_file(tmp_path, "S-9,Cog,0,1,1.1,2.00\n")
    rows = table(run(path).stdout)
    assert rows[0][5] == "31"


def test_unicode_names_survive(tmp_path):
    path = csv_file(tmp_path, "S-7,Café Münster,10,1,1.0,2.00\n")
    assert "Café Münster" in run(path).stdout


def test_sku_is_trimmed(tmp_path):
    path = csv_file(tmp_path, "  S-3  ,Washer,10,1,1.0,1.00\n")
    assert table(run(path).stdout)[0][0] == "S-3"


def test_missing_file_exits_66(tmp_path):
    proc = run(tmp_path / "nope.csv")
    assert proc.returncode == 66
    assert proc.stdout == ""
    assert "no such file" in proc.stderr


def test_missing_column_exits_65(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("sku,name,on_hand,daily_sales,unit_cost\nA,Thing,1,1,1\n", encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_bad_number_reports_row(tmp_path):
    path = csv_file(tmp_path, "A-1,Thing,1,2,3.0,1.00\nA-2,Broken,1,2,three,1.00\n")
    proc = run(path)
    assert proc.returncode == 65
    assert "row 3" in proc.stderr


def test_negative_number_rejected(tmp_path):
    path = csv_file(tmp_path, "A-1,Thing,-1,2,3.0,1.00\n")
    proc = run(path)
    assert proc.returncode == 65
    assert "negative" in proc.stderr


def test_empty_sku_rejected(tmp_path):
    path = csv_file(tmp_path, ",Thing,1,2,3.0,1.00\n")
    assert run(path).returncode == 65


def test_no_data_rows_exits_65(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text(HEADER, encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_no_third_party_imports():
    text = SCRIPT.read_text(encoding="utf-8")
    for banned in ("import requests", "import pandas", "import numpy"):
        assert banned not in text
