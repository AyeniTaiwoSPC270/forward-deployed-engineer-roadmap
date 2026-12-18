import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import retry  # noqa: E402


@pytest.mark.parametrize("status", [408, 429, 500, 502, 503, 504])
def test_retryable_statuses(status):
    assert retry.is_retryable(status) is True


@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 422])
def test_permanent_statuses(status):
    assert retry.is_retryable(status) is False


def test_timeout_is_retryable():
    assert retry.is_retryable(None) is True


def test_status_must_be_integer():
    with pytest.raises(ValueError):
        retry.is_retryable("500")


def test_status_range_checked():
    with pytest.raises(ValueError):
        retry.is_retryable(700)


def test_delay_is_bounded():
    for attempt in range(8):
        value = retry.delay(attempt, base=0.5, cap=30, seed=1)
        assert 0 <= value <= 30


def test_delay_grows_with_attempt_ceiling():
    small = retry.delay(0, base=1, cap=100, seed=2)
    large = retry.delay(5, base=1, cap=100, seed=2)
    assert large >= 0 and small <= 1


def test_delay_deterministic():
    assert retry.delay(3, seed=9) == retry.delay(3, seed=9)


def test_delay_rejects_negative_attempt():
    with pytest.raises(ValueError):
        retry.delay(-1)


def test_retry_after_parsed():
    assert retry.retry_after({"Retry-After": "12"}) == 12


def test_retry_after_case_insensitive():
    assert retry.retry_after({"retry-after": "5"}) == 5


def test_retry_after_absent():
    assert retry.retry_after({"X-Other": "1"}) is None
    assert retry.retry_after(None) is None


def test_retry_after_rejects_http_date():
    with pytest.raises(ValueError):
        retry.retry_after({"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"})


def test_plan_permanent():
    result = retry.plan(404, 1)
    assert result == {"retry": False, "delay": None, "reason": "permanent"}


def test_plan_retryable_uses_backoff():
    result = retry.plan(503, 2, seed=4)
    assert result["retry"] is True
    assert 0 <= result["delay"] <= 2.0


def test_plan_honours_retry_after():
    result = retry.plan(429, 1, {"Retry-After": "17"})
    assert result["retry"] is True
    assert result["delay"] == 17


def test_plan_exhausted():
    result = retry.plan(500, 5, max_attempts=5)
    assert result == {"retry": False, "delay": None, "reason": "exhausted"}


def test_plan_rejects_zero_attempt():
    with pytest.raises(ValueError):
        retry.plan(500, 0)


def test_plan_rejects_zero_max_attempts():
    with pytest.raises(ValueError):
        retry.plan(500, 1, max_attempts=0)
