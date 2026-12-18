"""retry.py — classify failures and wait without stampeding a sick vendor."""

from __future__ import annotations

import random

RETRYABLE = {408, 425, 429, 500, 502, 503, 504}


def is_retryable(status) -> bool:
    if status is None:
        return True  # timeout or connection failure: outcome unknown, caller decides idempotency
    if isinstance(status, bool) or not isinstance(status, int):
        raise ValueError("status must be an integer or None")
    if status < 100 or status > 599:
        raise ValueError("status must be a valid HTTP status")
    return status in RETRYABLE


def retry_after(headers: dict) -> int | None:
    if headers is None:
        return None
    if not isinstance(headers, dict):
        raise ValueError("headers must be a dict")
    for key, value in headers.items():
        if str(key).lower() == "retry-after":
            try:
                seconds = int(str(value).strip())
            except ValueError as exc:
                raise ValueError("Retry-After must be integer seconds") from exc
            if seconds < 0:
                raise ValueError("Retry-After cannot be negative")
            return seconds
    return None


def delay(attempt: int, base: float = 0.5, cap: float = 30.0, seed: int = 0) -> float:
    if isinstance(attempt, bool) or not isinstance(attempt, int) or attempt < 0:
        raise ValueError("attempt must be a non-negative integer")
    if base <= 0 or cap <= 0:
        raise ValueError("base and cap must be positive")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    ceiling = min(cap, base * (2 ** attempt))
    return random.Random(seed + attempt).uniform(0.0, ceiling)


def plan(status, attempt: int, headers: dict | None = None, max_attempts: int = 5,
         base: float = 0.5, cap: float = 30.0, seed: int = 0) -> dict:
    if isinstance(attempt, bool) or not isinstance(attempt, int) or attempt < 1:
        raise ValueError("attempt must be a positive integer")
    if isinstance(max_attempts, bool) or not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer")
    retryable = is_retryable(status)
    if not retryable:
        return {"retry": False, "delay": None, "reason": "permanent"}
    if attempt >= max_attempts:
        return {"retry": False, "delay": None, "reason": "exhausted"}
    wait = retry_after(headers)
    if wait is None:
        wait = delay(attempt, base, cap, seed)
    return {"retry": True, "delay": wait, "reason": "retryable"}
