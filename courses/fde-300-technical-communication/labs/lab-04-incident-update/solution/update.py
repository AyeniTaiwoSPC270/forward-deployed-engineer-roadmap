"""update.py — four lines that replace twenty questions."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

REQUIRED = ("affected", "start", "action", "next_update", "severity")


def _parse(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO string")
    text = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"bad timestamp: {value}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _validate(state: dict) -> None:
    if not isinstance(state, dict):
        raise ValueError("state must be a dict")
    for key in REQUIRED:
        if key not in state or not isinstance(state[key], str) or not state[key].strip():
            raise ValueError(f"state needs a non-empty {key}")
    if state["severity"] not in {"sev1", "sev2", "sev3"}:
        raise ValueError("severity must be sev1, sev2, or sev3")


def duration_minutes(start: str, now: str) -> int:
    seconds = (_parse(now) - _parse(start)).total_seconds()
    if seconds < 0:
        raise ValueError("now cannot be before start")
    return int(seconds // 60)


def cadence_minutes(severity: str) -> int:
    if severity == "sev1":
        return 15
    if severity == "sev2":
        return 30
    if severity == "sev3":
        return 60
    raise ValueError("severity must be sev1, sev2, or sev3")


def is_overdue(state: dict, now: str) -> bool:
    _validate(state)
    return _parse(now) >= _parse(state["next_update"])


def next_update_time(state: dict, now: str) -> str:
    _validate(state)
    moment = _parse(now) + timedelta(minutes=cadence_minutes(state["severity"]))
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _clock(value: str) -> str:
    return _parse(value).strftime("%H:%M UTC")


def render(state: dict, now: str) -> str:
    _validate(state)
    minutes = duration_minutes(state["start"], now)
    overdue = is_overdue(state, now)
    next_line = _clock(state["next_update"])
    if overdue:
        next_line += " (overdue)"
    return "\n".join(
        [
            f"**Affected:** {state['affected'].strip()}",
            f"**Since:** {_clock(state['start'])} ({minutes} minutes)",
            f"**Action:** {state['action'].strip()}",
            f"**Next update:** {next_line}",
        ]
    )


def render_series(states: list[dict], now: str) -> list[str]:
    if not isinstance(states, list) or not states:
        raise ValueError("states must be a non-empty list")
    return [render(state, now) for state in states]
