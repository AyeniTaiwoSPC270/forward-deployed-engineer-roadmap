# Lab 4 — Retry policy

**3 hours · 29 hidden tests · pass 70**

Build `retry.py`: status classification, `Retry-After` parsing, jittered exponential backoff, and a plan that combines them under a max-attempt cap.

## Interface

```python
def is_retryable(status) -> bool
def retry_after(headers) -> int | None
def delay(attempt, base=0.5, cap=30.0, seed=0) -> float
def plan(status, attempt, headers=None, max_attempts=5, base=0.5, cap=30.0, seed=0) -> dict
```

## Rules

- Retryable: 408, 425, 429, 500, 502, 503, 504, and `None` (timeout). 4xx client errors are permanent. Invalid status raises.
- `retry_after` is case-insensitive, integer seconds only, non-negative; absent → `None`; HTTP-date → `ValueError`.
- `delay` is full jitter: `uniform(0, min(cap, base * 2**attempt))`, seeded per attempt for determinism.
- `plan` returns `{"retry", "delay", "reason"}` with reasons `permanent`, `exhausted`, `retryable`. `Retry-After` overrides the computed delay. Attempts start at 1.

## Tests check

Every retryable and permanent status, timeout, type/range errors, delay bounds and determinism, header parsing, permanent/exhausted plans, `Retry-After` override, and argument validation.

:::checklist
- I never retry a 400 or a 401.
- I know a timeout is ambiguous and needs an idempotency key.
- My cap and max attempts are finite.
:::
