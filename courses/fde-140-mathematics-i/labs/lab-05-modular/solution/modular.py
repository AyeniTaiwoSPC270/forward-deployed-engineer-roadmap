#!/usr/bin/env python3
"""Modular arithmetic: powers, inverses, gcd, CRT and a toy RSA.

Usage:  python modular.py <op> <input.json>
Exit codes: 0 ok, 64 usage, 65 bad input, 70 unknown op,
            71 no inverse / inconsistent system.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_DOMAIN = 70
EXIT_IMPOSSIBLE = 71

OPS = ("pow", "inverse", "gcd", "egcd", "crt", "rsa")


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


def integer(data: dict, key: str) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        fail(EXIT_INPUT, f'"{key}" must be an integer')
    return value


def egcd(a: int, b: int) -> tuple[int, int, int]:
    """Return (g, x, y) with a*x + b*y == g == gcd(a, b)."""
    old_r, r = abs(a), abs(b)
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    return old_r, old_s * (1 if a >= 0 else -1), old_t * (1 if b >= 0 else -1)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for divisor in range(2, int(n ** 0.5) + 1):
        if n % divisor == 0:
            return False
    return True


def crt(pairs: list[tuple[int, int]]) -> tuple[int, int]:
    """Combine x ≡ a (mod m) congruences; raise ValueError when inconsistent."""
    x, modulus = 0, 1
    for a, m in pairs:
        g, p, _ = egcd(modulus, m)
        if (a - x) % g != 0:
            raise ValueError("congruences are inconsistent")
        lcm = modulus // g * m
        step = ((a - x) // g * p) % (m // g)
        x = (x + modulus * step) % lcm
        modulus = lcm
    return x, modulus


def emit(op: str, **payload) -> None:
    print(json.dumps({"op": op, **payload}, sort_keys=True))


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        fail(EXIT_USAGE, "usage: modular.py <op> <input.json>")
    op = argv[1]
    if op not in OPS:
        fail(EXIT_DOMAIN, f"unknown operation: {op}")

    data = load(argv[2])

    if op == "pow":
        base = integer(data, "base")
        exponent = integer(data, "exponent")
        modulus = integer(data, "modulus")
        if exponent < 0 or modulus < 1:
            fail(EXIT_INPUT, "exponent must be >= 0 and modulus >= 1")
        emit(op, value=pow(base, exponent, modulus), base=base % modulus,
             exponent=exponent, modulus=modulus)

    elif op == "inverse":
        a = integer(data, "a")
        m = integer(data, "m")
        if m < 2:
            fail(EXIT_INPUT, "modulus must be at least 2")
        g, x, _ = egcd(a % m, m)
        if g != 1:
            fail(EXIT_IMPOSSIBLE, f"{a} has no inverse modulo {m}")
        emit(op, value=x % m, a=a, m=m)

    elif op == "gcd":
        a = integer(data, "a")
        b = integer(data, "b")
        g, x, y = egcd(a, b)
        from math import lcm as _lcm
        emit(op, gcd=g, lcm=_lcm(a, b) if a and b else 0, bezout=[x, y])

    elif op == "egcd":
        a = integer(data, "a")
        b = integer(data, "b")
        g, x, y = egcd(a, b)
        if a * x + b * y != g:
            fail(EXIT_INPUT, "internal identity failure")
        emit(op, gcd=g, x=x, y=y, check=a * x + b * y)

    elif op == "crt":
        raw = data.get("congruences")
        if not isinstance(raw, list) or not raw:
            fail(EXIT_INPUT, '"congruences" must be a non-empty list')
        pairs = []
        for item in raw:
            if not isinstance(item, list) or len(item) != 2:
                fail(EXIT_INPUT, "each congruence must be [remainder, modulus]")
            a, m = item
            if not isinstance(a, int) or not isinstance(m, int) or isinstance(a, bool) or isinstance(m, bool):
                fail(EXIT_INPUT, "congruence values must be integers")
            if m < 1:
                fail(EXIT_INPUT, "moduli must be >= 1")
            pairs.append((a % m if m else a, m))
        try:
            x, modulus = crt(pairs)
        except ValueError as exc:
            fail(EXIT_IMPOSSIBLE, str(exc))
        emit(op, solution=x, modulus=modulus, congruences=raw)

    else:  # rsa
        p = integer(data, "p")
        q = integer(data, "q")
        e = integer(data, "e")
        message = integer(data, "message")
        if not (is_prime(p) and is_prime(q)):
            fail(EXIT_INPUT, "p and q must be prime")
        if p == q:
            fail(EXIT_INPUT, "p and q must be distinct")
        n = p * q
        phi = (p - 1) * (q - 1)
        if __import__("math").gcd(e, phi) != 1:
            fail(EXIT_INPUT, "e must be coprime to phi(n)")
        if not 0 <= message < n:
            fail(EXIT_INPUT, "message must be in [0, n)")
        d = pow(e, -1, phi)
        ciphertext = pow(message, e, n)
        decrypted = pow(ciphertext, d, n)
        emit(op, n=n, phi=phi, d=d, ciphertext=ciphertext, decrypted=decrypted,
             valid=decrypted == message)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
