# Lab 6 — Token bucket and circuit breaker

**4 hours · 17 hidden tests · pass 70**

Build `resilience.py`: a token bucket for rate limiting and a three-state circuit breaker, both driven by an injected clock so the tests are deterministic.

## Interface

```python
class TokenBucket:
    def __init__(self, rate, capacity, now=0.0)
    def allow(self, now, tokens=1.0) -> bool
    def available(self, now) -> float

class CircuitBreaker:
    def __init__(self, failure_threshold=3, cooldown=30.0)
    @property
    def state(self) -> str                  # "closed" | "open" | "half-open"
    def allow(self, now) -> bool
    def record_success(self) -> None
    def record_failure(self, now) -> None
```

## Rules

- Bucket refills at `rate` per second, capped at `capacity`; starts full; time cannot move backwards; tokens must be positive.
- Breaker opens after `failure_threshold` consecutive failures, rejects calls while open, moves to half-open at `now - opened_at >= cooldown`, closes on success, and reopens immediately on a half-open failure.
- Success resets the failure count. Constructor validates threshold and cooldown.
- No wall clock inside either class.

## Tests check

Full bucket, capacity exhaustion, refill, cap, multi-token requests, backwards time, bad config; breaker threshold, open rejection, half-open at the cooldown boundary, close on success, reopen on half-open failure, and reset semantics.

:::checklist
- I can explain why the breaker protects the vendor as well as me.
- My timeout is shorter than the caller's deadline.
- Rate limiting is per client and respects `Retry-After`.
:::
