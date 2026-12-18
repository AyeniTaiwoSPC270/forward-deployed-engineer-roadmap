"""dist.py — the four distributions, with their assumptions checked."""

from __future__ import annotations

import math


def _prob(p: float) -> float:
    if isinstance(p, bool) or not isinstance(p, (int, float)):
        raise ValueError("p must be a number")
    p = float(p)
    if not 0.0 <= p <= 1.0:
        raise ValueError("p must be between 0 and 1")
    return p


def _int(name: str, value) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    return value


def binomial_pmf(n: int, k: int, p: float) -> float:
    n = _int("n", n)
    k = _int("k", k)
    prob = _prob(p)
    if n < 0:
        raise ValueError("n must be non-negative")
    if k < 0 or k > n:
        raise ValueError("k must be between 0 and n")
    return math.comb(n, k) * (prob ** k) * ((1.0 - prob) ** (n - k))


def binomial_mean(n: int, p: float) -> float:
    n = _int("n", n)
    prob = _prob(p)
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * prob


def binomial_variance(n: int, p: float) -> float:
    n = _int("n", n)
    prob = _prob(p)
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * prob * (1.0 - prob)


def poisson_pmf(k: int, lam: float) -> float:
    k = _int("k", k)
    if k < 0:
        raise ValueError("k must be non-negative")
    if isinstance(lam, bool) or not isinstance(lam, (int, float)) or lam <= 0:
        raise ValueError("lam must be positive")
    return math.exp(-lam) * (lam ** k) / math.factorial(k)


def normal_pdf(x: float, mu: float = 0.0, sigma: float = 1.0) -> float:
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    z = (x - mu) / sigma
    return math.exp(-0.5 * z * z) / (sigma * math.sqrt(2.0 * math.pi))


def normal_cdf(x: float, mu: float = 0.0, sigma: float = 1.0) -> float:
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    z = (x - mu) / sigma
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def z_score(x: float, mu: float, sigma: float) -> float:
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    return (x - mu) / sigma


def dispersion_ratio(counts: list[float]) -> float:
    if len(counts) < 2:
        raise ValueError("need at least two counts")
    mean = sum(counts) / len(counts)
    if mean <= 0:
        raise ValueError("mean must be positive")
    var = sum((c - mean) ** 2 for c in counts) / (len(counts) - 1)
    return var / mean


def is_overdispersed(counts: list[float], threshold: float = 1.5) -> bool:
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    return dispersion_ratio(counts) > threshold
