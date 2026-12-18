"""retention.py — growth, rotation, RPO and the backup chain."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone


def _number(value, name: str, *, allow_zero: bool = True) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError(f"{name} must be {'non-negative' if allow_zero else 'positive'}")
    return float(value)


def growth_per_day(used_before: int, used_after: int, days: int) -> float:
    _number(used_before, "used_before")
    _number(used_after, "used_after")
    if isinstance(days, bool) or not isinstance(days, int) or days <= 0:
        raise ValueError("days must be a positive integer")
    if used_after < used_before:
        raise ValueError("usage decreased; growth is not positive")
    return round((used_after - used_before) / days, 2)


def days_until_full(used: float, total: float, growth_per_day_value: float):
    _number(used, "used")
    _number(total, "total", allow_zero=False)
    _number(growth_per_day_value, "growth_per_day")
    if used >= total:
        return 0.0
    if growth_per_day_value == 0:
        return None
    return round((total - used) / growth_per_day_value, 2)


def project_bytes(used: float, growth: float, days: int) -> int:
    _number(used, "used")
    _number(growth, "growth")
    if isinstance(days, bool) or not isinstance(days, int) or days < 0:
        raise ValueError("days must be a non-negative integer")
    return int(used + growth * days)


def full_date(used: float, total: float, growth: float, start: date):
    if not isinstance(start, date) or isinstance(start, datetime):
        raise ValueError("start must be a date")
    remaining = days_until_full(used, total, growth)
    if remaining is None:
        return None
    return start + timedelta(days=int(round(remaining)))


def rotated_size(file_bytes_per_day: int, days: int, compress_ratio: float = 0.1) -> int:
    _number(file_bytes_per_day, "file_bytes_per_day")
    if isinstance(days, bool) or not isinstance(days, int) or days <= 0:
        raise ValueError("days must be a positive integer")
    if not 0 <= compress_ratio <= 1:
        raise ValueError("compress_ratio must be in [0, 1]")
    return int(file_bytes_per_day * days * compress_ratio)


def rpo_minutes(interval_minutes: int, max_lag_minutes: int = 0) -> int:
    if isinstance(interval_minutes, bool) or not isinstance(interval_minutes, int) or interval_minutes <= 0:
        raise ValueError("interval_minutes must be a positive integer")
    if isinstance(max_lag_minutes, bool) or not isinstance(max_lag_minutes, int) or max_lag_minutes < 0:
        raise ValueError("max_lag_minutes must be a non-negative integer")
    return interval_minutes + max_lag_minutes


def chain_problems(full_age_days: int, incrementals, max_chain_days: int) -> list:
    if isinstance(full_age_days, bool) or not isinstance(full_age_days, int) or full_age_days < 0:
        raise ValueError("full_age_days must be a non-negative integer")
    if isinstance(max_chain_days, bool) or not isinstance(max_chain_days, int) or max_chain_days <= 0:
        raise ValueError("max_chain_days must be a positive integer")
    problems = []
    if full_age_days > max_chain_days:
        problems.append(f"full backup is {full_age_days} days old, limit is {max_chain_days}")
    previous = full_age_days
    for index, age in enumerate(incrementals, start=1):
        if isinstance(age, bool) or not isinstance(age, int) or age < 0:
            raise ValueError("incremental ages must be non-negative integers")
        if age > previous:
            problems.append(f"incremental {index} is older than the backup before it")
        previous = age
    if not incrementals:
        problems.append("no incrementals: the chain is a single full backup")
    return problems


def restore_chain(backups, target: datetime) -> list:
    """Return the ids needed to restore to `target`, oldest first."""
    if not isinstance(target, datetime) or target.tzinfo is None:
        raise ValueError("target must be a timezone aware datetime")
    if not isinstance(backups, (list, tuple)):
        raise ValueError("backups must be a list")
    parsed = []
    for backup in backups:
        if not isinstance(backup, dict) or "id" not in backup or "ts" not in backup or "kind" not in backup:
            raise ValueError("each backup needs id, ts and kind")
        moment = backup["ts"]
        if isinstance(moment, str):
            moment = datetime.fromisoformat(moment.replace("Z", "+00:00"))
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise ValueError("backup ts must be a timezone aware datetime or ISO string")
        if backup["kind"] not in ("full", "incremental"):
            raise ValueError("kind must be 'full' or 'incremental'")
        parsed.append({"id": backup["id"], "ts": moment.astimezone(timezone.utc), "kind": backup["kind"]})
    parsed.sort(key=lambda item: item["ts"])
    usable = [item for item in parsed if item["ts"] <= target.astimezone(timezone.utc)]
    if not usable:
        raise ValueError("no backup exists before the target time")
    last_full = None
    for index, item in enumerate(usable):
        if item["kind"] == "full":
            last_full = index
    if last_full is None:
        raise ValueError("no full backup before the target time")
    return [item["id"] for item in usable[last_full:]]
