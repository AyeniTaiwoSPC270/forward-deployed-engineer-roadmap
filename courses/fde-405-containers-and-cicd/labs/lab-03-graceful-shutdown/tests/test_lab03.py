import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import shutdown  # noqa: E402


def test_parse_events_sorts_by_time():
    text = "2.0 exit\n0.0 SIGTERM\n1.0 drain\n"
    events = shutdown.parse_events(text)
    assert [name for _, name in events] == ["SIGTERM", "drain", "exit"]


def test_parse_events_skips_comments():
    assert len(shutdown.parse_events("# note\n0.5 SIGTERM\n")) == 1


def test_parse_events_rejects_three_fields():
    with pytest.raises(ValueError):
        shutdown.parse_events("0.5 SIGTERM now\n")


def test_parse_events_rejects_bad_time():
    with pytest.raises(ValueError):
        shutdown.parse_events("soon SIGTERM\n")


def test_parse_events_rejects_negative_time():
    with pytest.raises(ValueError):
        shutdown.parse_events("-1.0 SIGTERM\n")


def test_exit_code_for_sigkill():
    assert shutdown.exit_code("SIGKILL") == 137


def test_exit_code_for_sigterm():
    assert shutdown.exit_code("SIGTERM") == 143


def test_exit_code_rejects_unknown():
    with pytest.raises(ValueError):
        shutdown.exit_code("SIGSTOPPLEASE")


def test_drain_seconds_counts_from_sigterm():
    events = [(0.0, "SIGTERM"), (1.0, "drain"), (3.5, "exit")]
    assert shutdown.drain_seconds(events) == 3.5


def test_drain_seconds_none_without_exit():
    assert shutdown.drain_seconds([(0.0, "SIGTERM")]) is None


def test_drain_seconds_none_without_sigterm():
    assert shutdown.drain_seconds([(0.0, "exit")]) is None


def test_verdict_drained_inside_grace():
    events = [(0.0, "SIGTERM"), (0.1, "not-ready"), (2.0, "exit")]
    assert shutdown.verdict(events, 10) == "drained"


def test_verdict_late_when_drain_exceeds_grace():
    events = [(0.0, "SIGTERM"), (0.1, "drain"), (15.0, "exit")]
    assert shutdown.verdict(events, 10) == "late"


def test_verdict_ignored_without_handler():
    events = [(0.0, "SIGTERM"), (10.0, "SIGKILL")]
    assert shutdown.verdict(events, 10) == "ignored"


def test_verdict_killed_when_handler_was_too_slow():
    events = [(0.0, "SIGTERM"), (0.1, "drain"), (10.0, "SIGKILL")]
    assert shutdown.verdict(events, 10) == "killed"


def test_verdict_no_signal():
    assert shutdown.verdict([(0.0, "exit")], 10) == "no-signal"


def test_verdict_rejects_zero_grace():
    with pytest.raises(ValueError):
        shutdown.verdict([(0.0, "SIGTERM")], 0)


def test_lost_requests_counts_the_gap():
    assert shutdown.lost_requests(20, 17) == 3


def test_lost_requests_never_negative():
    assert shutdown.lost_requests(5, 9) == 0


def test_lost_requests_rejects_negative():
    with pytest.raises(ValueError):
        shutdown.lost_requests(-1, 0)


def test_sequence_is_clean_when_ordered():
    assert shutdown.sequence_problems(["SIGTERM", "not-ready", "drain", "exit"]) == []


def test_sequence_flags_missing_sigterm():
    problems = shutdown.sequence_problems(["drain", "exit"])
    assert any("no SIGTERM" in problem for problem in problems)


def test_sequence_flags_exit_without_drain():
    problems = shutdown.sequence_problems(["SIGTERM", "not-ready", "exit"])
    assert any("without draining" in problem for problem in problems)


def test_sequence_flags_listener_closed_early():
    problems = shutdown.sequence_problems(["SIGTERM", "listener-close", "drain", "exit"])
    assert any("listener closed before" in problem for problem in problems)


def test_sequence_rejects_unknown_step():
    with pytest.raises(ValueError):
        shutdown.sequence_problems(["SIGTERM", "panic"])


def test_report_numbers():
    events = [(0.0, "SIGTERM"), (0.2, "drain"), (4.0, "exit")]
    report = shutdown.report(events, 30, 40, 38)
    assert report["verdict"] == "drained"
    assert report["lost"] == 2
    assert report["drain_seconds"] == 4.0
    assert report["exit_code"] == 0


def test_report_exit_code_for_killed():
    events = [(0.0, "SIGTERM"), (0.1, "drain"), (30.0, "SIGKILL")]
    assert shutdown.report(events, 30, 10, 2)["exit_code"] == 137
