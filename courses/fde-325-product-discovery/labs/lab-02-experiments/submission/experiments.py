"""experiments.py — size the test before you read the result."""

from __future__ import annotations

import math
from statistics import NormalDist


def _rate(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    if not 0 < value < 1:
        raise ValueError(f"{name} must be between 0 and 1")
    return float(value)


def sample_size(baseline_rate: float, mde_abs: float, alpha: float = 0.05,
                power: float = 0.8) -> int:
    p1 = _rate(baseline_rate, "baseline_rate")
    if isinstance(mde_abs, bool) or not isinstance(mde_abs, (int, float)) or mde_abs == 0:
        raise ValueError("mde_abs must be a non-zero number")
    p2 = p1 + mde_abs
    if not 0 < p2 < 1:
        raise ValueError("treatment rate must be between 0 and 1")
    if not 0 < alpha < 1 or not 0 < power < 1:
        raise ValueError("alpha and power must be between 0 and 1")
    normal = NormalDist()
    z_alpha = normal.inv_cdf(1 - alpha / 2)
    z_power = normal.inv_cdf(power)
    variance = p1 * (1 - p1) + p2 * (1 - p2)
    n = ((z_alpha + z_power) ** 2 * variance) / (p2 - p1) ** 2
    return math.ceil(n)


def z_test(control_n: int, control_conv: int, treat_n: int, treat_conv: int) -> dict:
    for value, name in ((control_n, "control_n"), (treat_n, "treat_n")):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer")
    for value, name, total in ((control_conv, "control_conv", control_n),
                               (treat_conv, "treat_conv", treat_n)):
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= total:
            raise ValueError(f"{name} must be between 0 and its sample size")
    p1 = control_conv / control_n
    p2 = treat_conv / treat_n
    pooled = (control_conv + treat_conv) / (control_n + treat_n)
    se = math.sqrt(pooled * (1 - pooled) * (1 / control_n + 1 / treat_n))
    if se == 0:
        return {"lift": 0.0, "z": 0.0, "p_value": 1.0}
    z = (p2 - p1) / se
    p_value = 2 * (1 - NormalDist().cdf(abs(z)))
    return {"lift": round(p2 - p1, 6), "z": round(z, 4), "p_value": round(p_value, 6)}


def decide(result: dict, alpha: float = 0.05) -> str:
    if not isinstance(result, dict) or "p_value" not in result or "lift" not in result:
        raise ValueError("result must come from z_test")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    if result["p_value"] >= alpha:
        return "inconclusive"
    return "ship" if result["lift"] > 0 else "stop"


def is_valid_peek(planned_n: int, current_n: int) -> bool:
    if isinstance(planned_n, bool) or not isinstance(planned_n, int) or planned_n <= 0:
        raise ValueError("planned_n must be a positive integer")
    if isinstance(current_n, bool) or not isinstance(current_n, int) or current_n < 0:
        raise ValueError("current_n must be a non-negative integer")
    return current_n >= planned_n
