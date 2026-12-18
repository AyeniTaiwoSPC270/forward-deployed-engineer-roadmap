#!/usr/bin/env python3
"""Recurrences: master-theorem classification and exact cost tables.

Usage:  python recurrences.py <op> <input.json>

Input for every op: {"a": int >= 1, "b": int >= 2, "power": number >= 0}
with T(n) = a*T(n/b) + n**power, T(1) = 1.

Ops:
  solve   -> {"d": log_b a, "case": 1|2|3, "complexity": "..."}
  table   -> {"n": ..., "value": T(n), "depth": ...}
  levels  -> {"levels": n, "costs": [per-level work], "leaves": ..., "total": ...}

Exit codes: 0 ok, 64 usage, 65 bad input, 70 unknown op.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_DOMAIN = 70

OPS = ("solve", "table", "levels")
EPSILON = 1e-9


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


def positive_int(data: dict, key: str, minimum: int) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        fail(EXIT_INPUT, f'"{key}" must be an integer')
    if value < minimum:
        fail(EXIT_INPUT, f'"{key}" must be at least {minimum}')
    return value


def number(data: dict, key: str) -> float:
    value = data.get(key)
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        fail(EXIT_INPUT, f'"{key}" must be a number')
    if value < 0:
        fail(EXIT_INPUT, f'"{key}" must be >= 0')
    return float(value)


def exponent_a(a: int, b: int) -> float:
    import math
    return math.log(a, b)


def fmt(x: float) -> str:
    if abs(x - round(x)) < EPSILON:
        return str(int(round(x)))
    return f"{x:.3f}".rstrip("0").rstrip(".")


def classify(a: int, b: int, power: float) -> dict:
    d = exponent_a(a, b)
    if power < d - EPSILON:
        case, complexity = 1, f"n^{fmt(d)}"
    elif abs(power - d) <= EPSILON:
        case, complexity = 2, f"n^{fmt(d)} log n"
    else:
        case, complexity = 3, f"n^{fmt(power)}"
    return {"d": round(d, 6), "case": case, "complexity": complexity}


def cost(n: int, a: int, b: int, power: float) -> int:
    """Exact integer cost of T(n) = a*T(n//b) + n^power, T(1) = 1."""
    if n <= 1:
        return 1
    return a * cost(n // b, a, b, power) + int(round(n ** power))


def levels(count: int, a: int, b: int, power: float) -> dict:
    n = b ** count
    costs = []
    for level in range(count):
        nodes = a ** level
        size = n // (b ** level)
        costs.append(nodes * int(round(size ** power)))
    leaves = a ** count
    return {"levels": count, "n": n, "costs": costs, "leaves": leaves,
            "total": sum(costs) + leaves}


def emit(op: str, **payload) -> None:
    print(json.dumps({"op": op, **payload}, sort_keys=True))


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        fail(EXIT_USAGE, "usage: recurrences.py <op> <input.json>")
    op = argv[1]
    if op not in OPS:
        fail(EXIT_DOMAIN, f"unknown operation: {op}")

    data = load(argv[2])
    a = positive_int(data, "a", 1)
    b = positive_int(data, "b", 2)
    power = number(data, "power")

    if op == "solve":
        emit(op, **classify(a, b, power), a=a, b=b, power=power)

    elif op == "table":
        n = positive_int(data, "n", 1)
        value = cost(n, a, b, power)
        depth = 0
        node = n
        while node > 1:
            node //= b
            depth += 1
        emit(op, n=n, value=value, depth=depth, a=a, b=b, power=power)

    else:
        count = positive_int(data, "levels", 1)
        if count > 20:
            fail(EXIT_INPUT, "levels must be <= 20")
        emit(op, **levels(count, a, b, power), a=a, b=b, power=power)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
