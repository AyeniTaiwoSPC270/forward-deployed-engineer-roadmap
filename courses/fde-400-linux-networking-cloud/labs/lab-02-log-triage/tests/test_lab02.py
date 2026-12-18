import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import logtriage  # noqa: E402

UTC = timezone.utc


def entry(ts, level, msg):
    return {"ts": ts, "level": level, "msg": msg}


def sample():
    base = datetime(2028, 1, 31, 2, 0, tzinfo=UTC)
    return [
        entry(base, "INFO", "started"),
        entry(base + timedelta(minutes=1), "ERROR", "db timeout"),
        entry(base + timedelta(minutes=2), "ERROR", "db timeout"),
        entry(base + timedelta(minutes=3), "INFO", "request ok"),
        entry(base + timedelta(minutes=70), "CRITICAL", "disk full"),
    ]


def test_parse_iso_line():
    result = logtriage.parse_line("2028-01-31T02:14:07Z ERROR payment declined")
    assert result["level"] == "ERROR"
    assert result["msg"] == "payment declined"
    assert result["ts"] == datetime(2028, 1, 31, 2, 14, 7, tzinfo=UTC)


def test_parse_iso_with_offset_is_utc():
    result = logtriage.parse_line("2028-01-31T04:14:07+02:00 INFO ok")
    assert result["ts"].hour == 2


def test_parse_syslog_line():
    result = logtriage.parse_line("Jan 31 02:14:07 web1 app[12]: ERROR boom")
    assert result["level"] == "ERROR"
    assert result["msg"] == "boom"


def test_parse_line_without_level_defaults_to_info():
    result = logtriage.parse_line("2028-01-31T02:14:07Z something happened")
    assert result["level"] == "INFO"
    assert result["msg"] == "something happened"


def test_parse_line_rejects_empty():
    with pytest.raises(ValueError):
        logtriage.parse_line("   ")


def test_parse_line_rejects_nonsense():
    with pytest.raises(ValueError):
        logtriage.parse_line("hello there")


def test_count_by_hour():
    counts = logtriage.count_by_hour(sample())
    assert counts["2028-01-31T02"] == 4
    assert counts["2028-01-31T03"] == 1
    assert list(counts) == sorted(counts)


def test_error_ratio():
    assert logtriage.error_ratio(sample()) == pytest.approx(0.6)


def test_error_ratio_empty():
    assert logtriage.error_ratio([]) == 0.0


def test_top_messages_orders_by_count_then_text():
    top = logtriage.top_messages(sample(), 2)
    assert top[0] == ("db timeout", 2)
    assert top[1][0] in ("started", "disk full")


def test_top_messages_rejects_zero():
    with pytest.raises(ValueError):
        logtriage.top_messages(sample(), 0)


def test_window_bounds_inclusive():
    start = datetime(2028, 1, 31, 2, 0, tzinfo=UTC)
    end = datetime(2028, 1, 31, 2, 2, tzinfo=UTC)
    assert len(logtriage.window(sample(), start, end)) == 3


def test_window_rejects_naive_datetimes():
    with pytest.raises(ValueError):
        logtriage.window(sample(), datetime(2028, 1, 31), datetime(2028, 2, 1))


def test_window_rejects_reversed_range():
    start = datetime(2028, 1, 31, 3, 0, tzinfo=UTC)
    end = datetime(2028, 1, 31, 2, 0, tzinfo=UTC)
    with pytest.raises(ValueError):
        logtriage.window(sample(), start, end)


def test_first_error_after():
    moment = datetime(2028, 1, 31, 2, 1, tzinfo=UTC)
    assert logtriage.first_error_after(sample(), moment)["msg"] == "db timeout"


def test_first_error_after_returns_none():
    moment = datetime(2028, 1, 31, 5, 0, tzinfo=UTC)
    assert logtriage.first_error_after(sample(), moment) is None


def test_busiest_minute():
    base = datetime(2028, 1, 31, 2, 0, tzinfo=UTC)
    rows = [
        entry(base, "INFO", "a"),
        entry(base + timedelta(seconds=10), "INFO", "b"),
        entry(base + timedelta(seconds=20), "ERROR", "c"),
        entry(base + timedelta(minutes=1), "INFO", "d"),
    ]
    minute, count = logtriage.busiest_minute(rows)
    assert count == 3
    assert minute == "2028-01-31T02:00"


def test_busiest_minute_empty():
    assert logtriage.busiest_minute([]) is None


def test_gap_before_incident_lookback():
    incident = datetime(2028, 1, 31, 2, 2, tzinfo=UTC)
    assert len(logtriage.gap_before_incident(sample(), incident, 2)) == 3


def test_gap_before_incident_rejects_bad_lookback():
    incident = datetime(2028, 1, 31, 2, 2, tzinfo=UTC)
    with pytest.raises(ValueError):
        logtriage.gap_before_incident(sample(), incident, 0)
