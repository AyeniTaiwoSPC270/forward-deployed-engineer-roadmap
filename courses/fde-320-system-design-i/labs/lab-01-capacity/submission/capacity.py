"""capacity.py — the four sums before the diagram."""

from __future__ import annotations

import math


def _positive(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ValueError(f"{name} must be positive")
    return float(value)


def peak_qps(dau: int, actions_per_user: float, peak_factor: float = 4.0, seconds: float = 86400.0) -> float:
    if isinstance(dau, bool) or not isinstance(dau, int) or dau <= 0:
        raise ValueError("dau must be a positive integer")
    _positive(actions_per_user, "actions_per_user")
    _positive(peak_factor, "peak_factor")
    _positive(seconds, "seconds")
    return round(dau * actions_per_user / seconds * peak_factor, 2)


def concurrency(qps: float, latency_ms: float) -> float:
    _positive(qps, "qps")
    _positive(latency_ms, "latency_ms")
    return round(qps * latency_ms / 1000.0, 2)


def storage_bytes(rows_per_day: int, bytes_per_row: int, days: int,
                  replication: int = 3, index_overhead: float = 0.4) -> int:
    if isinstance(rows_per_day, bool) or not isinstance(rows_per_day, int) or rows_per_day <= 0:
        raise ValueError("rows_per_day must be a positive integer")
    if isinstance(bytes_per_row, bool) or not isinstance(bytes_per_row, int) or bytes_per_row <= 0:
        raise ValueError("bytes_per_row must be a positive integer")
    if isinstance(days, bool) or not isinstance(days, int) or days <= 0:
        raise ValueError("days must be a positive integer")
    if isinstance(replication, bool) or not isinstance(replication, int) or replication <= 0:
        raise ValueError("replication must be a positive integer")
    if index_overhead < 0:
        raise ValueError("index_overhead must be non-negative")
    base = rows_per_day * bytes_per_row * days
    return int(base * (1 + index_overhead) * replication)


def utilisation_latency(base_ms: float, utilisation: float) -> float:
    _positive(base_ms, "base_ms")
    if isinstance(utilisation, bool) or not isinstance(utilisation, (int, float)):
        raise ValueError("utilisation must be a number")
    if not 0 < utilisation < 1:
        raise ValueError("utilisation must be between 0 and 1")
    return round(base_ms / (1 - utilisation), 2)


def instances_needed(qps: float, per_instance_qps: float, headroom: float = 0.6) -> int:
    _positive(qps, "qps")
    _positive(per_instance_qps, "per_instance_qps")
    if not 0 < headroom <= 1:
        raise ValueError("headroom must be in (0, 1]")
    return max(1, math.ceil(qps / (per_instance_qps * headroom)))
