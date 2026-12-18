#!/usr/bin/env python3
"""Simulate DOM event propagation over a JSON tree.

Usage:  python events.py <input.json>
Input:
  {"nodes": {"root": {"parent": null}, "a": {"parent": "root"}},
   "listeners": [{"id": "c1", "node": "root", "phase": "capture",
                  "order": 1, "stop": false, "immediate": false,
                  "prevent": false}],
   "target": "a"}

Output: {"order": ["c1", ...], "default_prevented": bool,
         "propagation_stopped": bool, "path": ["root", "a"]}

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


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        fail(EXIT_USAGE, "usage: events.py <input.json>")

    data = load(argv[1])
    nodes = data.get("nodes")
    listeners = data.get("listeners", [])
    target = data.get("target")
    if not isinstance(nodes, dict) or not nodes:
        fail(EXIT_INPUT, '"nodes" must be a non-empty object')
    if not isinstance(listeners, list):
        fail(EXIT_INPUT, '"listeners" must be a list')
    if target not in nodes:
        fail(EXIT_INPUT, '"target" must name a node')

    # Build the path root -> target.
    path = [target]
    seen = {target}
    current = target
    while nodes[current].get("parent") is not None:
        parent = nodes[current]["parent"]
        if parent not in nodes:
            fail(EXIT_INPUT, f"unknown parent: {parent}")
        if parent in seen:
            fail(EXIT_INPUT, "cycle in parent links")
        path.append(parent)
        seen.add(parent)
        current = parent
    path.reverse()

    by_node = {}
    for listener in listeners:
        if not isinstance(listener, dict) or "id" not in listener:
            fail(EXIT_INPUT, "each listener needs an id")
        node = listener.get("node")
        if node not in nodes:
            fail(EXIT_INPUT, f"listener on unknown node: {node}")
        phase = listener.get("phase", "bubble")
        if phase not in ("capture", "bubble"):
            fail(EXIT_INPUT, "phase must be capture or bubble")
        by_node.setdefault(node, []).append(listener)

    for node_listeners in by_node.values():
        node_listeners.sort(key=lambda item: item.get("order", 0))

    order = []
    default_prevented = False
    stopped = False

    def run(node: str, phase: str | None) -> bool:
        """Run matching listeners; return True when traversal must stop."""
        nonlocal default_prevented, stopped
        stop_after_node = False
        for listener in by_node.get(node, []):
            if phase is not None and listener.get("phase", "bubble") != phase:
                continue
            order.append(listener["id"])
            if listener.get("prevent"):
                default_prevented = True
            if listener.get("stop"):
                stop_after_node = True          # remaining listeners on this node still run
            if listener.get("immediate"):
                stopped = True
                return True
        if stop_after_node:
            stopped = True
        return stopped

    for node in path[:-1]:
        if run(node, "capture"):
            break
    else:
        if not run(target, None):
            for node in reversed(path[:-1]):
                if run(node, "bubble"):
                    break

    print(json.dumps({
        "order": order,
        "default_prevented": default_prevented,
        "propagation_stopped": stopped,
        "path": path,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
