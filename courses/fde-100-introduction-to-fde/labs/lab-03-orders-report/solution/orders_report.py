#!/usr/bin/env python3
"""Reference solution for Lab 3.

Rule: a row is valid when the date is exactly YYYY-MM-DD, quantity is a positive
integer, and unit price is a positive number. Everything else is rejected with a
line number and a one-word reason.
"""

from __future__ import annotations

import csv
from collections import defaultdict


def read_rows(path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def parse_row(row: dict, line_no: int):
    try:
        day = (row.get("date") or "").strip()
        qty = int(row["qty"])
        price = float(row["unit_price"])
    except (KeyError, ValueError, TypeError):
        return None, f"line {line_no}: unreadable row"

    if len(day) != 10 or day[4] != "-" or day[7] != "-" or not day.replace("-", "").isdigit():
        return None, f"line {line_no}: date format {day!r}"
    if qty <= 0:
        return None, f"line {line_no}: quantity {qty}"
    if price <= 0:
        return None, f"line {line_no}: price {price}"

    return {"date": day, "item": (row.get("item") or "").strip(),
            "qty": qty, "price": price}, None


def summarise(records: list[dict]) -> dict[str, dict]:
    acc = defaultdict(lambda: {"orders": 0, "revenue": 0.0})
    for r in records:
        acc[r["date"]]["orders"] += 1
        acc[r["date"]]["revenue"] += r["qty"] * r["price"]
    return dict(sorted(acc.items()))


def main(path="orders.csv") -> int:
    try:
        rows = read_rows(path)
    except OSError as exc:
        print(f"cannot read {path}: {exc}")
        return 1

    records, problems = [], []
    for line_no, row in enumerate(rows, start=2):
        rec, problem = parse_row(row, line_no)
        if problem:
            problems.append(problem)
        else:
            records.append(rec)

    totals = summarise(records)
    print(f"{'date':<12}{'orders':>7}{'revenue':>12}")
    for day, t in totals.items():
        print(f"{day:<12}{t['orders']:>7}{t['revenue']:>12,.0f}")

    grand = sum(t["revenue"] for t in totals.values())
    print(f"\n{len(records)} orders, {grand:,.0f} total")

    if problems:
        print(f"\n{len(problems)} rows rejected:")
        for p in problems:
            print("  " + p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
