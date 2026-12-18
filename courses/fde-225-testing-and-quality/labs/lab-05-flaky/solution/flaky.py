"""Expose instability, name its cause, and quarantine it with a deadline."""

from __future__ import annotations

import re
from datetime import date, datetime, timezone

CATEGORIES = [
    ("network", ("connectionerror", "timeout", "econnrefused", "503", "429", "dns")),
    ("resource", ("too many open files", "enospc", "memoryerror", "disk full")),
    ("async", ("thread", "race", "eventually", "not yet", "wait")),
    ("time", ("timezone", "utc", "midnight", "23:59", "freeze_time")),
    ("random", ("random", "pythonhashseed", "uuid", "seed")),
    ("order", ("in isolation", "previous test", "polluted")),
]


def repeat(fn, n: int) -> dict:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be >= 1")
    failures = 0
    first_error = None
    for _ in range(n):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - the point is to count them
            failures += 1
            if first_error is None:
                first_error = f"{type(exc).__name__}: {exc}"
    return {
        "runs": n,
        "failures": failures,
        "flaky": 0 < failures < n,
        "first_error": first_error,
    }


def classify(text: str) -> str:
    if not isinstance(text, str) or not text:
        return "unknown"
    lowered = text.lower()
    for category, needles in CATEGORIES:
        if any(needle in lowered for needle in needles):
            return category
    if re.search(r"(?<![a-z])order(?![a-z])", lowered):
        return "order"
    return "unknown"


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


class Quarantine:
    def __init__(self):
        self._entries: dict[str, dict] = {}

    def add(self, test_id: str, reason: str, ticket: str, days: int = 14) -> None:
        if test_id in self._entries:
            raise ValueError(f"duplicate test: {test_id!r}")
        if not isinstance(days, int) or isinstance(days, bool) or days < 1:
            raise ValueError("days must be >= 1")
        if not reason or not str(reason).strip():
            raise ValueError("empty reason")
        if not ticket or not str(ticket).strip():
            raise ValueError("empty ticket")
        self._entries[test_id] = {
            "reason": reason,
            "ticket": ticket,
            "days": days,
            "added": _today(),
        }

    def release(self, test_id: str) -> bool:
        return self._entries.pop(test_id, None) is not None

    def _parse(self, today: str) -> date:
        try:
            parsed = date.fromisoformat(today)
        except (TypeError, ValueError) as exc:
            raise ValueError("invalid today") from exc
        return parsed

    def expired(self, today: str) -> list[str]:
        today_date = self._parse(today)
        found = []
        for test_id, entry in self._entries.items():
            added = date.fromisoformat(entry["added"])
            if (today_date - added).days >= entry["days"]:
                found.append(test_id)
        return sorted(found)

    def summary(self, today: str) -> dict:
        expired = self.expired(today)
        return {
            "total": len(self._entries),
            "active": len(self._entries) - len(expired),
            "expired": len(expired),
        }
