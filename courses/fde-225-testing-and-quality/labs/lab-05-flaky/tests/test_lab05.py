"""Hidden tests for FDE-225 Lab 5 — flaky.py."""

import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "submission"))

import flaky  # noqa: E402


def today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def days_from_today(n: int) -> str:
    return (date.fromisoformat(today()) + timedelta(days=n)).isoformat()


def test_repeat_all_passing():
    assert flaky.repeat(lambda: None, 5) == {
        "runs": 5, "failures": 0, "flaky": False, "first_error": None,
    }


def test_repeat_always_failing_is_not_flaky():
    def boom():
        raise RuntimeError("nope")

    result = flaky.repeat(boom, 3)
    assert result["failures"] == 3
    assert result["flaky"] is False


def test_repeat_sometimes_failing_is_flaky_and_keeps_first_error():
    calls = {"n": 0}

    def sometimes():
        calls["n"] += 1
        if calls["n"] == 2:
            raise TimeoutError("slow")

    result = flaky.repeat(sometimes, 4)
    assert result["failures"] == 1
    assert result["flaky"] is True
    assert result["first_error"] == "TimeoutError: slow"


def test_repeat_counts_each_failure_not_just_the_first():
    def boom():
        raise ValueError("x")

    assert flaky.repeat(boom, 4)["failures"] == 4


def test_repeat_requires_positive_n():
    with pytest.raises(ValueError, match="n must be >= 1"):
        flaky.repeat(lambda: None, 0)


def test_repeat_does_not_catch_base_exceptions():
    with pytest.raises(KeyboardInterrupt):
        flaky.repeat(lambda: (_ for _ in ()).throw(KeyboardInterrupt()), 1)


@pytest.mark.parametrize("text,category", [
    ("ConnectionError: refused", "network"),
    ("HTTP 429 Too Many Requests", "network"),
    ("socket.gaierror: dns failure", "network"),
    ("MemoryError while building report", "resource"),
    ("OSError: Too many open files", "resource"),
    ("thread finished after assertion", "async"),
    ("race between workers", "async"),
    ("expires at midnight UTC", "time"),
    ("freeze_time did not apply", "time"),
    ("flake from uuid4 key", "random"),
    ("PYTHONHASHSEED differs", "random"),
    ("passes in isolation", "order"),
    ("polluted by previous test", "order"),
    ("something entirely different", "unknown"),
])
def test_classify_taxonomy(text, category):
    assert flaky.classify(text) == category


def test_classify_is_case_insensitive():
    assert flaky.classify("CONNECTIONERROR") == "network"


def test_classify_precedence_network_beats_time():
    assert flaky.classify("Timeout at midnight") == "network"


def test_classify_order_matches_word_not_substring():
    assert flaky.classify("the border colour changed") == "unknown"
    assert flaky.classify("reorder the list") == "unknown"
    assert flaky.classify("fails when run out of order") == "order"


def test_classify_empty_and_non_string():
    assert flaky.classify("") == "unknown"
    assert flaky.classify(None) == "unknown"


def test_quarantine_add_and_release():
    q = flaky.Quarantine()
    q.add("test_a", "slow", "FDE-1")
    assert q.release("test_a") is True
    assert q.release("test_a") is False


def test_quarantine_rejects_duplicates_and_bad_fields():
    q = flaky.Quarantine()
    q.add("test_a", "slow", "FDE-1")
    with pytest.raises(ValueError, match="duplicate test: 'test_a'"):
        q.add("test_a", "slow", "FDE-1")
    with pytest.raises(ValueError, match="days must be >= 1"):
        q.add("test_b", "slow", "FDE-1", days=0)
    with pytest.raises(ValueError, match="empty reason"):
        q.add("test_c", "", "FDE-1")
    with pytest.raises(ValueError, match="empty ticket"):
        q.add("test_d", "slow", "")


def test_quarantine_expiry_boundary_and_sorting():
    q = flaky.Quarantine()
    q.add("test_b", "slow", "FDE-2", days=3)
    q.add("test_a", "slow", "FDE-1", days=3)
    assert q.expired(days_from_today(2)) == []
    assert q.expired(days_from_today(3)) == ["test_a", "test_b"]
    assert q.expired(days_from_today(10)) == ["test_a", "test_b"]


def test_quarantine_rejects_malformed_today():
    q = flaky.Quarantine()
    q.add("test_a", "slow", "FDE-1")
    with pytest.raises(ValueError, match="invalid today"):
        q.expired("17/03/2027")


def test_quarantine_summary_counts_active_and_expired():
    q = flaky.Quarantine()
    q.add("test_a", "slow", "FDE-1", days=1)
    q.add("test_b", "slow", "FDE-2", days=30)
    assert q.summary(today()) == {"total": 2, "active": 2, "expired": 0}
    assert q.summary(days_from_today(1)) == {"total": 2, "active": 1, "expired": 1}
