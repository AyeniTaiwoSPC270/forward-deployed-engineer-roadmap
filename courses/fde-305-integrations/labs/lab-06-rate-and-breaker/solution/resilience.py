"""resilience.py — a token bucket and a circuit breaker with an injected clock."""

from __future__ import annotations


class TokenBucket:
    def __init__(self, rate: float, capacity: float, now: float = 0.0):
        if rate <= 0 or capacity <= 0:
            raise ValueError("rate and capacity must be positive")
        self.rate = float(rate)
        self.capacity = float(capacity)
        self.tokens = float(capacity)
        self.last = float(now)

    def _refill(self, now: float) -> None:
        if now < self.last:
            raise ValueError("time cannot move backwards")
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = float(now)

    def allow(self, now: float, tokens: float = 1.0) -> bool:
        if tokens <= 0:
            raise ValueError("tokens must be positive")
        self._refill(now)
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False

    def available(self, now: float) -> float:
        self._refill(now)
        return self.tokens


class CircuitBreaker:
    def __init__(self, failure_threshold: int = 3, cooldown: float = 30.0):
        if isinstance(failure_threshold, bool) or not isinstance(failure_threshold, int) or failure_threshold < 1:
            raise ValueError("failure_threshold must be a positive integer")
        if cooldown <= 0:
            raise ValueError("cooldown must be positive")
        self.failure_threshold = failure_threshold
        self.cooldown = float(cooldown)
        self._state = "closed"
        self._failures = 0
        self._opened_at: float | None = None

    @property
    def state(self) -> str:
        return self._state

    def allow(self, now: float) -> bool:
        if self._state == "open":
            if self._opened_at is not None and now - self._opened_at >= self.cooldown:
                self._state = "half-open"
                return True
            return False
        return True

    def record_success(self) -> None:
        self._failures = 0
        self._state = "closed"
        self._opened_at = None

    def record_failure(self, now: float) -> None:
        if self._state == "half-open":
            self._state = "open"
            self._opened_at = float(now)
            return
        self._failures += 1
        if self._failures >= self.failure_threshold:
            self._state = "open"
            self._opened_at = float(now)
