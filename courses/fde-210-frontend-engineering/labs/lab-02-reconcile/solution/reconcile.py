#!/usr/bin/env python3
"""Reconcile two child lists, preserving state by identity.

Usage:  python reconcile.py <input.json>

Input:  {"prev": [node], "next": [node]}
        node = {"type": str, "key": str|null, "state": {...}, "props": {...}}
Output: {"children": [node], "mounted": [...], "unmounted": [...],
         "updated": [...], "warnings": [...]}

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


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def check_list(nodes, where: str) -> None:
    if not isinstance(nodes, list):
        fail(EXIT_INPUT, f"{where} must be a list")
    keys = set()
    for i, node in enumerate(nodes):
        at = f"{where}[{i}]"
        if not isinstance(node, dict):
            fail(EXIT_INPUT, f"{at}: expected a node object")
        if not isinstance(node.get("type"), str) or not node["type"]:
            fail(EXIT_INPUT, f"{at}: type must be a non-empty string")
        key = node.get("key")
        if key is not None and not isinstance(key, str):
            fail(EXIT_INPUT, f"{at}: key must be a string or null")
        if key is not None:
            if key in keys:
                fail(EXIT_INPUT, f"{at}: duplicate key {key!r} among siblings")
            keys.add(key)
        if not isinstance(node.get("state", {}), dict):
            fail(EXIT_INPUT, f"{at}: state must be an object")
        if not isinstance(node.get("props", {}), dict):
            fail(EXIT_INPUT, f"{at}: props must be an object")


def ident(node: dict, index: int) -> str:
    key = node.get("key")
    return key if key is not None else f"#{index}"


def reconcile(prev: list, next: list) -> dict:
    warnings = []
    keyed = [n for n in next if n.get("key") is not None]
    if keyed and len(keyed) != len(next):
        warnings.append("mixed keyed and unkeyed children: unkeyed children match by position")
    if keyed and any(n.get("key") is None for n in prev):
        warnings.append("previous list had unkeyed children in a keyed list")

    by_key = {n["key"]: (i, n) for i, n in enumerate(prev) if n.get("key") is not None}
    used_prev: set[int] = set()
    children: list = []
    mounted: list = []
    updated: list = []

    for index, node in enumerate(next):
        match_index = None
        match = None

        key = node.get("key")
        if key is not None:
            hit = by_key.get(key)
            if hit is not None and hit[0] not in used_prev:
                match_index, match = hit
        elif index < len(prev) and prev[index].get("key") is None and index not in used_prev:
            match_index, match = index, prev[index]

        if match is None:
            children.append({
                "key": key,
                "type": node["type"],
                "state": dict(node.get("state", {})),
                "props": dict(node.get("props", {})),
            })
            mounted.append(ident(node, index))
            continue

        used_prev.add(match_index)
        same_type = match["type"] == node["type"]
        if not same_type:
            children.append({
                "key": key,
                "type": node["type"],
                "state": dict(node.get("state", {})),
                "props": dict(node.get("props", {})),
            })
            mounted.append(ident(node, index))
            continue

        state = dict(match.get("state", {}))
        props = dict(node.get("props", {}))
        if canonical(match.get("props", {})) != canonical(props):
            updated.append(ident(node, index))
        children.append({"key": key, "type": node["type"], "state": state, "props": props})

    unmounted = [ident(n, i) for i, n in enumerate(prev) if i not in used_prev]
    return {"children": children, "mounted": mounted,
            "unmounted": unmounted, "updated": updated, "warnings": warnings}


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python reconcile.py <input.json>", file=sys.stderr)
        return EXIT_USAGE
    try:
        with open(argv[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {argv[0]}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json: {exc}")

    if not isinstance(data, dict) or "prev" not in data or "next" not in data:
        fail(EXIT_INPUT, 'input needs "prev" and "next"')

    prev = data["prev"]
    nxt = data["next"]
    check_list(prev, "prev")
    check_list(nxt, "next")

    print(json.dumps(reconcile(prev, nxt)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
