"""perf.py — turn a page measurement into a rating and a budget decision."""

from __future__ import annotations

import math


def percentile(values: list[float], p: float) -> float:
    if not isinstance(values, list) or not values:
        raise ValueError("values must be a non-empty list")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values):
        raise ValueError("values must contain numbers")
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not 0 < p <= 100:
        raise ValueError("p must be between 0 and 100")
    ordered = sorted(float(v) for v in values)
    rank = max(1, math.ceil(p / 100.0 * len(ordered)))
    return ordered[rank - 1]


def summarize(values: list[float]) -> dict:
    if not isinstance(values, list) or not values:
        raise ValueError("values must be a non-empty list")
    return {
        "count": len(values),
        "p50": percentile(values, 50),
        "p75": percentile(values, 75),
        "p95": percentile(values, 95),
        "worst": max(values),
    }


def lcp_rating(ms: float) -> str:
    return _rating(ms, 2500, 4000, "LCP")


def inp_rating(ms: float) -> str:
    return _rating(ms, 200, 500, "INP")


def cls_rating(value: float) -> str:
    return _rating(value, 0.1, 0.25, "CLS")


def _rating(value: float, good: float, poor: float, name: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ValueError(f"{name} must be a non-negative number")
    if value <= good:
        return "good"
    if value <= poor:
        return "needs-improvement"
    return "poor"


def rate(report: dict) -> dict:
    if not isinstance(report, dict):
        raise ValueError("report must be a dict")
    ratings = {}
    if "lcp" in report:
        ratings["lcp"] = lcp_rating(report["lcp"])
    if "inp" in report:
        ratings["inp"] = inp_rating(report["inp"])
    if "cls" in report:
        ratings["cls"] = cls_rating(report["cls"])
    if not ratings:
        raise ValueError("report has no Core Web Vitals")
    order = {"good": 0, "needs-improvement": 1, "poor": 2}
    ratings["overall"] = max(ratings.values(), key=lambda item: order[item])
    return ratings


def budget_check(report: dict, budget: dict) -> dict:
    if not isinstance(report, dict) or not isinstance(budget, dict):
        raise ValueError("report and budget must be dicts")
    failures = []
    for metric, limit in budget.items():
        if metric not in report:
            continue
        actual = report[metric]
        if isinstance(actual, bool) or not isinstance(actual, (int, float)):
            raise ValueError(f"{metric} must be numeric")
        if actual > limit:
            failures.append({"metric": metric, "actual": actual, "limit": limit})
    return {"pass": not failures, "failures": failures}
