import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import interviews  # noqa: E402


def notes():
    return [
        {"participant": "P1", "tags": ["workaround", "cost"], "text": "I keep a spreadsheet"},
        {"participant": "P2", "tags": ["workaround"], "text": "We use WhatsApp"},
        {"participant": "P3", "tags": ["trigger", "workaround"], "text": "When the truck is late I call"},
        {"participant": "P4", "tags": ["stakeholder"], "text": "My manager wants a report"},
    ]


def test_code_counts_participants_once_per_theme():
    coded = interviews.code_notes(notes())
    assert coded["workaround"]["count"] == 3
    assert coded["workaround"]["participants"] == ["P1", "P2", "P3"]


def test_duplicate_tags_in_one_note_count_once():
    coded = interviews.code_notes([{"participant": "P1", "tags": ["cost", "cost"], "text": "x"}])
    assert coded["cost"]["count"] == 1


def test_all_themes_present_in_output():
    coded = interviews.code_notes([])
    assert set(coded) == interviews.THEMES


def test_coding_rejects_unknown_theme():
    with pytest.raises(ValueError):
        interviews.code_notes([{"participant": "P1", "tags": ["vibes"], "text": "x"}])


def test_coding_rejects_missing_participant():
    with pytest.raises(ValueError):
        interviews.code_notes([{"participant": "", "tags": ["cost"], "text": "x"}])


def test_coding_rejects_non_list():
    with pytest.raises(ValueError):
        interviews.code_notes("notes")


def test_is_pattern_threshold():
    coded = interviews.code_notes(notes())
    assert interviews.is_pattern(coded["workaround"], 4, 0.5) is True


def test_is_pattern_below_threshold():
    coded = interviews.code_notes(notes())
    assert interviews.is_pattern(coded["trigger"], 4, 0.5) is False


def test_is_pattern_rejects_zero_participants():
    with pytest.raises(ValueError):
        interviews.is_pattern({"participants": []}, 0)


def test_is_pattern_rejects_bad_threshold():
    with pytest.raises(ValueError):
        interviews.is_pattern({"participants": []}, 4, 1.5)


def test_unexpected_themes():
    coded = interviews.code_notes(notes())
    assert "trigger" in interviews.unexpected(coded, {"workaround"})


def test_unexpected_ignores_empty_themes():
    coded = interviews.code_notes(notes())
    assert "failure" not in interviews.unexpected(coded, set())


def test_quotes_for_theme():
    quotes = interviews.quotes_for(notes(), "workaround")
    assert "We use WhatsApp" in quotes
    assert len(quotes) == 3


def test_quotes_requires_text():
    with pytest.raises(ValueError):
        interviews.quotes_for([{"participant": "P1", "tags": ["cost"], "text": "  "}], "cost")


def test_quotes_unknown_theme():
    with pytest.raises(ValueError):
        interviews.quotes_for(notes(), "price")
