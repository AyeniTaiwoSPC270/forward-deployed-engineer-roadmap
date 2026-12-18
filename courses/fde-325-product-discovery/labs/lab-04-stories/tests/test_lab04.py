import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import stories  # noqa: E402


def test_parse_story():
    parsed = stories.parse_story(
        "As a coordinator, I want to override a stop, so that a failed delivery is rescheduled.")
    assert parsed["role"] == "coordinator"
    assert parsed["capability"] == "to override a stop"
    assert parsed["outcome"] == "a failed delivery is rescheduled"


def test_parse_story_accepts_an():
    parsed = stories.parse_story("As an adjuster, I want to see the queue, so that I prioritise.")
    assert parsed["role"] == "adjuster"


def test_parse_story_rejects_missing_outcome():
    with pytest.raises(ValueError):
        stories.parse_story("As a coordinator, I want to override a stop")


def test_parse_story_rejects_empty():
    with pytest.raises(ValueError):
        stories.parse_story("   ")


def test_parse_story_rejects_non_string():
    with pytest.raises(ValueError):
        stories.parse_story(42)


def test_valid_criteria():
    criteria = [{"given": "a route", "when": "a stop is overridden", "then": "it recalculates"}]
    assert stories.validate_criteria(criteria) == []


def test_criteria_missing_then():
    criteria = [{"given": "a route", "when": "a stop is overridden", "then": ""}]
    assert "criterion 0 missing then" in stories.validate_criteria(criteria)


def test_criteria_rejects_empty_list():
    with pytest.raises(ValueError):
        stories.validate_criteria([])


def test_criteria_reports_multiple_errors():
    criteria = [{"given": "", "when": "", "then": ""}]
    assert len(stories.validate_criteria(criteria)) == 3


def test_edge_coverage_all():
    assert stories.edge_coverage(list(stories.EDGES)) == []


def test_edge_coverage_missing():
    assert stories.edge_coverage(["offline"]) == [
        "empty", "permission_denied", "duplicate", "concurrent_edit", "large_input"]


def test_edge_coverage_rejects_non_list():
    with pytest.raises(ValueError):
        stories.edge_coverage("offline")


def test_story_ready():
    story = {
        "text": "As a coordinator, I want to override a stop, so that the delivery is rescheduled.",
        "criteria": [{"given": "a route", "when": "override", "then": "recalculated"}],
        "edges": list(stories.EDGES),
    }
    assert stories.story_ready(story) == {"ready": True, "missing": []}


def test_story_not_ready_lists_all_gaps():
    result = stories.story_ready({"text": "broken", "criteria": [], "edges": []})
    assert result["ready"] is False
    assert set(result["missing"]) == {"story", "criteria", "edges"}


def test_story_ready_rejects_non_dict():
    with pytest.raises(ValueError):
        stories.story_ready("story")
