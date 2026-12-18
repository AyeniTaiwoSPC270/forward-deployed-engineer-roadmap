# Lab 4 — Retries and the breaker

**3 hours · 15 hidden tests · pass 70**

Build `resilience.py`: classify retryable failures, compute capped exponential backoff with jitter, and implement a circuit breaker with a half-open probe.

## Interface

```python
def retryable(status=None, timed_out=False) -> bool
def backoff_delay(attempt, base=0.5, cap=10.0, jitter=0.0, sample=0.5) -> float
class CircuitBreaker(failure_threshold=5, reset_timeout=30.0, clock=None)
```

## Rules

- Retryable: 408, 425, 429, 500, 502, 503, 504, and any timeout. Other 4xx are not.
- Backoff: `min(cap, base × 2^(attempt−1)) × (1 − jitter × sample)`, rounded to 3 decimals. Jitter and sample in [0, 1].
- Breaker: closed → allows; after `failure_threshold` consecutive failures → open; after `reset_timeout` → half-open, one probe; success closes and resets, failure in half-open reopens immediately.
- Inject the clock for tests; never call `time.monotonic` directly in assertions.

## Tests check

Doubling and the cap, full and partial jitter, argument bounds, the retryable set and 4xx rejection, opening at the threshold, half-open after the timeout, closing on success, reopening on a failed probe, and constructor validation.

:::checklist
- Retries are jittered, capped, and only for idempotent operations.
- The breaker fails fast instead of queueing.
- I have a runbook entry for the open state.
:::
