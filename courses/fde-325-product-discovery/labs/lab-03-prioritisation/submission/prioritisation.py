"""prioritisation.py — make the comparison explicit enough to argue with."""

from __future__ import annotations

IMPACTS = {0.25, 0.5, 1.0, 2.0, 3.0}
LEVELS = ("must", "should", "could", "wont")


def rice_score(reach: float, impact: float, confidence: float, effort: float) -> float:
    if isinstance(reach, bool) or not isinstance(reach, (int, float)) or reach <= 0:
        raise ValueError("reach must be positive")
    if impact not in IMPACTS:
        raise ValueError("impact must be one of 0.25, 0.5, 1, 2, 3")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise ValueError("confidence must be a number")
    if not 0 < confidence <= 1:
        raise ValueError("confidence must be in (0, 1]")
    if isinstance(effort, bool) or not isinstance(effort, (int, float)) or effort <= 0:
        raise ValueError("effort must be positive")
    return round(reach * impact * confidence / effort, 2)


def rank(items: list[dict]) -> list[dict]:
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    scored = []
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"]:
            raise ValueError("each item needs a name")
        score = rice_score(item["reach"], item["impact"], item["confidence"], item["effort"])
        scored.append({**item, "score": score})
    return sorted(scored, key=lambda row: (-row["score"], row["name"]))


def moscow(items: list[dict], capacity: float) -> dict:
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    buckets = {level: [] for level in LEVELS}
    for item in items:
        level = item.get("level") if isinstance(item, dict) else None
        if level not in LEVELS:
            raise ValueError("level must be must/should/could/wont")
        cost = item.get("cost")
        if isinstance(cost, bool) or not isinstance(cost, (int, float)) or cost < 0:
            raise ValueError("cost must be non-negative")
        buckets[level].append(item)
    must_cost = sum(item["cost"] for item in buckets["must"])
    if must_cost > capacity:
        raise ValueError("musts exceed capacity")
    return buckets


def cost_of_delay(delay_per_month: float, duration_months: float) -> float:
    if delay_per_month < 0:
        raise ValueError("delay_per_month must be non-negative")
    if isinstance(duration_months, bool) or not isinstance(duration_months, (int, float)) or duration_months <= 0:
        raise ValueError("duration_months must be positive")
    return round(delay_per_month / duration_months, 2)
