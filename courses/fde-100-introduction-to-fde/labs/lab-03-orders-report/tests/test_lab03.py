"""Hidden acceptance tests for Lab 3: the orders report.

These test the four functions by name. They also run main() against a temporary CSV so
the pass/fail is about behaviour, not about the sample file.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
MODULE = LAB / "submission" / "orders_report.py"
USER_TESTS = LAB / "submission" / "test_orders_report.py"

GOOD = [
    {"date": "2026-11-23", "item": "rice", "qty": "3", "unit_price": "1500"},
    {"date": "2026-11-23", "item": "beans", "qty": "2", "unit_price": "900"},
]
BAD = [
    ({"date": "2026-11-24", "item": "oil", "qty": "2", "unit_price": ""}, "price"),
    ({"date": "2026-11-25", "item": "beans", "qty": "-1", "unit_price": "900"}, "quantity"),
    ({"date": "26/11/2026", "item": "oil", "qty": "1", "unit_price": "3200"}, "date"),
    ({"date": "2026-11-26", "item": "rice", "qty": "0", "unit_price": "1500"}, "quantity"),
    ({"date": "2026-11-26", "item": "rice", "qty": "two", "unit_price": "1500"}, "unreadable"),
]


def load():
    if not MODULE.exists():
        pytest.fail("submission/orders_report.py is missing")
    spec = importlib.util.spec_from_file_location("lab03_orders", MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def mod():
    return load()


@pytest.fixture(scope="module")
def csv_file(tmp_path_factory):
    path = tmp_path_factory.mktemp("data") / "mixed.csv"
    path.write_text(
        "date,item,qty,unit_price\n"
        "2026-11-23,rice,3,1500\n"
        "2026-11-23,beans,2,900\n"
        "2026-11-24,oil,2,\n"
        "2026-11-25,beans,-1,900\n"
        "26/11/2026,oil,1,3200\n",
        encoding="utf-8",
    )
    return path


def test_read_rows_returns_every_row(mod, csv_file) -> None:
    rows = mod.read_rows(csv_file)
    assert len(rows) == 5, "read_rows must not filter — validation is parse_row's job"
    assert rows[0]["item"] == "rice"


def test_parse_good_rows(mod) -> None:
    rec, problem = mod.parse_row(GOOD[0], 2)
    assert problem is None
    assert rec == {"date": "2026-11-23", "item": "rice", "qty": 3, "price": 1500.0}
    assert isinstance(rec["qty"], int) and isinstance(rec["price"], float)


@pytest.mark.parametrize("row,word", BAD)
def test_parse_rejects_without_raising(mod, row, word) -> None:
    rec, problem = mod.parse_row(row, 7)
    assert rec is None, f"row should be rejected: {row}"
    assert problem and "line 7" in problem.lower()
    # a blank price is caught either before parsing ("price missing") or during it
    # ("unreadable"); both are honest, so both are accepted
    lowered = problem.lower()
    assert word in lowered or (word == "price" and "unreadable" in lowered), (
        f"reason should mention {word!r}, got {problem!r}"
    )


def test_summarise(mod) -> None:
    records = [
        {"date": "2026-11-23", "item": "rice", "qty": 3, "price": 1500.0},
        {"date": "2026-11-23", "item": "beans", "qty": 2, "price": 900.0},
        {"date": "2026-11-22", "item": "oil", "qty": 1, "price": 3200.0},
    ]
    result = mod.summarise(records)
    assert list(result) == ["2026-11-22", "2026-11-23"], "must be sorted by date"
    assert result["2026-11-23"]["orders"] == 2
    assert result["2026-11-23"]["revenue"] == pytest.approx(6300.0)


def test_main_reports_and_returns_zero(mod, csv_file, capsys) -> None:
    assert mod.main(csv_file) == 0
    out = capsys.readouterr().out
    assert "2026-11-23" in out
    assert "rejected" in out.lower(), "rejected rows must be reported, not hidden"
    assert "6,300" in out, "revenue should be formatted with a thousands separator"


def test_main_missing_file_returns_one(mod, tmp_path, capsys) -> None:
    assert mod.main(tmp_path / "nope.csv") == 1
    out = capsys.readouterr()
    assert "Traceback" not in out.out + out.err, "a missing file is a message, not a crash"


def test_learner_wrote_tests() -> None:
    assert USER_TESTS.exists(), "write at least three tests of your own in submission/"
    text = USER_TESTS.read_text(encoding="utf-8")
    assert text.count("def test_") >= 3, "at least three test functions"
