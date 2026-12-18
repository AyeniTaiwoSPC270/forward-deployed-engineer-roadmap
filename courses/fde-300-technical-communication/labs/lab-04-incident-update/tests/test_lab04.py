import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import update  # noqa: E402

STATE = {
    "affected": "Checkout failing for ~30% of EU card payments",
    "start": "2027-07-01T14:05:00Z",
    "action": "Failing over to the secondary payment provider",
    "next_update": "2027-07-01T15:00:00Z",
    "severity": "sev1",
}


def test_duration_minutes():
    assert update.duration_minutes("2027-07-01T14:05:00Z", "2027-07-01T14:47:00Z") == 42


def test_duration_rejects_negative():
    with pytest.raises(ValueError):
        update.duration_minutes("2027-07-01T15:00:00Z", "2027-07-01T14:00:00Z")


def test_duration_accepts_offset():
    assert update.duration_minutes("2027-07-01T16:05:00+02:00", "2027-07-01T14:15:00Z") == 10


def test_bad_timestamp():
    with pytest.raises(ValueError):
        update.duration_minutes("yesterday", "2027-07-01T14:00:00Z")


def test_cadence():
    assert update.cadence_minutes("sev1") == 15
    assert update.cadence_minutes("sev2") == 30
    assert update.cadence_minutes("sev3") == 60


def test_cadence_rejects_unknown():
    with pytest.raises(ValueError):
        update.cadence_minutes("sev9")


def test_is_overdue_false():
    assert update.is_overdue(STATE, "2027-07-01T14:59:00Z") is False


def test_is_overdue_true():
    assert update.is_overdue(STATE, "2027-07-01T15:00:00Z") is True


def test_render_has_four_lines():
    text = update.render(STATE, "2027-07-01T14:47:00Z")
    assert len(text.splitlines()) == 4


def test_render_contains_impact_and_duration():
    text = update.render(STATE, "2027-07-01T14:47:00Z")
    assert "30% of EU card payments" in text
    assert "14:05 UTC (42 minutes)" in text


def test_render_next_update():
    text = update.render(STATE, "2027-07-01T14:47:00Z")
    assert "**Next update:** 15:00 UTC" in text


def test_render_marks_overdue():
    text = update.render(STATE, "2027-07-01T15:10:00Z")
    assert "15:00 UTC (overdue)" in text


def test_render_rejects_missing_field():
    broken = dict(STATE)
    del broken["action"]
    with pytest.raises(ValueError):
        update.render(broken, "2027-07-01T14:47:00Z")


def test_render_rejects_empty_field():
    broken = dict(STATE, action="  ")
    with pytest.raises(ValueError):
        update.render(broken, "2027-07-01T14:47:00Z")


def test_render_rejects_bad_severity():
    broken = dict(STATE, severity="critical")
    with pytest.raises(ValueError):
        update.render(broken, "2027-07-01T14:47:00Z")


def test_next_update_time_uses_cadence():
    assert update.next_update_time(STATE, "2027-07-01T14:47:00Z") == "2027-07-01T15:02:00Z"


def test_render_series():
    later = dict(STATE, action="No change; still failing over", next_update="2027-07-01T15:15:00Z")
    texts = update.render_series([STATE, later], "2027-07-01T15:05:00Z")
    assert len(texts) == 2
    assert "(overdue)" in texts[0]
    assert "(overdue)" not in texts[1]


def test_render_series_rejects_empty():
    with pytest.raises(ValueError):
        update.render_series([], "2027-07-01T15:05:00Z")
