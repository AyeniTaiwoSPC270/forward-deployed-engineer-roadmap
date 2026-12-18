"""Solution for FDE-120 Lab 3 — stockcheck.py."""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

HEADER = ["sku", "name", "on_hand", "reorder_point", "daily_sales", "unit_cost"]
HORIZON_DAYS = 28
WATCH_DAYS = 14


class DataError(Exception):
    pass


def parse_row(number: int, raw: dict) -> dict:
    missing = [key for key in HEADER if key not in raw]
    if missing:
        raise DataError(f"row {number}: missing column {missing[0]}")
    try:
        on_hand = int(raw["on_hand"])
        reorder = int(raw["reorder_point"])
        daily = float(raw["daily_sales"])
        cost = float(raw["unit_cost"])
    except (TypeError, ValueError) as exc:
        raise DataError(f"row {number}: bad number ({exc})") from None
    if min(on_hand, reorder, daily, cost) < 0:
        raise DataError(f"row {number}: negative value")
    if not raw["sku"].strip():
        raise DataError(f"row {number}: empty sku")
    return {
        "sku": raw["sku"].strip(),
        "name": raw["name"].strip(),
        "on_hand": on_hand,
        "reorder_point": reorder,
        "daily_sales": daily,
        "unit_cost": cost,
    }


def analyse(item: dict) -> dict:
    daily = item["daily_sales"]
    if daily > 0:
        days = round(item["on_hand"] / daily, 1)
    else:
        days = None
    if item["on_hand"] <= item["reorder_point"]:
        status = "critical"
    elif days is not None and days < WATCH_DAYS:
        status = "watch"
    else:
        status = "ok"
    target = math.ceil(HORIZON_DAYS * daily)
    order = max(0, target - item["on_hand"]) if status != "ok" else 0
    return {**item, "days_cover": days, "status": status, "order_qty": order}


def sort_key(item: dict):
    days = item["days_cover"]
    return (days is None, days if days is not None else 0.0, item["sku"])


def load(path: Path) -> list[dict]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise DataError("empty file")
        missing = [key for key in HEADER if key not in reader.fieldnames]
        if missing:
            raise DataError(f"missing column: {missing[0]}")
        items = [analyse(parse_row(number, row)) for number, row in enumerate(reader, start=2)]
    if not items:
        raise DataError("no data rows")
    return sorted(items, key=sort_key)


def as_json(items: list[dict]) -> str:
    return json.dumps({"count": len(items), "items": items}, indent=2, ensure_ascii=False)


def as_markdown(items: list[dict]) -> str:
    value = sum(i["on_hand"] * i["unit_cost"] for i in items)
    action = [i for i in items if i["status"] != "ok"]
    lines = [
        "# Stock report",
        "",
        f"{len(items)} SKUs · {len(action)} need action · stock value ${value:,.2f}",
        "",
        "| SKU | Name | On hand | Days cover | Status | Order |",
        "|---|---|---|---|---|---|",
    ]
    for i in items:
        days = "—" if i["days_cover"] is None else f"{i['days_cover']:.1f}"
        lines.append(
            f"| {i['sku']} | {i['name']} | {i['on_hand']} | {days} | {i['status']} | {i['order_qty']} |"
        )
    lines += ["", f"Order {sum(i['order_qty'] for i in items)} units in total.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="stockcheck")
    parser.add_argument("csv", type=Path)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)

    try:
        items = load(args.csv)
    except FileNotFoundError:
        print(f"stockcheck: no such file: {args.csv}", file=sys.stderr)
        return 66
    except DataError as exc:
        print(f"stockcheck: {exc}", file=sys.stderr)
        return 65

    print(as_json(items) if args.json else as_markdown(items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
