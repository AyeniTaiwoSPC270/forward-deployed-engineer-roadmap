"""consistency.py — make the stale window a decision, not a surprise."""

from __future__ import annotations

TIERS = {
    "balance": "strong",
    "payment": "strong",
    "order_status": "read_your_writes",
    "profile": "read_your_writes",
    "feed": "eventual",
    "counts": "eventual",
    "search": "eventual",
}


def tier_for(data_type: str) -> str:
    if not isinstance(data_type, str) or not data_type:
        raise ValueError("data_type must be non-empty")
    if data_type not in TIERS:
        raise ValueError("unknown data type")
    return TIERS[data_type]


def read_ok(lag_ms: int, max_stale_ms: int, requirement: str = "eventual") -> bool:
    if isinstance(lag_ms, bool) or not isinstance(lag_ms, int) or lag_ms < 0:
        raise ValueError("lag_ms must be a non-negative integer")
    if isinstance(max_stale_ms, bool) or not isinstance(max_stale_ms, int) or max_stale_ms < 0:
        raise ValueError("max_stale_ms must be a non-negative integer")
    if requirement not in {"strong", "read_your_writes", "eventual"}:
        raise ValueError("unknown requirement")
    if requirement == "strong":
        return lag_ms == 0
    return lag_ms <= max_stale_ms


def monotonic_read(last_seen: int, replica_value: int) -> int:
    if isinstance(last_seen, bool) or not isinstance(last_seen, int) or last_seen < 0:
        raise ValueError("last_seen must be a non-negative integer")
    if isinstance(replica_value, bool) or not isinstance(replica_value, int) or replica_value < 0:
        raise ValueError("replica_value must be a non-negative integer")
    return max(last_seen, replica_value)


def choose_replica(replicas: list[dict], max_stale_ms: int, requirement: str = "eventual") -> dict | None:
    if not isinstance(replicas, list):
        raise ValueError("replicas must be a list")
    if requirement not in {"strong", "read_your_writes", "eventual"}:
        raise ValueError("unknown requirement")
    eligible = [
        replica for replica in replicas
        if replica.get("healthy") and read_ok(replica.get("lag_ms", 0), max_stale_ms, requirement)
    ]
    if not eligible:
        return None
    return dict(min(eligible, key=lambda replica: replica["lag_ms"]))
