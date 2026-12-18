import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import retention  # noqa: E402

UTC = timezone.utc


def test_growth_per_day():
    assert retention.growth_per_day(1000, 1600, 3) == 200.0


def test_growth_rejects_decrease():
    with pytest.raises(ValueError):
        retention.growth_per_day(1600, 1000, 3)


def test_growth_rejects_zero_days():
    with pytest.raises(ValueError):
        retention.growth_per_day(1000, 1600, 0)


def test_days_until_full():
    assert retention.days_until_full(60, 100, 4) == 10.0


def test_days_until_full_already_full():
    assert retention.days_until_full(100, 100, 4) == 0.0


def test_days_until_full_no_growth():
    assert retention.days_until_full(60, 100, 0) is None


def test_days_until_full_rejects_zero_total():
    with pytest.raises(ValueError):
        retention.days_until_full(0, 0, 1)


def test_project_bytes():
    assert retention.project_bytes(1000, 200, 5) == 2000


def test_project_bytes_rejects_negative_days():
    with pytest.raises(ValueError):
        retention.project_bytes(1000, 200, -1)


def test_full_date():
    assert retention.full_date(60, 100, 4, date(2028, 1, 1)) == date(2028, 1, 11)


def test_full_date_never():
    assert retention.full_date(60, 100, 0, date(2028, 1, 1)) is None


def test_full_date_rejects_datetime():
    with pytest.raises(ValueError):
        retention.full_date(60, 100, 4, datetime(2028, 1, 1))


def test_rotated_size():
    assert retention.rotated_size(1000, 14, 0.1) == 1400


def test_rotated_size_uncompressed():
    assert retention.rotated_size(1000, 7, 1.0) == 7000


def test_rotated_size_rejects_bad_ratio():
    with pytest.raises(ValueError):
        retention.rotated_size(1000, 7, 1.5)


def test_rpo_minutes():
    assert retention.rpo_minutes(15, 5) == 20


def test_rpo_minutes_default_lag():
    assert retention.rpo_minutes(60) == 60


def test_rpo_rejects_zero_interval():
    with pytest.raises(ValueError):
        retention.rpo_minutes(0)


def test_chain_ok():
    assert retention.chain_problems(3, [2, 1], 7) == []


def test_chain_full_too_old():
    problems = retention.chain_problems(10, [9, 8], 7)
    assert any("too" in problem or "limit" in problem for problem in problems)


def test_chain_out_of_order():
    problems = retention.chain_problems(3, [1, 2], 7)
    assert any("older than" in problem for problem in problems)


def test_chain_without_incrementals():
    assert retention.chain_problems(1, [], 7) == ["no incrementals: the chain is a single full backup"]


def test_restore_chain_picks_last_full():
    backups = [
        {"id": "f1", "ts": datetime(2028, 1, 1, tzinfo=UTC), "kind": "full"},
        {"id": "i1", "ts": datetime(2028, 1, 2, tzinfo=UTC), "kind": "incremental"},
        {"id": "f2", "ts": datetime(2028, 1, 3, tzinfo=UTC), "kind": "full"},
        {"id": "i2", "ts": datetime(2028, 1, 4, tzinfo=UTC), "kind": "incremental"},
        {"id": "i3", "ts": datetime(2028, 1, 5, tzinfo=UTC), "kind": "incremental"},
    ]
    target = datetime(2028, 1, 4, 12, tzinfo=UTC)
    assert retention.restore_chain(backups, target) == ["f2", "i2"]


def test_restore_chain_accepts_iso_strings():
    backups = [
        {"id": "f1", "ts": "2028-01-01T00:00:00Z", "kind": "full"},
        {"id": "i1", "ts": "2028-01-02T00:00:00Z", "kind": "incremental"},
    ]
    assert retention.restore_chain(backups, datetime(2028, 1, 3, tzinfo=UTC)) == ["f1", "i1"]


def test_restore_chain_rejects_naive_target():
    with pytest.raises(ValueError):
        retention.restore_chain([], datetime(2028, 1, 1))


def test_restore_chain_without_full():
    backups = [{"id": "i1", "ts": datetime(2028, 1, 2, tzinfo=UTC), "kind": "incremental"}]
    with pytest.raises(ValueError):
        retention.restore_chain(backups, datetime(2028, 1, 3, tzinfo=UTC))


def test_restore_chain_nothing_before_target():
    backups = [{"id": "f1", "ts": datetime(2028, 1, 5, tzinfo=UTC), "kind": "full"}]
    with pytest.raises(ValueError):
        retention.restore_chain(backups, datetime(2028, 1, 1, tzinfo=UTC))


def test_restore_chain_rejects_bad_kind():
    backups = [{"id": "x", "ts": datetime(2028, 1, 1, tzinfo=UTC), "kind": "snapshot"}]
    with pytest.raises(ValueError):
        retention.restore_chain(backups, datetime(2028, 1, 2, tzinfo=UTC))
