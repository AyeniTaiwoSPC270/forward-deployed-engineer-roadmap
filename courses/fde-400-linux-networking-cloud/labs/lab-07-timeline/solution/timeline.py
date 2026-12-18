"""timeline.py — merge evidence from several sources into one ordered story."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone


def parse_ts(value) -> datetime:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            raise ValueError("datetimes must be timezone aware")
        return value.astimezone(timezone.utc)
    if not isinstance(value, str) or not value.strip():
        raise ValueError("ts must be a non-empty string or an aware datetime")
    try:
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError as error:
        raise ValueError(f"cannot parse timestamp {value!r}") from error


def normalise(value) -> str:
    return parse_ts(value).strftime("%Y-%m-%dT%H:%M:%SZ")


def duration(start, end) -> int:
    first = parse_ts(start)
    second = parse_ts(end)
    if second < first:
        raise ValueError("end must not be before start")
    return int((second - first).total_seconds())


def _check_events(events) -> list:
    if not isinstance(events, (list, tuple)):
        raise ValueError("events must be a list")
    checked = []
    for event in events:
        if not isinstance(event, dict):
            raise ValueError("each event must be a dict")
        if "ts" not in event or "kind" not in event:
            raise ValueError("each event needs ts and kind")
        if not isinstance(event["kind"], str) or not event["kind"]:
            raise ValueError("kind must be a non-empty string")
        checked.append({"ts": parse_ts(event["ts"]), "kind": event["kind"],
                        "text": event.get("text", ""), "source": event.get("source", "")})
    return checked


def merge(events) -> list:
    checked = _check_events(events)
    ordered = sorted(checked, key=lambda item: item["ts"])
    return [{"ts": normalise(item["ts"]), "kind": item["kind"],
             "text": item["text"], "source": item["source"]} for item in ordered]


def gaps(events, threshold_s: int = 60) -> list:
    if isinstance(threshold_s, bool) or not isinstance(threshold_s, int) or threshold_s <= 0:
        raise ValueError("threshold_s must be a positive integer")
    checked = sorted(_check_events(events), key=lambda item: item["ts"])
    found = []
    for before, after in zip(checked, checked[1:]):
        seconds = int((after["ts"] - before["ts"]).total_seconds())
        if seconds >= threshold_s:
            found.append({"before": normalise(before["ts"]), "after": normalise(after["ts"]),
                          "seconds": seconds})
    return found


def changes_before(events, moment, lookback_s: int = 1800) -> list:
    if isinstance(lookback_s, bool) or not isinstance(lookback_s, int) or lookback_s <= 0:
        raise ValueError("lookback_s must be a positive integer")
    target = parse_ts(moment)
    start = target - timedelta(seconds=lookback_s)
    checked = _check_events(events)
    window = [item for item in checked if start <= item["ts"] <= target and item["kind"] == "change"]
    window.sort(key=lambda item: item["ts"])
    return [{"ts": normalise(item["ts"]), "kind": item["kind"],
             "text": item["text"], "source": item["source"]} for item in window]


def summarise(events) -> dict:
    checked = _check_events(events)
    if not checked:
        return {"count": 0, "first": None, "last": None, "by_kind": {}}
    ordered = sorted(checked, key=lambda item: item["ts"])
    by_kind: dict[str, int] = {}
    for item in ordered:
        by_kind[item["kind"]] = by_kind.get(item["kind"], 0) + 1
    return {
        "count": len(ordered),
        "first": normalise(ordered[0]["ts"]),
        "last": normalise(ordered[-1]["ts"]),
        "by_kind": dict(sorted(by_kind.items())),
    }


def first_after(events, moment, kind=None):
    target = parse_ts(moment)
    checked = sorted(_check_events(events), key=lambda item: item["ts"])
    for item in checked:
        if item["ts"] >= target and (kind is None or item["kind"] == kind):
            return {"ts": normalise(item["ts"]), "kind": item["kind"],
                    "text": item["text"], "source": item["source"]}
    return None
