#!/usr/bin/env python3
"""Distribute free space along a flex row.

Usage:  python flex.py <input.json>
Input: {"container": 600, "gap": 16,
        "items": [{"basis": 0, "grow": 1, "shrink": 1}]}
Output: {"widths": [...], "free": n, "overflow": bool, "mode": "grow"|"shrink"|"none"}

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def load(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {path}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json in {path}: {exc}")
    if not isinstance(data, dict):
        fail(EXIT_INPUT, "top level must be a JSON object")
    return data


def num(value, name: str, *, minimum=0, integer=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        fail(EXIT_INPUT, f'"{name}" must be a number')
    if value < minimum:
        fail(EXIT_INPUT, f'"{name}" must be >= {minimum}')
    if integer and float(value) != int(value):
        fail(EXIT_INPUT, f'"{name}" must be an integer')
    return int(value) if integer else value


def distribute(total: int, weights: list[float]) -> list[int]:
    """Split total by weights, integers, remainder to the leftmost items."""
    weight_sum = sum(weights)
    if weight_sum == 0:
        return [0] * len(weights)
    shares = [total * w / weight_sum for w in weights]
    floors = [int(s) for s in shares]
    remainder = total - sum(floors)
    order = sorted(range(len(weights)), key=lambda i: (-(shares[i] - floors[i]), i))
    for index in order[:remainder]:
        floors[index] += 1
    return floors


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        fail(EXIT_USAGE, "usage: flex.py <input.json>")

    data = load(argv[1])
    container = num(data.get("container"), "container", integer=True)
    gap = num(data.get("gap", 0), "gap", integer=True)
    items = data.get("items")
    if not isinstance(items, list) or not items:
        fail(EXIT_INPUT, '"items" must be a non-empty list')

    bases, grows, shrinks = [], [], []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            fail(EXIT_INPUT, "each item must be an object")
        bases.append(num(item.get("basis", 0), f"items[{index}].basis", integer=True))
        grows.append(num(item.get("grow", 0), f"items[{index}].grow"))
        shrinks.append(num(item.get("shrink", 1), f"items[{index}].shrink"))

    gaps = gap * (len(items) - 1)
    free = container - gaps - sum(bases)

    if free > 0 and sum(grows) > 0:
        widths = [b + extra for b, extra in zip(bases, distribute(free, grows))]
        mode = "grow"
    elif free < 0:
        weights = [shrink * base for shrink, base in zip(shrinks, bases)]
        if sum(weights) == 0:
            widths = list(bases)
            mode = "none"
        else:
            widths = [base - loss for base, loss in zip(bases, distribute(-free, weights))]
            mode = "shrink"
    else:
        widths = list(bases)
        mode = "none"

    print(json.dumps({
        "widths": widths,
        "free": free,
        "overflow": sum(widths) + gaps > container,
        "mode": mode,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
