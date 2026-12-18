import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import resilience  # noqa: E402


def bucket(rate=2.0, capacity=4.0, now=0.0):
    return resilience.TokenBucket(rate, capacity, now)


def breaker(threshold=3, cooldown=30):
    return resilience.CircuitBreaker(threshold, cooldown)


def test_bucket_starts_full():
    assert bucket().available(0) == 4.0


def test_bucket_allows_up_to_capacity():
    b = bucket()
    assert [b.allow(0) for _ in range(4)] == [True] * 4
    assert b.allow(0) is False


def test_bucket_refills():
    b = bucket(rate=2)
    for _ in range(4):
        b.allow(0)
    assert b.allow(2) is True


def test_bucket_caps_at_capacity():
    b = bucket(rate=100, capacity=4)
    assert b.available(1000) == 4.0


def test_bucket_needs_multiple_tokens():
    b = bucket(capacity=4)
    assert b.allow(0, tokens=3) is True
    assert b.available(0) == 1.0
    assert b.allow(0, tokens=2) is False


def test_bucket_rejects_backwards_time():
    b = bucket()
    b.allow(10)
    with pytest.raises(ValueError):
        b.available(9)


def test_bucket_rejects_bad_config():
    with pytest.raises(ValueError):
        resilience.TokenBucket(0, 1)
    with pytest.raises(ValueError):
        resilience.TokenBucket(1, 0)


def test_bucket_rejects_zero_tokens():
    with pytest.raises(ValueError):
        bucket().allow(0, tokens=0)


def test_breaker_starts_closed():
    assert breaker().state == "closed"
    assert breaker().allow(0) is True


def test_breaker_opens_after_threshold():
    b = breaker(threshold=3)
    b.record_failure(0)
    b.record_failure(1)
    assert b.state == "closed"
    b.record_failure(2)
    assert b.state == "open"
    assert b.allow(2) is False


def test_breaker_half_open_after_cooldown():
    b = breaker(threshold=2, cooldown=30)
    b.record_failure(0)
    b.record_failure(0)
    assert b.allow(29) is False
    assert b.allow(30) is True
    assert b.state == "half-open"


def test_breaker_success_closes():
    b = breaker(threshold=2, cooldown=10)
    b.record_failure(0)
    b.record_failure(0)
    b.allow(10)
    b.record_success()
    assert b.state == "closed"
    assert b._failures == 0


def test_breaker_half_open_failure_reopens():
    b = breaker(threshold=2, cooldown=10)
    b.record_failure(0)
    b.record_failure(0)
    b.allow(10)
    b.record_failure(10)
    assert b.state == "open"
    assert b.allow(19) is False
    assert b.allow(20) is True


def test_breaker_success_resets_failure_count():
    b = breaker(threshold=3)
    b.record_failure(0)
    b.record_failure(0)
    b.record_success()
    b.record_failure(0)
    b.record_failure(0)
    assert b.state == "closed"


def test_breaker_rejects_bad_threshold():
    with pytest.raises(ValueError):
        resilience.CircuitBreaker(0)
    with pytest.raises(ValueError):
        resilience.CircuitBreaker(True)


def test_breaker_rejects_bad_cooldown():
    with pytest.raises(ValueError):
        resilience.CircuitBreaker(1, 0)


def test_breaker_allows_when_closed():
    assert breaker().allow(1000) is True
