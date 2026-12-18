#!/usr/bin/env python3
"""Box model arithmetic and vertical margin collapsing.

Usage:  python boxes.py <input.json>
Input:
  {"container": 800, "box_sizing": "content-box",
   "row": [{"width": 400, "padding": 20, "border": 2, "margin_left": 0, "margin_right": 0}],
   "column": [{"height": 40, "margin_top": 24, "margin_bottom": 16}]}
Output: {"widths": [...], "total": n, "overflow": bool,
         "gaps": [...], "height": n}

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


def number(data: dict, key: str, default=None):
    value = data.get(key, default)
    if value is None:
        fail(EXIT_INPUT, f'"{key}" is required')
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
        fail(EXIT_INPUT, f'"{key}" must be a non-negative number')
    return value


def collapse(a: float, b: float) -> float:
    """Collapsed size of two adjoining vertical margins."""
    if a >= 0 and b >= 0:
        return max(a, b)
    if a < 0 and b < 0:
        return min(a, b)
    positive = max(a, b)
    negative = min(a, b)
    return positive + negative


def tidy(value: float):
    return int(value) if float(value).is_integer() else round(value, 4)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        fail(EXIT_USAGE, "usage: boxes.py <input.json>")

    data = load(argv[1])
    container = number(data, "container")
    sizing = data.get("box_sizing", "content-box")
    if sizing not in ("content-box", "border-box"):
        fail(EXIT_INPUT, 'box_sizing must be "content-box" or "border-box"')

    row = data.get("row", [])
    column = data.get("column", [])
    if not isinstance(row, list) or not isinstance(column, list):
        fail(EXIT_INPUT, '"row" and "column" must be lists')

    widths = []
    for index, box in enumerate(row):
        if not isinstance(box, dict):
            fail(EXIT_INPUT, "each row box must be an object")
        width = number(box, "width")
        padding = number(box, "padding", 0)
        border = number(box, "border", 0)
        margin = number(box, "margin_left", 0) + number(box, "margin_right", 0)
        if sizing == "content-box":
            visible = width + 2 * padding + 2 * border
        else:
            visible = width
            if 2 * padding + 2 * border > width:
                fail(EXIT_INPUT, f"row[{index}] border-box is narrower than its padding and border")
        widths.append(tidy(visible + margin))

    total = sum(widths)

    gaps = []
    height = 0.0
    previous_bottom = None
    for index, box in enumerate(column):
        if not isinstance(box, dict):
            fail(EXIT_INPUT, "each column box must be an object")
        h = number(box, "height")
        top = box.get("margin_top", 0)
        bottom = box.get("margin_bottom", 0)
        for key, value in (("margin_top", top), ("margin_bottom", bottom)):
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                fail(EXIT_INPUT, f'column[{index}].{key} must be a number')
        if index == 0:
            height = top + h
        else:
            gap = collapse(previous_bottom, top)
            gaps.append(tidy(gap))
            height += gap + h
        previous_bottom = bottom

    # the last child's bottom margin collapses out of the container
    height = tidy(height) if column else 0

    print(json.dumps({
        "widths": widths,
        "total": tidy(total),
        "overflow": total > container,
        "gaps": gaps,
        "height": height,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
