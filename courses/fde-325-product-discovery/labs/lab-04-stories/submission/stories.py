"""stories.py — a story is ready when two engineers would build the same thing."""

from __future__ import annotations

import re

EDGES = ("empty", "offline", "permission_denied", "duplicate", "concurrent_edit", "large_input")

PATTERN = re.compile(
    r"^As an? (?P<role>.+?), I want (?P<capability>.+?), so that (?P<outcome>.+?)\.?$",
    re.IGNORECASE,
)


def parse_story(text: str) -> dict:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("story must be a non-empty string")
    match = PATTERN.match(text.strip())
    if not match:
        raise ValueError("story must be: As a <role>, I want <capability>, so that <outcome>")
    parts = {key: value.strip() for key, value in match.groupdict().items()}
    if not all(parts.values()):
        raise ValueError("every part of the story must be filled")
    return parts


def validate_criteria(criteria: list[dict]) -> list[str]:
    if not isinstance(criteria, list) or not criteria:
        raise ValueError("criteria must be a non-empty list")
    errors = []
    for index, criterion in enumerate(criteria):
        if not isinstance(criterion, dict):
            errors.append(f"criterion {index} must be a dict")
            continue
        for field in ("given", "when", "then"):
            value = criterion.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"criterion {index} missing {field}")
    return errors


def edge_coverage(edges: list[str], required: tuple[str, ...] = EDGES) -> list[str]:
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")
    for edge in edges:
        if not isinstance(edge, str) or not edge:
            raise ValueError("edges must be non-empty strings")
    covered = set(edges)
    return [edge for edge in required if edge not in covered]


def story_ready(story: dict) -> dict:
    if not isinstance(story, dict):
        raise ValueError("story must be a dict")
    missing = []
    try:
        parse_story(story.get("text", ""))
    except ValueError:
        missing.append("story")
    try:
        errors = validate_criteria(story.get("criteria", []))
        if errors:
            missing.append("criteria")
    except ValueError:
        missing.append("criteria")
    if edge_coverage(story.get("edges", [])):
        missing.append("edges")
    return {"ready": not missing, "missing": missing}
