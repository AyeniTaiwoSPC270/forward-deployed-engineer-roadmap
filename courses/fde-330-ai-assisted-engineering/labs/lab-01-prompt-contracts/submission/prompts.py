"""prompts.py — a prompt is a contract; check it before you send it."""

from __future__ import annotations

import re

VAR = re.compile(r"\{([a-z_][a-z0-9_]*)\}")
VAGUE = ("improve", "better", "clean up", "somehow", "make it nice", "optimise")
INJECTION = (
    "ignore previous instructions",
    "disregard the above",
    "reveal the system prompt",
    "you are now",
    "exfiltrate",
)


def extract_variables(template: str) -> list[str]:
    if not isinstance(template, str) or not template.strip():
        raise ValueError("template must be a non-empty string")
    stripped = VAR.sub("", template)
    if "{" in stripped or "}" in stripped:
        raise ValueError("unbalanced or invalid placeholder")
    return sorted(set(VAR.findall(template)))


def render(template: str, values: dict) -> str:
    variables = extract_variables(template)
    if not isinstance(values, dict):
        raise ValueError("values must be a dict")
    missing = [name for name in variables if name not in values]
    if missing:
        raise ValueError(f"missing values: {', '.join(missing)}")
    return VAR.sub(lambda match: str(values[match.group(1)]), template)


def lint_prompt(text: str) -> list[str]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("prompt must be a non-empty string")
    issues = []
    lowered = text.lower()
    for word in VAGUE:
        if word in lowered:
            issues.append(f"vague goal: {word}")
    if "test" not in lowered and "acceptance" not in lowered:
        issues.append("no definition of done")
    if "{" not in text:
        issues.append("no explicit interface or placeholder")
    return issues


def scan_injection(text: str) -> list[str]:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    lowered = text.lower()
    return [pattern for pattern in INJECTION if pattern in lowered]
