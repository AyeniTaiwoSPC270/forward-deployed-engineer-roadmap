"""estimate.py — point estimates, intervals, and a bootstrap that does not lie."""

from __future__ import annotations

import math
import random
from statistics import NormalDist


def _numbers(xs, name="sample"):
    if not isinstance(xs, (list, tuple)) or len(xs) == 0:
        raise ValueError(f"{name} must be a non-empty sequence")
    out = []
    for value in xs:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must contain numbers")
        out.append(float(value))
    return out


def mean(xs) -> float:
    values = _numbers(xs)
    return sum(values) / len(values)


def sample_variance(xs) -> float:
    values = _numbers(xs)
    if len(values) < 2:
        raise ValueError("sample variance needs at least two values")
    mu = sum(values) / len(values)
    return sum((value - mu) ** 2 for value in values) / (len(values) - 1)


def standard_error(xs) -> float:
    values = _numbers(xs)
    if len(values) < 2:
        raise ValueError("standard error needs at least two values")
    return math.sqrt(sample_variance(values) / len(values))


def _z(conf: float) -> float:
    if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not 0 < conf < 1:
        raise ValueError("conf must be between 0 and 1")
    return NormalDist().inv_cdf(0.5 + conf / 2.0)


def ci_mean(xs, conf: float = 0.95) -> tuple[float, float]:
    values = _numbers(xs)
    if len(values) < 2:
        raise ValueError("interval needs at least two values")
    z = _z(conf)
    mu = sum(values) / len(values)
    half = z * math.sqrt(sample_variance(values) / len(values))
    return (mu - half, mu + half)


def wilson_interval(successes: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    if isinstance(successes, bool) or not isinstance(successes, int):
        raise ValueError("successes must be an integer")
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("n must be an integer")
    if n <= 0:
        raise ValueError("n must be positive")
    if successes < 0 or successes > n:
        raise ValueError("successes must be between 0 and n")
    z = _z(conf)
    p = successes / n
    denominator = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / denominator
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denominator
    low = max(0.0, centre - half)
    high = min(1.0, centre + half)
    if low < 1e-12:
        low = 0.0
    if high > 1.0 - 1e-12:
        high = 1.0
    return (low, high)


def bootstrap_ci(xs, statistic, conf: float = 0.95, seed: int = 0, resamples: int = 2000):
    values = _numbers(xs)
    _z(conf)
    if not callable(statistic):
        raise ValueError("statistic must be callable")
    if isinstance(resamples, bool) or not isinstance(resamples, int) or resamples < 100:
        raise ValueError("resamples must be an integer of at least 100")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    rng = random.Random(seed)
    n = len(values)
    stats = []
    for _ in range(resamples):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        stats.append(float(statistic(sample)))
    stats.sort()
    alpha = (1.0 - conf) / 2.0
    low_index = int(alpha * resamples)
    high_index = min(resamples - 1, int((1.0 - alpha) * resamples))
    return (stats[low_index], stats[high_index])
