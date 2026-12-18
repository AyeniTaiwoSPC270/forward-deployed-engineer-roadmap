#!/usr/bin/env python3
"""Relation properties, closures, equivalence classes and ordering.

Usage:  python relations.py <op> <input.json>

Input: {"elements": [...], "pairs": [[a, b], ...]}
Ops: classify, classes, closure, toposort.
Exit codes: 0 ok, 64 usage, 65 bad input, 70 unknown op,
            71 not an equivalence relation, 72 cycle in the order.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_DOMAIN = 70
EXIT_NOT_EQUIVALENCE = 71
EXIT_CYCLE = 72

OPS = ("classify", "classes", "closure", "toposort")


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def sort_key(value):
    return (type(value).__name__, value)


def norm(values) -> list:
    return sorted(values, key=sort_key)


def pair_key(pair):
    return (type(pair[0]).__name__, pair[0], type(pair[1]).__name__, pair[1])


def sorted_pairs(pairs) -> list:
    return [list(p) for p in sorted(pairs, key=pair_key)]


def load(path: str) -> tuple[list, set, list]:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {path}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json in {path}: {exc}")

    if not isinstance(data, dict):
        fail(EXIT_INPUT, "top level must be a JSON object")
    elements = data.get("elements")
    pairs = data.get("pairs")
    if not isinstance(elements, list) or not isinstance(pairs, list):
        fail(EXIT_INPUT, '"elements" and "pairs" must be lists')
    if any(isinstance(v, (list, dict)) for v in elements):
        fail(EXIT_INPUT, '"elements" must contain scalars')
    if len(set(norm(elements))) != len(elements):
        fail(EXIT_INPUT, '"elements" contains duplicates')
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2:
            fail(EXIT_INPUT, "each pair must be a two-element list")
        for item in pair:
            if item not in elements:
                fail(EXIT_INPUT, "pair member outside the listed elements")
    return elements, set(elements), [tuple(p) for p in pairs]


def properties(elements: list, pairs: list) -> dict:
    rel = set(pairs)
    reflexive = all((x, x) in rel for x in elements)
    symmetric = all((b, a) in rel for (a, b) in rel)
    antisymmetric = all(a == b for (a, b) in rel if (b, a) in rel)
    transitive = True
    for (a, b) in rel:
        for (c, d) in rel:
            if b == c and (a, d) not in rel:
                transitive = False
                break
        if not transitive:
            break
    return {
        "reflexive": reflexive,
        "symmetric": symmetric,
        "antisymmetric": antisymmetric,
        "transitive": transitive,
        "equivalence": reflexive and symmetric and transitive,
        "partial_order": reflexive and antisymmetric and transitive,
    }


def transitive_closure(elements: list, pairs: list) -> set:
    reach = {x: set() for x in elements}
    for a, b in pairs:
        reach[a].add(b)
    changed = True
    while changed:
        changed = False
        for a in elements:
            for b in list(reach[a]):
                extra = reach[b] - reach[a]
                if extra:
                    reach[a] |= extra
                    changed = True
    return {(a, b) for a in elements for b in reach[a]}


def classes(elements: list, pairs: list) -> list:
    parent = {x: x for x in elements}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in pairs:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    groups: dict = {}
    for x in elements:
        groups.setdefault(find(x), []).append(x)
    return sorted((sorted(group, key=sort_key) for group in groups.values()),
                  key=lambda g: sort_key(g[0]))


def topo_order(elements: list, pairs: list) -> list:
    indegree = {x: 0 for x in elements}
    outgoing = {x: [] for x in elements}
    for a, b in set(pairs):
        if a == b:
            continue
        outgoing[a].append(b)
        indegree[b] += 1

    ready = norm([x for x in elements if indegree[x] == 0])
    order = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for nxt in sorted(outgoing[node], key=sort_key):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                ready.append(nxt)
        ready.sort(key=sort_key)

    if len(order) != len(elements):
        stuck = norm([x for x in elements if indegree[x] > 0])
        fail(EXIT_CYCLE, "cycle among: " + ", ".join(map(str, stuck)))
    return order


def emit(op: str, **payload) -> None:
    print(json.dumps({"op": op, **payload}, sort_keys=True, ensure_ascii=False))


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        fail(EXIT_USAGE, "usage: relations.py <op> <input.json>")
    op = argv[1]
    if op not in OPS:
        fail(EXIT_DOMAIN, f"unknown operation: {op}")

    elements, element_set, pairs = load(argv[2])

    if op == "classify":
        emit(op, **properties(elements, pairs))

    elif op == "classes":
        props = properties(elements, pairs)
        if not props["equivalence"]:
            fail(EXIT_NOT_EQUIVALENCE, "the relation is not an equivalence relation")
        emit(op, classes=classes(elements, pairs))

    elif op == "closure":
        closure = transitive_closure(elements, pairs)
        reflexive = set(pairs) | {(x, x) for x in elements}
        symmetric = set(pairs) | {(b, a) for (a, b) in pairs}
        emit(op,
             reflexive=sorted_pairs(reflexive),
             symmetric=sorted_pairs(symmetric),
             transitive=sorted_pairs(closure),
             cardinality=len(closure))

    else:
        emit(op, order=topo_order(elements, pairs))

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
