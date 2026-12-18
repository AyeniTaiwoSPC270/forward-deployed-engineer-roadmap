"""prob.py — probability rules, computed rather than guessed."""

from __future__ import annotations

import math


def _check(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0 and 1")
    return value


def complement(p: float) -> float:
    return 1.0 - _check("p", p)


def union(p_a: float, p_b: float, p_both: float) -> float:
    a = _check("p_a", p_a)
    b = _check("p_b", p_b)
    both = _check("p_both", p_both)
    if both > min(a, b) + 1e-12:
        raise ValueError("p_both cannot exceed p_a or p_b")
    return a + b - both


def conditional(p_both: float, p_b: float) -> float:
    both = _check("p_both", p_both)
    b = _check("p_b", p_b)
    if b == 0.0:
        raise ValueError("p_b must be greater than 0")
    if both > b + 1e-12:
        raise ValueError("p_both cannot exceed p_b")
    return both / b


def bayes(prior: float, sensitivity: float, false_positive: float) -> float:
    p = _check("prior", prior)
    sens = _check("sensitivity", sensitivity)
    fp = _check("false_positive", false_positive)
    evidence = sens * p + fp * (1.0 - p)
    if evidence == 0.0:
        raise ValueError("evidence is zero")
    return (sens * p) / evidence


def at_least_one(p: float, n: int) -> float:
    prob = _check("p", p)
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")
    return 1.0 - (1.0 - prob) ** n


def combinations(n: int, k: int) -> int:
    if isinstance(n, bool) or isinstance(k, bool) or not isinstance(n, int) or not isinstance(k, int):
        raise ValueError("n and k must be integers")
    if n < 0 or k < 0:
        raise ValueError("n and k must be non-negative")
    if k > n:
        raise ValueError("k cannot exceed n")
    return math.comb(n, k)


def expected_value(values: list[float], probs: list[float]) -> float:
    if len(values) != len(probs):
        raise ValueError("values and probs must be the same length")
    if not values:
        raise ValueError("values cannot be empty")
    total = 0.0
    for prob in probs:
        total += _check("probability", prob)
    if abs(total - 1.0) > 1e-9:
        raise ValueError(f"probabilities must sum to 1, got {total}")
    return sum(float(value) * float(prob) for value, prob in zip(values, probs))
