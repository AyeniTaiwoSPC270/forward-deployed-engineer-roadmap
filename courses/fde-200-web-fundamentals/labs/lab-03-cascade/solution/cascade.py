#!/usr/bin/env python3
"""Resolve the cascade for one element against simple selectors.

Usage:  python cascade.py <input.json>

Input:
  {"rules": [{"selector": "p.note", "declarations": {"color": "blue"},
              "important": false}],
   "element": {"tag": "p", "id": "intro", "classes": ["note"],
               "inline": {"color": "green"}}}

Output:
  {"computed": {"color": {"value": "green", "source": "inline",
                          "specificity": [0,0,0], "important": false}},
   "matched": 1}

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import re
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65

TOKEN = re.compile(r"(#[A-Za-z0-9_-]+|\.[A-Za-z0-9_-]+|[A-Za-z][A-Za-z0-9_-]*)")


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


def parse_selector(selector: str) -> tuple:
    """Return (ids, classes, tags) as sets, plus the raw string."""
    if not isinstance(selector, str) or not selector.strip():
        fail(EXIT_INPUT, "each selector must be a non-empty string")
    if re.search(r"[\s>+~,:\[\]]", selector):
        fail(EXIT_INPUT, f"only simple selectors are supported: {selector!r}")
    ids, classes, tags = set(), set(), set()
    pos = 0
    while pos < len(selector):
        match = TOKEN.match(selector, pos)
        if not match:
            fail(EXIT_INPUT, f"cannot parse selector: {selector!r}")
        token = match.group(1)
        if token.startswith("#"):
            ids.add(token[1:])
        elif token.startswith("."):
            classes.add(token[1:])
        else:
            tags.add(token)
        pos = match.end()
    return ids, classes, tags


def matches(element: dict, selector: str) -> bool:
    ids, classes, tags = parse_selector(selector)
    if tags and element["tag"] not in tags:
        return False
    if ids and element.get("id") not in ids:
        return False
    if not classes <= set(element.get("classes", [])):
        return False
    return True


def specificity(selector: str) -> list[int]:
    ids, classes, tags = parse_selector(selector)
    return [len(ids), len(classes), len(tags)]


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        fail(EXIT_USAGE, "usage: cascade.py <input.json>")

    data = load(argv[1])
    rules = data.get("rules")
    element = data.get("element")
    if not isinstance(rules, list):
        fail(EXIT_INPUT, '"rules" must be a list')
    if not isinstance(element, dict):
        fail(EXIT_INPUT, '"element" must be an object')
    if not isinstance(element.get("tag"), str):
        fail(EXIT_INPUT, '"element.tag" is required')

    candidates: dict[str, tuple] = {}
    matched = 0

    for index, rule in enumerate(rules):
        if not isinstance(rule, dict):
            fail(EXIT_INPUT, "each rule must be an object")
        selector = rule.get("selector")
        declarations = rule.get("declarations")
        if not isinstance(declarations, dict):
            fail(EXIT_INPUT, "each rule needs a declarations object")
        important = rule.get("important", False)
        if not isinstance(important, bool):
            fail(EXIT_INPUT, '"important" must be a boolean')
        if not matches(element, selector):
            continue
        matched += 1
        spec = specificity(selector)
        tier = 3 if important else 1
        for prop, value in declarations.items():
            rank = (tier, spec, index)
            if prop not in candidates or rank > candidates[prop][0]:
                candidates[prop] = (rank, {
                    "value": value,
                    "source": index,
                    "specificity": spec,
                    "important": important,
                })

    inline = element.get("inline", {})
    if inline:
        if not isinstance(inline, dict):
            fail(EXIT_INPUT, '"element.inline" must be an object')
        for prop, value in inline.items():
            rank = (2, [0, 0, 0], 10 ** 9)
            if prop not in candidates or rank > candidates[prop][0]:
                candidates[prop] = (rank, {
                    "value": value,
                    "source": "inline",
                    "specificity": [0, 0, 0],
                    "important": False,
                })

    computed = {prop: payload for prop, (_, payload) in candidates.items()}
    print(json.dumps({"computed": computed, "matched": matched},
                     sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
