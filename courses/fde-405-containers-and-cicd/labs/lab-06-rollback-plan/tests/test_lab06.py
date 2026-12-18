import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import rollback  # noqa: E402


def history():
    return rollback.parse_deployments(
        "2028-02-01T09:00Z,sha256:aaa,pass,none\n"
        "2028-02-02T09:00Z,sha256:bbb,pass,additive\n"
        "2028-02-03T09:00Z,sha256:ccc,fail,additive\n"
    )


def test_parse_deployments_reads_fields():
    entries = history()
    assert len(entries) == 3
    assert entries[0]["digest"] == "sha256:aaa"
    assert entries[0]["verified"] is True
    assert entries[2]["verified"] is False


def test_parse_deployments_skips_comments():
    assert len(rollback.parse_deployments("# note\n2028-02-01T09:00Z,sha256:aaa,pass,none\n")) == 1


def test_parse_deployments_rejects_field_count():
    with pytest.raises(ValueError):
        rollback.parse_deployments("2028-02-01T09:00Z,sha256:aaa,pass\n")


def test_parse_deployments_rejects_bad_verification():
    with pytest.raises(ValueError):
        rollback.parse_deployments("2028-02-01T09:00Z,sha256:aaa,maybe,none\n")


def test_parse_deployments_rejects_bad_migration():
    with pytest.raises(ValueError):
        rollback.parse_deployments("2028-02-01T09:00Z,sha256:aaa,pass,dropped_table\n")


def test_parse_deployments_rejects_missing_digest():
    with pytest.raises(ValueError):
        rollback.parse_deployments("2028-02-01T09:00Z,,pass,none\n")


def test_current_is_the_last_entry():
    assert rollback.current(history())["digest"] == "sha256:ccc"


def test_current_of_empty_history():
    assert rollback.current([]) is None


def test_previous_digest():
    assert rollback.previous_digest(history(), "sha256:bbb") == "sha256:aaa"


def test_previous_digest_none_for_first():
    assert rollback.previous_digest(history(), "sha256:aaa") is None


def test_previous_digest_unknown_target():
    assert rollback.previous_digest(history(), "sha256:zzz") is None


def test_last_verified_skips_failed():
    assert rollback.last_verified(history())["digest"] == "sha256:bbb"


def test_last_verified_none_when_all_failed():
    entries = rollback.parse_deployments("2028-02-01T09:00Z,sha256:aaa,fail,none\n")
    assert rollback.last_verified(entries) is None


def test_rollback_safe_without_destructive_migration():
    safe, reason = rollback.rollback_safe(history(), "sha256:bbb")
    assert safe is True
    assert "no destructive" in reason


def test_rollback_unsafe_after_destructive_migration():
    entries = rollback.parse_deployments(
        "2028-02-01T09:00Z,sha256:aaa,pass,none\n"
        "2028-02-02T09:00Z,sha256:bbb,pass,destructive\n"
    )
    safe, reason = rollback.rollback_safe(entries, "sha256:aaa")
    assert safe is False
    assert "destructive" in reason


def test_rollback_unsafe_for_unknown_digest():
    safe, reason = rollback.rollback_safe(history(), "sha256:zzz")
    assert safe is False
    assert "not in the deployment history" in reason


def test_decide_rolls_back_when_previous_is_known_good():
    facts = dict(previous_known_good=True, previous_has_same_bug=False,
                 rollback_seconds=90, fix_seconds=1200)
    assert rollback.decide(facts) == "rollback"


def test_decide_fixes_forward_without_known_good():
    facts = dict(previous_known_good=False, previous_has_same_bug=False,
                 rollback_seconds=90, fix_seconds=60)
    assert rollback.decide(facts) == "fix_forward"


def test_decide_fixes_forward_after_destructive_migration():
    facts = dict(previous_known_good=True, previous_has_same_bug=False,
                 rollback_seconds=90, fix_seconds=1200, destructive_migration=True)
    assert rollback.decide(facts) == "fix_forward"


def test_decide_fixes_forward_when_previous_has_same_bug():
    facts = dict(previous_known_good=True, previous_has_same_bug=True,
                 rollback_seconds=90, fix_seconds=1200)
    assert rollback.decide(facts) == "fix_forward"


def test_decide_fixes_forward_when_fix_is_seconds():
    facts = dict(previous_known_good=True, previous_has_same_bug=False,
                 rollback_seconds=200, fix_seconds=45)
    assert rollback.decide(facts) == "fix_forward"


def test_decide_prefers_rollback_when_fix_is_slow():
    facts = dict(previous_known_good=True, previous_has_same_bug=False,
                 rollback_seconds=200, fix_seconds=900)
    assert rollback.decide(facts) == "rollback"


def test_decide_rejects_missing_fact():
    with pytest.raises(ValueError):
        rollback.decide({"previous_known_good": True})


def test_rollback_seconds():
    assert rollback.rollback_seconds(0, 78.4) == 78.4


def test_rollback_seconds_rejects_reversed():
    with pytest.raises(ValueError):
        rollback.rollback_seconds(10, 5)


def test_rollback_seconds_rejects_negative():
    with pytest.raises(ValueError):
        rollback.rollback_seconds(-1, 5)


def test_release_note_has_five_lines():
    entry = {"digest": "sha256:bbb", "commit": "9f21c4e", "migration": "additive", "verified": True}
    note = rollback.release_note(entry, "sha256:aaa")
    lines = note.splitlines()
    assert len(lines) == 5
    assert lines[0].startswith("release: sha256:bbb")
    assert lines[1] == "previous: sha256:aaa"
    assert lines[3] == "verification: pass"
    assert lines[4] == "rollback: deploy sha256:aaa"


def test_release_note_without_previous():
    entry = {"digest": "sha256:bbb"}
    note = rollback.release_note(entry, "")
    assert note.splitlines()[4].startswith("rollback: no previous")


def test_release_note_requires_digest():
    with pytest.raises(ValueError):
        rollback.release_note({}, "sha256:aaa")


def test_drill_reports_numbers():
    report = rollback.drill(history(), 100.0, 178.0)
    assert report["target"] == "sha256:bbb"
    assert report["seconds"] == 78.0
    assert report["safe"] is True


def test_drill_without_history():
    report = rollback.drill([], 0, 10)
    assert report["target"] is None
    assert report["safe"] is False
