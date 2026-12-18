#!/usr/bin/env python3
"""Match simple CSS selectors (compounds, ' ' and '>') against a JSON DOM.

Usage:  python selectors.py <dom.json> <selector>

DOM node: {"key": "n1", "tag": "div", "id": "app", "classes": ["card"],
           "children": [...]}

Output: {"selector": "...", "matches": ["n1", ...]} in document order.
Exit codes: 0 ok, 64 usage, 65 bad input, 70 bad selector.
"""

from __future__ import annotations

import json
import re
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_SELECTOR = 70

COMPOUND = re.compile(r"[A-Za-z0-9_*#.\-]+")
PART = re.compile(r"([#.]?)([A-Za-z0-9_-]+|\*)")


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
    if not isinstance(data, dict) or "tag" not in data:
        fail(EXIT_INPUT, "the root node must be an object with a tag")
    return data


def walk(node: dict, ancestors: tuple = ()):
    """Yield (node, ancestors) in document order; ancestors nearest-first."""
    if not isinstance(node, dict) or not isinstance(node.get("tag"), str):
        fail(EXIT_INPUT, "every node needs a string tag")
    children = node.get("children", [])
    if not isinstance(children, list):
        fail(EXIT_INPUT, "children must be a list")
    yield node, ancestors
    for child in children:
        yield from walk(child, (node,) + ancestors)


def parse_compound(text: str) -> dict:
    if not COMPOUND.fullmatch(text):
        fail(EXIT_SELECTOR, f"invalid compound selector: {text!r}")
    spec = {"tag": None, "id": None, "classes": []}
    for prefix, name in PART.findall(text):
        if name == "*" and not prefix:
            continue
        if prefix == "#":
            if spec["id"] is not None:
                fail(EXIT_SELECTOR, "compound may contain at most one id")
            spec["id"] = name
        elif prefix == ".":
            if name in spec["classes"]:
                fail(EXIT_SELECTOR, "duplicate class in compound")
            spec["classes"].append(name)
        else:
            if spec["tag"] is not None:
                fail(EXIT_SELECTOR, "compound may contain at most one tag")
            spec["tag"] = name
    return spec


def parse_selector(selector: str) -> list[tuple[str, dict]]:
    if re.search(r"[^#.\w*\s>-]", selector):
        fail(EXIT_SELECTOR, f"unsupported character in selector: {selector!r}")
    tokens = re.findall(r">|[#.\w*-]+", selector)
    if not tokens or tokens[0] == ">" or tokens[-1] == ">":
        fail(EXIT_SELECTOR, "selector cannot start or end with >")
    parts: list[tuple[str, dict]] = []
    combinator = " "
    for token in tokens:
        if token == ">":
            if parts and combinator == ">" and parts[-1][0] == ">":
                fail(EXIT_SELECTOR, "double combinator")
            combinator = ">"
            continue
        parts.append((combinator, parse_compound(token)))
        combinator = " "
    if combinator == ">":
        fail(EXIT_SELECTOR, "trailing combinator")
    return parts


def matches_compound(node: dict, spec: dict) -> bool:
    if spec["tag"] is not None and node["tag"] != spec["tag"]:
        return False
    if spec["id"] is not None and node.get("id") != spec["id"]:
        return False
    return set(spec["classes"]) <= set(node.get("classes", []))


def matches(node: dict, ancestors: tuple, parts: list) -> bool:
    combinator, spec = parts[-1]
    if not matches_compound(node, spec):
        return False
    if len(parts) == 1:
        return True
    rest = parts[:-1]
    if combinator == ">":
        return bool(ancestors) and matches(ancestors[0], ancestors[1:], rest)
    for index, ancestor in enumerate(ancestors):
        if matches(ancestor, ancestors[index + 1:], rest):
            return True
    return False


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        fail(EXIT_USAGE, "usage: selectors.py <dom.json> <selector>")
    root = load(argv[1])
    selector = argv[2]
    parts = parse_selector(selector)

    found = [node.get("key", str(index)) for index, (node, ancestors) in
             enumerate(walk(root)) if matches(node, ancestors, parts)]
    print(json.dumps({"selector": selector, "matches": found}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
