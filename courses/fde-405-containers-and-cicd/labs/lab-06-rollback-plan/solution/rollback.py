"""rollback.py — read a deployment history and decide whether a rollback is safe."""

from __future__ import annotations

_MIGRATIONS = ("none", "additive", "destructive")


def parse_deployments(text: str) -> list[dict]:
    """Parse 'timestamp,digest,verification,migration' lines, oldest first."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    history = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = [field.strip() for field in line.split(",")]
        if len(fields) != 4:
            raise ValueError(f"expected 4 fields: {line!r}")
        when, digest, verification, migration = fields
        if not digest:
            raise ValueError("a deployment needs a digest")
        if verification not in ("pass", "fail"):
            raise ValueError(f"verification must be pass or fail, got {verification!r}")
        if migration not in _MIGRATIONS:
            raise ValueError(f"migration must be one of {_MIGRATIONS}")
        history.append({"at": when, "digest": digest, "verified": verification == "pass",
                        "migration": migration})
    return history


def current(history: list[dict]) -> dict | None:
    """The most recent deployment, or None."""
    return history[-1] if history else None


def previous_digest(history: list[dict], target: str) -> str | None:
    """The digest deployed before `target`, or None when target is not in the history."""
    for index, entry in enumerate(history):
        if entry["digest"] == target and index > 0:
            return history[index - 1]["digest"]
    return None


def last_verified(history: list[dict]) -> dict | None:
    """The most recent deployment whose verification passed."""
    for entry in reversed(history):
        if entry["verified"]:
            return entry
    return None


def rollback_safe(history: list[dict], target: str) -> tuple[bool, str]:
    """Safe when no destructive migration happened after the target was deployed."""
    index = next((i for i, entry in enumerate(history) if entry["digest"] == target), None)
    if index is None:
        return False, "target digest is not in the deployment history"
    for entry in history[index + 1:]:
        if entry["migration"] == "destructive":
            return False, "a destructive migration ran after this digest was deployed"
    return True, "no destructive migration after this digest"


def decide(facts: dict) -> str:
    """'rollback', 'fix_forward', or 'none'."""
    for key in ("previous_known_good", "previous_has_same_bug", "rollback_seconds", "fix_seconds"):
        if key not in facts:
            raise ValueError(f"missing fact {key!r}")
    if not facts["previous_known_good"]:
        return "fix_forward"
    if facts.get("destructive_migration"):
        return "fix_forward"
    if facts["previous_has_same_bug"]:
        return "fix_forward"
    if facts["fix_seconds"] < facts["rollback_seconds"] and facts["fix_seconds"] < 300:
        return "fix_forward"
    return "rollback"


def rollback_seconds(started: float, verified: float) -> float:
    """Wall-clock seconds from command to verified recovery."""
    for value in (started, verified):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
            raise ValueError("times must be non-negative numbers")
    if verified < started:
        raise ValueError("verification cannot precede the command")
    return round(verified - started, 1)


def release_note(entry: dict, previous: str) -> str:
    """The five lines a release note needs, as a single block of text."""
    if not entry.get("digest"):
        raise ValueError("entry needs a digest")
    return "\n".join([
        f"release: {entry['digest']} (commit {entry.get('commit', 'unknown')})",
        f"previous: {previous or 'none'}",
        f"migrations: {entry.get('migration', 'none')}",
        f"verification: {'pass' if entry.get('verified') else 'fail'}",
        f"rollback: deploy {previous}" if previous else "rollback: no previous digest",
    ])


def drill(history: list[dict], started: float, verified: float) -> dict:
    """The numbers a quarterly drill records."""
    target = last_verified(history)
    safe, reason = (False, "no deployment in history") if target is None else rollback_safe(history, target["digest"])
    return {
        "target": target["digest"] if target else None,
        "seconds": rollback_seconds(started, verified) if target else None,
        "safe": safe,
        "reason": reason,
    }
