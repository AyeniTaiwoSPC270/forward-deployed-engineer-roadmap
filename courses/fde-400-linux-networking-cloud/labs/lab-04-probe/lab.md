# Lab 4 — Probes, failure stages and retry budgets

**3 hours · 33 hidden tests · pass 70**

Build `probe.py`: read a `curl -w` timing line, name the stage that failed, decide what is worth retrying, compute capped exponential backoff, and check an SLO from a list of samples.

## Interface

```python
def parse_curl_metrics(text) -> dict
def classify_failure(exit_code, http_code, metrics=None) -> str
def is_retryable(status) -> bool
def backoff_delay(attempt, base=0.5, cap=30.0, jitter=0.0) -> float
def retry_budget(deadline_s, delays) -> int
def summarise(samples, slow_ms=1000.0) -> dict
def slo_breached(samples, threshold_ms, allowed_ratio=0.05) -> bool
def worst_stage(results) -> str
```

## Rules

- `parse_curl_metrics` reads `key=value` pairs separated by spaces or newlines; a missing key, a missing value, a non-number or a negative number raises `ValueError`.
- `classify_failure` maps curl exit codes: 6 → `dns`, 7 → `connect`, 28 → `timeout`, 35 and 60 → `tls`, 52 → `empty-reply`. Exit 0 with a 2xx or 3xx is `ok`; exit 0 with a 4xx or 5xx is `http`; exit 0 with no status is `unknown`.
- `is_retryable` is true for 408, 425, 429, 500, 502, 503 and 504. `None` is not retryable: a connection that never produced a status is a different problem.
- `backoff_delay` is `min(cap, base * 2**(attempt-1)) * (1 + jitter)`, rounded to three places. Attempt 1 is the first retry.
- `retry_budget` counts how many delays fit inside the deadline, in order, without exceeding it.
- `summarise` returns `count`, `p50`, `p95` and the number of samples above `slow_ms`. Percentiles use the nearest-rank index on the sorted list.

## Why this lab exists

`Connection refused` and `timed out` are different bugs, and a retry without a timeout is how one slow dependency becomes an outage. This lab turns both sentences into code you can test.

## Tests check

Metric parsing including newlines and malformed input, every exit-code mapping, the 3xx case, the no-status case, retryable and non-retryable statuses, backoff growth, the cap, jitter, the attempt-1 boundary, budget arithmetic including an exact fit, percentiles, the slow count, the empty list, the SLO ratio boundary, and the most common failure stage.

:::checklist
- I can name the failing stage from a `curl -v` transcript.
- My retries have a cap, a jitter and a deadline.
- I know which statuses are worth retrying and which are not.
:::
