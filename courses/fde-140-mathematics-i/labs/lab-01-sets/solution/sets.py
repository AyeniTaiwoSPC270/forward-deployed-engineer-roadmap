#!/usr/bin/env python3
"""Set algebra with identity checking.

Usage:  python sets.py <op> <input.json> [identity-name]

The input file is a JSON object with "universe", "a" and "b" (lists). Every
element of "a" and "b" must be a member of "universe".

Exit codes: 0 ok, 64 bad usage, 65 bad input, 70 unknown operation.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_DOMAIN = 70

OPS = ("union", "intersection", "difference", "symmetric", "complement",
       "subset", "powerset", "identity")


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def load_sets(path: str) -> tuple[set, set, set]:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {path}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json in {path}: {exc}")

    if not isinstance(data, dict):
        fail(EXIT_INPUT, "top level must be a JSON object")

    out = []
    for key in ("universe", "a", "b"):
        value = data.get(key)
        if not isinstance(value, list):
            fail(EXIT_INPUT, f'"{key}" must be a list')
        if any(isinstance(v, (list, dict)) for v in value):
            fail(EXIT_INPUT, f'"{key}" must contain only scalars')
        out.append(set(value))

    universe, a, b = out
    for name, value in (("a", a), ("b", b)):
        stray = value - universe
        if stray:
            fail(EXIT_INPUT, f'"{name}" has members outside the universe')

    return universe, a, b


def sort_key(value):
    return (type(value).__name__, value)


def ordered(values) -> list:
    return sorted(values, key=sort_key)


def all_subsets(universe: set):
    items = ordered(universe)
    for size in range(len(items) + 1):
        for combo in combinations(items, size):
            yield set(combo)


def norm(values) -> list:
    return ordered(values)


IDENTITIES = {
    "de_morgan_union": (
        lambda a, b, u: u - (a | b),
        lambda a, b, u: (u - a) & (u - b),
    ),
    "de_morgan_intersection": (
        lambda a, b, u: u - (a & b),
        lambda a, b, u: (u - a) | (u - b),
    ),
    "difference_via_complement": (
        lambda a, b, u: a - b,
        lambda a, b, u: a & (u - b),
    ),
    "symmetric_definition": (
        lambda a, b, u: a ^ b,
        lambda a, b, u: (a - b) | (b - a),
    ),
    "absorption_union": (
        lambda a, b, u: a | (a & b),
        lambda a, b, u: a,
    ),
    "absorption_intersection": (
        lambda a, b, u: a & (a | b),
        lambda a, b, u: a,
    ),
    # Deliberately wrong: the checker must find the flaw, not agree politely.
    "wrong_de_morgan": (
        lambda a, b, u: u - (a | b),
        lambda a, b, u: (u - a) | (u - b),
    ),
    "wrong_difference": (
        lambda a, b, u: a - b,
        lambda a, b, u: b - a,
    ),
}


def emit(op: str, **payload) -> None:
    record = {"op": op, **payload}
    print(json.dumps(record, sort_keys=True, ensure_ascii=False))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        fail(EXIT_USAGE, "usage: sets.py <op> <input.json> [identity]")

    op = argv[1]
    if op not in OPS:
        fail(EXIT_DOMAIN, f"unknown operation: {op}")
    if len(argv) < 3:
        fail(EXIT_USAGE, "missing input file")

    universe, a, b = load_sets(argv[2])

    if op == "union":
        emit(op, result=norm(a | b))
    elif op == "intersection":
        emit(op, result=norm(a & b))
    elif op == "difference":
        emit(op, result=norm(a - b))
    elif op == "symmetric":
        emit(op, result=norm(a ^ b))
    elif op == "complement":
        emit(op, result=norm(universe - a))
    elif op == "subset":
        emit(op, result=a <= b)
    elif op == "powerset":
        emit(op, cardinality=2 ** len(universe), result=[norm(s) for s in all_subsets(universe)])
    else:
        if len(argv) < 4:
            fail(EXIT_USAGE, "identity needs a name")
        name = argv[3]
        if name not in IDENTITIES:
            fail(EXIT_DOMAIN, f"unknown identity: {name}")
        lhs, rhs = IDENTITIES[name]
        counterexample = None
        for left in all_subsets(universe):
            for right in all_subsets(universe):
                if lhs(left, right, universe) != rhs(left, right, universe):
                    counterexample = {
                        "a": norm(left),
                        "b": norm(right),
                        "lhs": norm(lhs(left, right, universe)),
                        "rhs": norm(rhs(left, right, universe)),
                    }
                    break
            if counterexample:
                break
        emit(op, name=name, holds=counterexample is None, counterexample=counterexample)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
