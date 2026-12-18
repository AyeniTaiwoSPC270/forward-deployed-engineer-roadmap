#!/usr/bin/env python3
"""Orders report — FDE-100 Lab 3.

Read a CSV of orders, validate every row, and print a per-day summary.
Bad rows are reported, never silently dropped and never allowed to crash the run.

Copy this file to ../submission/orders_report.py and fill in the four functions.
The tests call them by name, so keep the signatures exactly as they are.

Decision to write down before you code: what counts as an invalid row?
Fill in the constant below with your rule, in one sentence.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

INVALID_RULE = "..."   # e.g. "price must be a positive number and the date must be YYYY-MM-DD"


def read_rows(path) -> list[dict]:
    """Return every data row as a dict keyed by the header. Do not validate here."""
    raise NotImplementedError


def parse_row(row: dict, line_no: int):
    """Return (record, None) for a good row or (None, 'line N: reason') for a bad one.

    Must never raise. The record is:
        {"date": "YYYY-MM-DD", "item": str, "qty": int, "price": float}
    """
    raise NotImplementedError


def summarise(records: list[dict]) -> dict[str, dict]:
    """Group by date, sorted. Values: {"orders": int, "revenue": float}."""
    raise NotImplementedError


def main(path="orders.csv") -> int:
    """Print the report and the rejection list. Return 0 normally, 1 if unreadable."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
