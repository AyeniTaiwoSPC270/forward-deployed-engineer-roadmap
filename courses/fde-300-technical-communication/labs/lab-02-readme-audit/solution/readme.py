"""readme.py — check that a README can get a stranger to a running system."""

from __future__ import annotations

import re

HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
FENCE = re.compile(r"^```([A-Za-z0-9_+-]*)\s*$", re.M)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
REQUIRED = ("install", "run", "test")


def _text(md: str) -> str:
    if not isinstance(md, str):
        raise ValueError("markdown must be a string")
    return md


def headings(md: str) -> list[tuple[int, str]]:
    text = _text(md)
    found = []
    inside = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            inside = not inside
            continue
        if inside:
            continue
        match = re.match(r"^(#{1,6})\s+(.*)$", line)
        if match:
            found.append((len(match.group(1)), match.group(2).strip()))
    return found


def sections(md: str) -> dict[str, str]:
    text = _text(md)
    matches = list(HEADING.finditer(text))
    result = {}
    for index, match in enumerate(matches):
        title = match.group(2).strip().lower()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        result[title] = text[start:end].strip()
    return result


def code_blocks(md: str) -> list[dict]:
    lines = _text(md).splitlines()
    blocks = []
    inside = False
    current = {"lang": "", "lines": [], "closed": False}
    for line in lines:
        if line.strip().startswith("```"):
            if not inside:
                inside = True
                current = {"lang": line.strip()[3:].strip(), "lines": [], "closed": False}
            else:
                inside = False
                current["closed"] = True
                blocks.append({"lang": current["lang"], "code": "\n".join(current["lines"]), "closed": True})
            continue
        if inside:
            current["lines"].append(line)
    if inside:
        blocks.append({"lang": current["lang"], "code": "\n".join(current["lines"]), "closed": False})
    return blocks


def links(md: str) -> list[tuple[str, str]]:
    return [(match.group(1), match.group(2)) for match in LINK.finditer(_text(md))]


def has_section(md: str, name: str) -> bool:
    if not isinstance(name, str) or not name:
        raise ValueError("name must be a non-empty string")
    return any(name.lower() in title.lower() for _, title in headings(md))


def todo_markers(md: str) -> list[str]:
    return re.findall(r"\b(TODO|TBD|FIXME|XXX)\b", _text(md))


def commands_without_prompt(md: str) -> list[str]:
    """Shell blocks containing a bare command line with no comment and no '$'."""
    bad = []
    for block in code_blocks(md):
        if block["lang"] not in {"bash", "sh", "shell", "console", ""}:
            continue
        for line in block["code"].splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "$", ">")):
                continue
            if stripped.startswith(("pip ", "npm ", "git ", "python ", "docker ", "make ", "curl ")):
                bad.append(stripped)
    return bad


def audit(md: str) -> dict:
    text = _text(md)
    missing = [name for name in REQUIRED if not has_section(text, name)]
    unclosed = [block for block in code_blocks(text) if not block["closed"]]
    local = [url for _, url in links(text) if not url.startswith(("http://", "https://", "#", "mailto:"))]
    return {
        "headings": len(headings(text)),
        "missing_sections": missing,
        "unclosed_code_blocks": len(unclosed),
        "todos": todo_markers(text),
        "bare_commands": commands_without_prompt(text),
        "relative_links": local,
        "ok": not missing and not unclosed and not todo_markers(text),
    }
