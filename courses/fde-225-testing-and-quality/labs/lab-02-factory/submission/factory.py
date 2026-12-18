"""Deterministic test data with valid defaults and loud validation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

STATUSES = ("draft", "paid", "shipped", "cancelled")
CURRENCIES = ("USD", "EUR", "GBP")
TICKET_STATUSES = ("open", "waiting", "closed")
PRIORITIES = ("low", "normal", "high", "urgent")
ORDER_DERIVED = ("id", "total_cents", "created_at")
TICKET_DERIVED = ("id", "created_at")

_clock = None
_counters: dict[str, int] = {}


class FrozenClock:
    def __init__(self, start: str = "2027-01-01T00:00:00Z"):
        self._now = datetime.fromisoformat(start.replace("Z", "+00:00"))

    def now(self) -> str:
        return self._now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def advance(self, seconds: int) -> str:
        if not isinstance(seconds, int) or isinstance(seconds, bool):
            raise ValueError(f"invalid seconds: {seconds!r}")
        if seconds < 0:
            raise ValueError(f"invalid seconds: {seconds}")
        self._now += timedelta(seconds=seconds)
        return self.now()


def reset() -> None:
    global _clock
    _clock = FrozenClock()
    _counters.clear()


def _state() -> FrozenClock:
    global _clock
    if _clock is None:
        _clock = FrozenClock()
    return _clock


def _next_id(prefix: str) -> str:
    _counters[prefix] = _counters.get(prefix, 0) + 1
    return f"{prefix}-{_counters[prefix]}"


def _check_fields(overrides, derived, known):
    for key in overrides:
        if key in derived:
            raise ValueError(f"derived field: {key!r}")
        if key not in known:
            raise ValueError(f"unknown field: {key!r}")


def _validate_items(items) -> None:
    if not isinstance(items, list):
        raise ValueError(f"invalid items: {items!r}")
    for item in items:
        sku = item.get("sku")
        if not isinstance(sku, str) or not sku:
            raise ValueError("empty sku")
        qty = item.get("qty")
        if not isinstance(qty, int) or isinstance(qty, bool) or qty < 1:
            raise ValueError(f"invalid qty: {qty!r}")
        unit = item.get("unit_cents")
        if not isinstance(unit, int) or isinstance(unit, bool) or unit < 0:
            raise ValueError(f"invalid unit_cents: {unit!r}")


def make_order(**overrides) -> dict:
    known = ("status", "currency", "items")
    _check_fields(overrides, ORDER_DERIVED, known)

    status = overrides.get("status", "draft")
    if status not in STATUSES:
        raise ValueError(f"invalid status: {status!r}")
    currency = overrides.get("currency", "USD")
    if currency not in CURRENCIES:
        raise ValueError(f"invalid currency: {currency!r}")
    items = overrides.get("items", [{"sku": "A-1", "qty": 1, "unit_cents": 500}])
    _validate_items(items)

    record = {
        "id": _next_id("o"),
        "status": status,
        "currency": currency,
        "items": [dict(item) for item in items],
        "total_cents": sum(item["qty"] * item["unit_cents"] for item in items),
        "created_at": _state().now(),
    }
    _state().advance(60)
    return record


def make_orders(n: int, **overrides) -> list[dict]:
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n must be >= 0")
    return [make_order(**overrides) for _ in range(n)]


def make_ticket(**overrides) -> dict:
    known = ("status", "priority", "assignee_id")
    _check_fields(overrides, TICKET_DERIVED, known)

    status = overrides.get("status", "open")
    if status not in TICKET_STATUSES:
        raise ValueError(f"invalid status: {status!r}")
    priority = overrides.get("priority", "normal")
    if priority not in PRIORITIES:
        raise ValueError(f"invalid priority: {priority!r}")

    return {
        "id": _next_id("t"),
        "status": status,
        "priority": priority,
        "assignee_id": overrides.get("assignee_id"),
        "created_at": _state().now(),
    }


reset()
