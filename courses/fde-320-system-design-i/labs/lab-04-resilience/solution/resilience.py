"""resilience.py — bound the blast radius of a slow dependency."""

from __future__ import annotations

RETRYABLE = {408, 425, 429, 500, 502, 503, 504}


def retryable(status: int | None = None, timed_out: bool = False) -> bool:
    if timed_out:
        return True
    if status is None:
        return False
    if isinstance(status, bool) or not isinstance(status, int):
        raise ValueError("status must be an integer")
    return status in RETRYABLE


def backoff_delay(attempt: int, base: float = 0.5, cap: float = 10.0,
                  jitter: float = 0.0, sample: float = 0.5) -> float:
    if isinstance(attempt, bool) or not isinstance(attempt, int) or attempt < 1:
        raise ValueError("attempt must be a positive integer")
    if base <= 0 or cap <= 0:
        raise ValueError("base and cap must be positive")
    if not 0 <= jitter <= 1:
        raise ValueError("jitter must be in [0, 1]")
    if not 0 <= sample <= 1:
        raise ValueError("sample must be in [0, 1]")
    raw = min(cap, base * (2 ** (attempt - 1)))
    return round(raw * (1 - jitter * sample), 3)


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, reset_timeout: float = 30.0, clock=None):
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be at least 1")
        if reset_timeout <= 0:
            raise ValueError("reset_timeout must be positive")
        import time
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self._clock = clock or time.monotonic
        self.failures = 0
        self.state = "closed"
        self.opened_at = None

    def allow(self) -> bool:
        if self.state == "closed":
            return True
        if self.state == "open":
            if self._clock() - self.opened_at >= self.reset_timeout:
                self.state = "half_open"
                return True
            return False
        return True  # half-open: one probe at a time

    def record_success(self) -> None:
        self.failures = 0
        self.state = "closed"
        self.opened_at = None

    def record_failure(self) -> None:
        self.failures += 1
        if self.state == "half_open" or self.failures >= self.failure_threshold:
            self.state = "open"
            self.opened_at = self._clock()
