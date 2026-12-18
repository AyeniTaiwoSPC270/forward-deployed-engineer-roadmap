"""probe.py — read a curl timing line, name the failing stage, and budget retries."""

from __future__ import annotations

_RETRYABLE_STATUS = (408, 425, 429, 500, 502, 503, 504)
_CURL_EXIT = {6: "dns", 7: "connect", 28: "timeout", 35: "tls", 52: "empty-reply", 60: "tls"}


def parse_curl_metrics(text: str) -> dict:
    """Parse 'connect=0.120 tls=0.310 first=0.500 total=0.620' into floats."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    text = text.strip().replace("\n", " ").replace("\r", " ")
    if not text:
        raise ValueError("text must be non-empty")
    metrics: dict[str, float] = {}
    for token in text.split():
        key, _, raw = token.partition("=")
        if not key or not raw:
            raise ValueError(f"malformed metric {token!r}")
        try:
            value = float(raw)
        except ValueError as error:
            raise ValueError(f"malformed metric {token!r}") from error
        if value < 0:
            raise ValueError(f"metric {key!r} must not be negative")
        metrics[key] = value
    return metrics


def classify_failure(exit_code: int, http_code, metrics=None) -> str:
    """Return one of: ok, dns, connect, tls, timeout, http, empty-reply, unknown."""
    if isinstance(exit_code, bool) or not isinstance(exit_code, int):
        raise ValueError("exit_code must be an integer")
    if exit_code in _CURL_EXIT:
        return _CURL_EXIT[exit_code]
    if exit_code != 0:
        return "unknown"
    if http_code is None:
        return "unknown"
    if isinstance(http_code, bool) or not isinstance(http_code, int):
        raise ValueError("http_code must be an integer or None")
    if 200 <= http_code < 400:
        return "ok"
    return "http"


def is_retryable(status) -> bool:
    """True for statuses that are worth retrying; no status at all is not."""
    if status is None:
        return False
    if isinstance(status, bool) or not isinstance(status, int):
        raise ValueError("status must be an integer or None")
    return status in _RETRYABLE_STATUS


def backoff_delay(attempt: int, base: float = 0.5, cap: float = 30.0, jitter: float = 0.0) -> float:
    if isinstance(attempt, bool) or not isinstance(attempt, int) or attempt < 1:
        raise ValueError("attempt must be an integer of at least 1")
    for value, name in ((base, "base"), (cap, "cap"), (jitter, "jitter")):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError(f"{name} must be a non-negative number")
    if cap <= 0:
        raise ValueError("cap must be positive")
    raw = min(float(cap), float(base) * (2 ** (attempt - 1)))
    return round(raw * (1 + float(jitter)), 3)


def retry_budget(deadline_s: float, delays) -> int:
    """How many delays fit inside the deadline, in order."""
    if isinstance(deadline_s, bool) or not isinstance(deadline_s, (int, float)) or deadline_s < 0:
        raise ValueError("deadline_s must be a non-negative number")
    total = 0.0
    count = 0
    for delay in delays:
        if not isinstance(delay, (int, float)) or isinstance(delay, bool) or delay < 0:
            raise ValueError("delays must be non-negative numbers")
        if total + delay > deadline_s:
            break
        total += delay
        count += 1
    return count


def summarise(samples, slow_ms: float = 1000.0) -> dict:
    """Counts and percentiles from a list of millisecond samples."""
    values = []
    for sample in samples:
        if isinstance(sample, bool) or not isinstance(sample, (int, float)) or sample < 0:
            raise ValueError("samples must be non-negative numbers")
        values.append(float(sample))
    if not values:
        return {"count": 0, "p50": None, "p95": None, "slow": 0}
    ordered = sorted(values)

    def percentile(p: float) -> float:
        index = min(len(ordered) - 1, max(0, int(round((p / 100.0) * (len(ordered) - 1)))))
        return round(ordered[index], 2)

    return {
        "count": len(ordered),
        "p50": percentile(50),
        "p95": percentile(95),
        "slow": sum(1 for value in ordered if value > slow_ms),
    }


def slo_breached(samples, threshold_ms: float, allowed_ratio: float = 0.05) -> bool:
    if isinstance(threshold_ms, bool) or not isinstance(threshold_ms, (int, float)) or threshold_ms <= 0:
        raise ValueError("threshold_ms must be a positive number")
    if not 0 <= allowed_ratio < 1:
        raise ValueError("allowed_ratio must be in [0, 1)")
    values = list(samples)
    if not values:
        return False
    slow = sum(1 for value in values if value > threshold_ms)
    return (slow / len(values)) > allowed_ratio


def worst_stage(results) -> str:
    """Given [(exit_code, http_code)], name the most common failure stage."""
    counts: dict[str, int] = {}
    for exit_code, http_code in results:
        stage = classify_failure(exit_code, http_code)
        counts[stage] = counts.get(stage, 0) + 1
    if not counts:
        return "unknown"
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[0][0]
