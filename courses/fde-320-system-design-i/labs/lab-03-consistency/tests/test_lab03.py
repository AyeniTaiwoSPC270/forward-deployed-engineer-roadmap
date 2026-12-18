import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import consistency  # noqa: E402


def test_tier_balance_is_strong():
    assert consistency.tier_for("balance") == "strong"


def test_tier_feed_is_eventual():
    assert consistency.tier_for("feed") == "eventual"


def test_tier_profile():
    assert consistency.tier_for("profile") == "read_your_writes"


def test_tier_unknown():
    with pytest.raises(ValueError):
        consistency.tier_for("vibes")


def test_read_ok_eventual_within_window():
    assert consistency.read_ok(800, 1000) is True


def test_read_ok_eventual_outside_window():
    assert consistency.read_ok(1200, 1000) is False


def test_read_ok_strong_requires_zero():
    assert consistency.read_ok(0, 1000, "strong") is True
    assert consistency.read_ok(1, 1000, "strong") is False


def test_read_ok_read_your_writes():
    assert consistency.read_ok(500, 1000, "read_your_writes") is True


def test_read_ok_rejects_negative():
    with pytest.raises(ValueError):
        consistency.read_ok(-1, 1000)


def test_read_ok_rejects_unknown_requirement():
    with pytest.raises(ValueError):
        consistency.read_ok(0, 1000, "eventually")


def test_monotonic_never_goes_back():
    assert consistency.monotonic_read(7, 5) == 7


def test_monotonic_advances():
    assert consistency.monotonic_read(5, 9) == 9


def test_monotonic_rejects_bool():
    with pytest.raises(ValueError):
        consistency.monotonic_read(True, 1)


def test_choose_replica_prefers_freshest():
    replicas = [
        {"name": "a", "lag_ms": 200, "healthy": True},
        {"name": "b", "lag_ms": 50, "healthy": True},
    ]
    assert consistency.choose_replica(replicas, 1000)["name"] == "b"


def test_choose_replica_skips_unhealthy():
    replicas = [
        {"name": "a", "lag_ms": 10, "healthy": False},
        {"name": "b", "lag_ms": 900, "healthy": True},
    ]
    assert consistency.choose_replica(replicas, 1000)["name"] == "b"


def test_choose_replica_none_when_no_match():
    replicas = [{"name": "a", "lag_ms": 5000, "healthy": True}]
    assert consistency.choose_replica(replicas, 1000) is None


def test_choose_replica_strong_requires_primary():
    replicas = [
        {"name": "primary", "lag_ms": 0, "healthy": True},
        {"name": "replica", "lag_ms": 0, "healthy": True},
    ]
    chosen = consistency.choose_replica(replicas, 1000, "strong")
    assert chosen["lag_ms"] == 0


def test_choose_replica_rejects_non_list():
    with pytest.raises(ValueError):
        consistency.choose_replica({"a": 1}, 1000)
