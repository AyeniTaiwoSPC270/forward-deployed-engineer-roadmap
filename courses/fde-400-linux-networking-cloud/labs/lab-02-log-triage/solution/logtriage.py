"""logtriage.py — turn a log file into counts, ratios and a window."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

_LEVELS = {"DEBUG", "INFO", "WARNING", "WARN", "ERROR", "CRITICAL", "FATAL"}
_MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], start=1)}


def parse_ts(text: str) -> datetime:
    """Parse an ISO timestamp (with Z or an offset) or a syslog timestamp relative to 1970."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    value = text.strip()
    if not value:
        raise ValueError("text must be non-empty")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError:
        pass
    parts = value.split()
    if len(parts) >= 3 and parts[0] in _MONTHS:
        try:
            day = int(parts[1])
            hour, minute, second = (int(p) for p in parts[2].split(":")[:3])
        except ValueError as error:
            raise ValueError(f"cannot parse timestamp {text!r}") from error
        return datetime(1970, _MONTHS[parts[0]], day, hour, minute, second, tzinfo=timezone.utc)
    raise ValueError(f"cannot parse timestamp {text!r}")


def parse_line(line: str) -> dict:
    """Return {'ts': aware datetime, 'level': str, 'msg': str} or raise."""
    if not isinstance(line, str):
        raise ValueError("line must be a string")
    text = line.strip()
    if not text:
        raise ValueError("line must be non-empty")
    if text[0].isdigit() and "-" in text[:5]:
        head, _, rest = text.partition(" ")
        ts = parse_ts(head)
        rest = rest.strip()
    else:
        parts = text.split(" ", 3)
        if len(parts) < 3 or parts[0] not in _MONTHS:
            raise ValueError(f"unrecognised log line: {line!r}")
        ts = parse_ts(" ".join(parts[:3]))
        rest = parts[3] if len(parts) > 3 else ""
        if ":" in rest:
            rest = rest.split(":", 1)[1].strip()
    level = "INFO"
    first = rest.split(None, 1)[0] if rest else ""
    token = first.upper().strip(":")
    if token in _LEVELS:
        level = "WARNING" if token == "WARN" else token
        rest = rest.split(None, 1)[1] if " " in rest.strip() else ""
    return {"ts": ts, "level": level, "msg": rest.strip()}


def count_by_hour(entries) -> dict:
    counts: dict[str, int] = {}
    for entry in entries:
        key = entry["ts"].strftime("%Y-%m-%dT%H")
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))


def error_ratio(entries, bad=("ERROR", "CRITICAL", "FATAL")) -> float:
    total = 0
    bad_count = 0
    for entry in entries:
        total += 1
        if entry["level"] in bad:
            bad_count += 1
    if total == 0:
        return 0.0
    return round(bad_count / total, 4)


def top_messages(entries, n: int = 5) -> list:
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    counts: dict[str, int] = {}
    for entry in entries:
        counts[entry["msg"]] = counts.get(entry["msg"], 0) + 1
    ordered = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return ordered[:n]


def window(entries, start: datetime, end: datetime) -> list:
    if not isinstance(start, datetime) or not isinstance(end, datetime):
        raise ValueError("start and end must be datetimes")
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("start and end must be timezone aware")
    if end < start:
        raise ValueError("end must not be before start")
    return [entry for entry in entries if start <= entry["ts"] <= end]


def first_error_after(entries, moment: datetime):
    if not isinstance(moment, datetime):
        raise ValueError("moment must be a datetime")
    for entry in sorted(entries, key=lambda item: item["ts"]):
        if entry["ts"] >= moment and entry["level"] in ("ERROR", "CRITICAL", "FATAL"):
            return entry
    return None


def busiest_minute(entries):
    counts: dict[str, int] = {}
    for entry in entries:
        key = entry["ts"].strftime("%Y-%m-%dT%H:%M")
        counts[key] = counts.get(key, 0) + 1
    if not counts:
        return None
    return max(sorted(counts.items()), key=lambda pair: pair[1])


def gap_before_incident(entries, incident: datetime, lookback_minutes: int = 30) -> list:
    if isinstance(lookback_minutes, bool) or not isinstance(lookback_minutes, int) or lookback_minutes <= 0:
        raise ValueError("lookback_minutes must be a positive integer")
    if not isinstance(incident, datetime) or incident.tzinfo is None:
        raise ValueError("incident must be a timezone aware datetime")
    return window(entries, incident - timedelta(minutes=lookback_minutes), incident)
