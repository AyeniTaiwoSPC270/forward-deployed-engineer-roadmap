"""interviews.py — turn tagged notes into patterns, not impressions."""

from __future__ import annotations

THEMES = {"trigger", "workaround", "cost", "stakeholder", "failure"}


def _validate_note(note: dict) -> None:
    if not isinstance(note, dict):
        raise ValueError("note must be a dict")
    participant = note.get("participant")
    if not isinstance(participant, str) or not participant:
        raise ValueError("participant must be a non-empty string")
    tags = note.get("tags")
    if not isinstance(tags, list) or not tags:
        raise ValueError("tags must be a non-empty list")
    for tag in tags:
        if tag not in THEMES:
            raise ValueError(f"unknown theme: {tag}")


def code_notes(notes: list[dict]) -> dict[str, dict]:
    if not isinstance(notes, list):
        raise ValueError("notes must be a list")
    result = {theme: {"count": 0, "participants": []} for theme in sorted(THEMES)}
    seen = {theme: set() for theme in THEMES}
    for note in notes:
        _validate_note(note)
        for tag in set(note["tags"]):
            result[tag]["count"] += 1
            seen[tag].add(note["participant"])
    for theme in result:
        result[theme]["participants"] = sorted(seen[theme])
    return result


def is_pattern(coded: dict, total_participants: int, threshold: float = 0.5) -> bool:
    if not isinstance(total_participants, int) or isinstance(total_participants, bool) or total_participants <= 0:
        raise ValueError("total_participants must be a positive integer")
    if not 0 < threshold <= 1:
        raise ValueError("threshold must be in (0, 1]")
    if not isinstance(coded, dict):
        raise ValueError("coded must be a dict")
    return len(coded.get("participants", [])) / total_participants >= threshold


def unexpected(coded: dict, expected: set[str]) -> list[str]:
    if not isinstance(expected, set):
        raise ValueError("expected must be a set")
    return sorted(
        theme for theme, data in coded.items()
        if data["count"] > 0 and theme not in expected
    )


def quotes_for(notes: list[dict], theme: str) -> list[str]:
    if theme not in THEMES:
        raise ValueError("unknown theme")
    quotes = []
    for note in notes:
        _validate_note(note)
        if theme in note["tags"]:
            text = note.get("text")
            if not isinstance(text, str) or not text.strip():
                raise ValueError("note text must be non-empty")
            quotes.append(text.strip())
    return quotes
