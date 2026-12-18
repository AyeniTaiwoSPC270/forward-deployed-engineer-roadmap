#!/usr/bin/env python3
"""Counting: permutations, combinations, distributions, inclusion-exclusion.

Usage:  python counting.py <op> <input.json>
Exit codes: 0 ok, 64 usage, 65 bad input, 70 unknown op.
"""

from __future__ import annotations

import json
import math
import sys
from itertools import combinations

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_DOMAIN = 70

OPS = ("permutations", "combinations", "multiset", "stars_bars", "inclusion",
       "derangements", "pairs")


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


def integer(data: dict, key: str, minimum: int = 0) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        fail(EXIT_INPUT, f'"{key}" must be an integer')
    if value < minimum:
        fail(EXIT_INPUT, f'"{key}" must be at least {minimum}')
    return value


def choose(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    return math.comb(n, k)


def permute(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    return math.factorial(n) // math.factorial(n - k)


def multiset(counts: list[int]) -> int:
    total = sum(counts)
    value = math.factorial(total)
    for count in counts:
        value //= math.factorial(count)
    return value


def stars_bars(n: int, k: int, min_one: bool) -> int:
    if k == 0:
        return 1 if n == 0 else 0
    if min_one:
        return choose(n - 1, k - 1)
    return choose(n + k - 1, k - 1)


def lcm(a: int, b: int) -> int:
    return a // math.gcd(a, b) * b


def divisible_by_any(limit: int, divisors: list[int]) -> int:
    total = 0
    for size in range(1, len(divisors) + 1):
        for combo in combinations(divisors, size):
            step = 1
            for d in combo:
                step = lcm(step, d)
            total += (-1) ** (size + 1) * (limit // step)
    return total


def derangements(n: int) -> int:
    if n == 0:
        return 1
    if n == 1:
        return 0
    prev2, prev1 = 1, 0
    for k in range(2, n + 1):
        prev2, prev1 = prev1, (k - 1) * (prev1 + prev2)
    return prev1


def emit(op: str, value: int, **extra) -> None:
    print(json.dumps({"op": op, "value": value, **extra}, sort_keys=True))


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        fail(EXIT_USAGE, "usage: counting.py <op> <input.json>")
    op = argv[1]
    if op not in OPS:
        fail(EXIT_DOMAIN, f"unknown operation: {op}")

    data = load(argv[2])

    if op in ("permutations", "combinations"):
        n = integer(data, "n")
        k = integer(data, "k")
        value = permute(n, k) if op == "permutations" else choose(n, k)
        emit(op, value, n=n, k=k)

    elif op == "multiset":
        counts = data.get("counts")
        if not isinstance(counts, list) or not counts:
            fail(EXIT_INPUT, '"counts" must be a non-empty list')
        if any(not isinstance(c, int) or isinstance(c, bool) or c < 0 for c in counts):
            fail(EXIT_INPUT, '"counts" must contain non-negative integers')
        emit(op, multiset(counts), counts=counts)

    elif op == "stars_bars":
        n = integer(data, "n")
        k = integer(data, "k", minimum=1)
        min_one = data.get("min_one", False)
        if not isinstance(min_one, bool):
            fail(EXIT_INPUT, '"min_one" must be a boolean')
        emit(op, stars_bars(n, k, min_one), n=n, k=k, min_one=min_one)

    elif op == "inclusion":
        limit = integer(data, "limit", minimum=1)
        divisors = data.get("divisors")
        if not isinstance(divisors, list) or not divisors:
            fail(EXIT_INPUT, '"divisors" must be a non-empty list')
        if any(not isinstance(d, int) or isinstance(d, bool) or d < 2 for d in divisors):
            fail(EXIT_INPUT, '"divisors" must contain integers >= 2')
        emit(op, divisible_by_any(limit, divisors), limit=limit, divisors=divisors)

    elif op == "derangements":
        emit(op, derangements(integer(data, "n")), n=integer(data, "n"))

    else:  # pairs
        n = integer(data, "n")
        emit(op, choose(n, 2), n=n)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
