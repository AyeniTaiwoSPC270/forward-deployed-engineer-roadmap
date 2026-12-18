import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import resilience  # noqa: E402


def test_backoff_doubles():
    assert resilience.backoff_delay(1, base=0.5, cap=10) == 0.5
    assert resilience.backoff_delay(2, base=0.5, cap=10) == 1.0
    assert resilience.backoff_delay(4, base=0.5, cap=10) == 4.0


def test_backoff_caps():
    assert resilience.backoff_delay(10, base=0.5, cap=10) == 10.0


def test_backoff_full_jitter_can_reach_zero():
    assert resilience.backoff_delay(1, base=1, cap=10, jitter=1, sample=1) == 0.0


def test_backoff_partial_jitter():
    assert resilience.backoff_delay(3, base=1, cap=10, jitter=0.5, sample=1) == 2.0


def test_backoff_rejects_attempt_zero():
    with pytest.raises(ValueError):
        resilience.backoff_delay(0)


def test_backoff_rejects_jitter_above_one():
    with pytest.raises(ValueError):
        resilience.backoff_delay(1, jitter=1.5)


def test_retryable_status():
    assert resilience.retryable(503) is True
    assert resilience.retryable(429) is True
    assert resilience.retryable(404) is False
    assert resilience.retryable(422) is False


def test_retryable_timeout():
    assert resilience.retryable(timed_out=True) is True


def test_retryable_none():
    assert resilience.retryable() is False


def test_breaker_opens_after_threshold():
    breaker = resilience.CircuitBreaker(failure_threshold=2)
    breaker.record_failure()
    assert breaker.state == "closed"
    breaker.record_failure()
    assert breaker.state == "open"
    assert breaker.allow() is False


def test_breaker_half_open_after_timeout():
    now = [100.0]
    breaker = resilience.CircuitBreaker(failure_threshold=1, reset_timeout=30, clock=lambda: now[0])
    breaker.record_failure()
    assert breaker.allow() is False
    now[0] += 31
    assert breaker.allow() is True
    assert breaker.state == "half_open"


def test_breaker_success_closes():
    breaker = resilience.CircuitBreaker(failure_threshold=1)
    breaker.record_failure()
    breaker.record_success()
    assert breaker.state == "closed"
    assert breaker.failures == 0
    assert breaker.allow() is True


def test_breaker_half_open_failure_reopens():
    now = [0.0]
    breaker = resilience.CircuitBreaker(failure_threshold=1, reset_timeout=10, clock=lambda: now[0])
    breaker.record_failure()
    now[0] += 11
    breaker.allow()
    breaker.record_failure()
    assert breaker.state == "open"
    assert breaker.allow() is False


def test_breaker_rejects_bad_threshold():
    with pytest.raises(ValueError):
        resilience.CircuitBreaker(failure_threshold=0)


def test_breaker_rejects_bad_timeout():
    with pytest.raises(ValueError):
        resilience.CircuitBreaker(reset_timeout=0)
