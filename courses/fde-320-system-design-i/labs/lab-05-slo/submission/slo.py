"""slo.py — turn an SLO into a budget and a paging decision."""

from __future__ import annotations


def _slo(value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("slo must be a number")
    if not 0 < value < 1:
        raise ValueError("slo must be between 0 and 1")
    return float(value)


def availability(good: int, total: int) -> float:
    if isinstance(total, bool) or not isinstance(total, int) or total <= 0:
        raise ValueError("total must be a positive integer")
    if isinstance(good, bool) or not isinstance(good, int) or good < 0 or good > total:
        raise ValueError("good must be between 0 and total")
    return round(good / total, 6)


def error_budget_minutes(window_days: int, slo: float) -> float:
    if isinstance(window_days, bool) or not isinstance(window_days, int) or window_days <= 0:
        raise ValueError("window_days must be a positive integer")
    return round(window_days * 24 * 60 * (1 - _slo(slo)), 2)


def burn_rate(error_rate: float, slo: float) -> float:
    if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or error_rate < 0:
        raise ValueError("error_rate must be non-negative")
    return round(error_rate / (1 - _slo(slo)), 4)


def budget_remaining(total_minutes: float, minutes_used: float) -> float:
    if total_minutes < 0 or minutes_used < 0:
        raise ValueError("minutes must be non-negative")
    return round(total_minutes - minutes_used, 2)


def alert_level(burn: float, short_window: bool = True) -> str:
    if isinstance(burn, bool) or not isinstance(burn, (int, float)) or burn < 0:
        raise ValueError("burn must be non-negative")
    if short_window:
        if burn >= 14.4:
            return "page"
        if burn >= 6:
            return "ticket"
    else:
        if burn >= 6:
            return "page"
        if burn >= 1:
            return "ticket"
    return "ok"


def minutes_to_exhaust(budget_minutes: float, error_rate: float, slo: float) -> float | None:
    if budget_minutes < 0:
        raise ValueError("budget_minutes must be non-negative")
    if error_rate <= 0:
        return None
    per_minute = error_rate
    if per_minute >= 1:
        return 0.0
    return round(budget_minutes / per_minute, 1)
