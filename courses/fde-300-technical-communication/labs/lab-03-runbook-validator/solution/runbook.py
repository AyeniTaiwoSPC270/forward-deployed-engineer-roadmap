"""runbook.py — the checks a runbook must pass before it is trusted at 3 a.m."""

from __future__ import annotations

import re

HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
NUMBERED = re.compile(r"^\s*(\d+)[.)]\s+(.*)$")
PLACEHOLDER = re.compile(r"<([A-Z][A-Z0-9_]*)>")
BACKTICK = re.compile(r"`([^`]+)`")
DESTRUCTIVE = ("drop ", "delete ", "truncate ", "remove ", "destroy ", "revoke ")

REQUIRED = {
    "purpose": ("purpose", "trigger", "when to use"),
    "pre-check": ("pre-check", "precheck", "before you start"),
    "procedure": ("procedure", "steps"),
    "verification": ("verification", "verify", "success"),
    "rollback": ("rollback", "roll back", "undo"),
    "escalation": ("escalation", "escalate", "who to call"),
}


def _text(md: str) -> str:
    if not isinstance(md, str):
        raise ValueError("markdown must be a string")
    return md


def headings(md: str) -> list[tuple[int, str]]:
    return [(len(match.group(1)), match.group(2).strip()) for match in HEADING.finditer(_text(md))]


def sections(md: str) -> dict[str, str]:
    text = _text(md)
    matches = list(HEADING.finditer(text))
    result = {}
    for index, match in enumerate(matches):
        title = match.group(2).strip().lower()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        result[title] = text[match.end():end].strip()
    return result


def _procedure_body(md: str) -> str:
    for title, body in sections(md).items():
        if any(word in title for word in ("procedure", "steps")):
            return body
    return ""


def steps(md: str) -> list[dict]:
    body = _procedure_body(md)
    found = []
    for line in body.splitlines():
        match = NUMBERED.match(line)
        if match:
            found.append({"number": int(match.group(1)), "text": match.group(2).strip()})
    return found


def placeholders(md: str) -> list[str]:
    return PLACEHOLDER.findall(_text(md))


def missing_sections(md: str) -> list[str]:
    titles = list(sections(md))
    missing = []
    for name, aliases in REQUIRED.items():
        if not any(any(alias in title for alias in aliases) for title in titles):
            missing.append(name)
    return missing


def check(md: str) -> dict:
    text = _text(md)
    procedure = steps(text)
    problems = []

    missing = missing_sections(text)
    if missing:
        problems.append("missing_sections")

    if placeholders(text):
        problems.append("placeholders")

    for step in procedure:
        commands = BACKTICK.findall(step["text"])
        if commands and "expected" not in step["text"].lower():
            problems.append(f"no_expected_output:{step['number']}")
        if len(commands) >= 2 and " and " in step["text"].lower():
            problems.append(f"multi_action:{step['number']}")
        lowered = step["text"].lower()
        if any(word in lowered for word in DESTRUCTIVE) and "irreversible" not in lowered:
            problems.append(f"unmarked_destructive:{step['number']}")

    return {
        "steps": len(procedure),
        "problems": problems,
        "ok": not problems,
    }
