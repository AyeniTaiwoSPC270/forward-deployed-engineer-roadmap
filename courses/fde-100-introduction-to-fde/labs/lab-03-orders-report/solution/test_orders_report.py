"""Reference learner tests for Lab 3 — the ones the learner is required to write."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from orders_report import parse_row, summarise  # noqa: E402


def test_rejects_blank_price():
    rec, problem = parse_row({"date": "2026-11-24", "item": "oil", "qty": "2",
                              "unit_price": ""}, 4)
    assert rec is None
    assert "unreadable" in problem or "price" in problem


def test_rejects_negative_quantity():
    rec, problem = parse_row({"date": "2026-11-25", "item": "beans", "qty": "-1",
                              "unit_price": "900"}, 6)
    assert rec is None and "quantity" in problem


def test_rejects_bad_date():
    rec, problem = parse_row({"date": "26/11/2026", "item": "oil", "qty": "1",
                              "unit_price": "3200"}, 7)
    assert rec is None and "date" in problem


def test_summary_totals_one_day():
    records = [
        {"date": "2026-11-23", "item": "rice", "qty": 3, "price": 1500.0},
        {"date": "2026-11-23", "item": "beans", "qty": 2, "price": 900.0},
    ]
    out = summarise(records)
    assert out["2026-11-23"]["orders"] == 2
    assert out["2026-11-23"]["revenue"] == 6300.0
