"""events.py — idempotent, order-aware webhook event handling."""

from __future__ import annotations


class EventStore:
    def __init__(self):
        self._seen: set[str] = set()

    def claim(self, event_id: str) -> bool:
        if not isinstance(event_id, str) or not event_id:
            raise ValueError("event_id must be a non-empty string")
        if event_id in self._seen:
            return False
        self._seen.add(event_id)
        return True

    def release(self, event_id: str) -> None:
        self._seen.discard(event_id)

    def seen(self, event_id: str) -> bool:
        return event_id in self._seen

    def __len__(self) -> int:
        return len(self._seen)


def validate(event: dict) -> None:
    if not isinstance(event, dict):
        raise ValueError("event must be a dict")
    for key in ("id", "type", "created"):
        if key not in event:
            raise ValueError(f"event needs {key}")
    if not isinstance(event["id"], str) or not event["id"]:
        raise ValueError("id must be a non-empty string")
    if not isinstance(event["type"], str) or not event["type"]:
        raise ValueError("type must be a non-empty string")
    if isinstance(event["created"], bool) or not isinstance(event["created"], int):
        raise ValueError("created must be an integer timestamp")
    if "data" in event and not isinstance(event["data"], dict):
        raise ValueError("data must be a dict")


def handle(event: dict, store: EventStore, apply) -> str:
    validate(event)
    if not isinstance(store, EventStore):
        raise ValueError("store must be an EventStore")
    if not callable(apply):
        raise ValueError("apply must be callable")
    if not store.claim(event["id"]):
        return "duplicate"
    try:
        apply(event)
    except Exception:
        store.release(event["id"])
        raise
    return "processed"


def is_newer(event: dict, current_created: int) -> bool:
    validate(event)
    if isinstance(current_created, bool) or not isinstance(current_created, int):
        raise ValueError("current_created must be an integer")
    return event["created"] > current_created


def latest_per_key(events: list[dict]) -> dict[str, dict]:
    if not isinstance(events, list) or not events:
        raise ValueError("events must be a non-empty list")
    latest = {}
    for event in events:
        validate(event)
        key = event.get("key")
        if not key and event.get("data"):
            key = event["data"].get("id")
        if not isinstance(key, str) or not key:
            raise ValueError("every event needs a key or data.id")
        if key not in latest or event["created"] > latest[key]["created"]:
            latest[key] = event
    return latest


def dedupe(events: list[dict]) -> list[dict]:
    if not isinstance(events, list):
        raise ValueError("events must be a list")
    seen = set()
    kept = []
    for event in events:
        validate(event)
        if event["id"] in seen:
            continue
        seen.add(event["id"])
        kept.append(event)
    return kept
