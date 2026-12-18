import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import timeline  # noqa: E402

UTC = timezone.utc


def events():
    return [
        {"ts": "2028-01-31T02:14:07Z", "kind": "error", "text": "db timeout", "source": "app"},
        {"ts": "2028-01-31T02:11:50Z", "kind": "change", "text": "deploy v1.42", "source": "ci"},
        {"ts": "2028-01-31T02:15:00Z", "kind": "alert", "text": "5xx above 1%", "source": "monitor"},
    ]


def test_normalise_utc():
    assert timeline.normalise("2028-01-31T04:14:07+02:00") == "2028-01-31T02:14:07Z"


def test_normalise_accepts_datetime():
    assert timeline.normalise(datetime(2028, 1, 31, 2, 14, 7, tzinfo=UTC)) == "2028-01-31T02:14:07Z"


def test_normalise_rejects_naive_datetime():
    with pytest.raises(ValueError):
        timeline.normalise(datetime(2028, 1, 31, 2, 14, 7))


def test_normalise_rejects_nonsense():
    with pytest.raises(ValueError):
        timeline.normalise("yesterday")


def test_duration_seconds():
    assert timeline.duration("2028-01-31T02:11:50Z", "2028-01-31T02:14:07Z") == 137


def test_duration_rejects_reverse():
    with pytest.raises(ValueError):
        timeline.duration("2028-01-31T02:15:00Z", "2028-01-31T02:14:00Z")


def test_merge_is_ordered():
    merged = timeline.merge(events())
    assert [item["kind"] for item in merged] == ["change", "error", "alert"]


def test_merge_normalises_timestamps():
    merged = timeline.merge(events())
    assert merged[0]["ts"] == "2028-01-31T02:11:50Z"


def test_merge_rejects_non_list():
    with pytest.raises(ValueError):
        timeline.merge("nope")


def test_merge_rejects_missing_kind():
    with pytest.raises(ValueError):
        timeline.merge([{"ts": "2028-01-31T02:14:07Z"}])


def test_gaps_finds_the_silence():
    rows = [
        {"ts": "2028-01-31T02:00:00Z", "kind": "log"},
        {"ts": "2028-01-31T02:05:00Z", "kind": "log"},
    ]
    found = timeline.gaps(rows, 120)
    assert found == [{"before": "2028-01-31T02:00:00Z", "after": "2028-01-31T02:05:00Z", "seconds": 300}]


def test_gaps_ignores_small_intervals():
    rows = [
        {"ts": "2028-01-31T02:00:00Z", "kind": "log"},
        {"ts": "2028-01-31T02:00:30Z", "kind": "log"},
    ]
    assert timeline.gaps(rows, 120) == []


def test_gaps_rejects_bad_threshold():
    with pytest.raises(ValueError):
        timeline.gaps(events(), 0)


def test_changes_before_finds_the_deploy():
    found = timeline.changes_before(events(), "2028-01-31T02:14:07Z", 600)
    assert [item["text"] for item in found] == ["deploy v1.42"]


def test_changes_before_excludes_later_changes():
    rows = events() + [{"ts": "2028-01-31T02:20:00Z", "kind": "change", "text": "later"}]
    assert len(timeline.changes_before(rows, "2028-01-31T02:14:07Z", 600)) == 1


def test_changes_before_respects_lookback():
    assert timeline.changes_before(events(), "2028-01-31T02:14:07Z", 60) == []


def test_changes_before_rejects_bad_lookback():
    with pytest.raises(ValueError):
        timeline.changes_before(events(), "2028-01-31T02:14:07Z", 0)


def test_summarise_counts_by_kind():
    result = timeline.summarise(events())
    assert result["count"] == 3
    assert result["by_kind"] == {"alert": 1, "change": 1, "error": 1}


def test_summarise_first_and_last():
    result = timeline.summarise(events())
    assert result["first"] == "2028-01-31T02:11:50Z"
    assert result["last"] == "2028-01-31T02:15:00Z"


def test_summarise_empty():
    assert timeline.summarise([]) == {"count": 0, "first": None, "last": None, "by_kind": {}}


def test_first_after_with_kind():
    result = timeline.first_after(events(), "2028-01-31T02:12:00Z", "error")
    assert result["text"] == "db timeout"


def test_first_after_returns_none():
    assert timeline.first_after(events(), "2028-01-31T03:00:00Z") is None


def test_first_after_accepts_datetime():
    moment = datetime(2028, 1, 31, 2, 11, tzinfo=UTC) + timedelta(seconds=10)
    assert timeline.first_after(events(), moment)["kind"] == "change"
