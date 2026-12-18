"""push.py — validate a push before it crashes a cold start."""

from __future__ import annotations

TYPES = {"order", "message", "promo", "system"}
ROUTES = {
    "order": "/orders/{id}",
    "message": "/messages/{id}",
    "promo": "/promotions/{id}",
    "system": "/settings",
}
CHANNELS = {
    "order": "orders",
    "message": "messages",
    "promo": "promotions",
    "system": "system",
}


def validate_payload(payload: dict) -> list[str]:
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dict")
    errors = []
    notification = payload.get("notification")
    if notification is not None:
        if not isinstance(notification, dict):
            errors.append("notification must be a dict")
        else:
            for field in ("title", "body"):
                if not isinstance(notification.get(field), str) or not notification.get(field, "").strip():
                    errors.append(f"notification.{field} required")
    data = payload.get("data")
    if not isinstance(data, dict):
        errors.append("data required")
    else:
        kind = data.get("type")
        if kind not in TYPES:
            errors.append("data.type invalid")
        if kind != "system" and (not isinstance(data.get("id"), str) or not data.get("id")):
            errors.append("data.id required")
    if notification is None and not data:
        errors.append("empty payload")
    return errors


def route_for(payload: dict) -> str:
    errors = validate_payload(payload)
    if errors:
        return "/inbox"
    data = payload["data"]
    kind = data["type"]
    if kind == "system":
        return ROUTES["system"]
    return ROUTES[kind].format(id=data["id"])


def channel_for(payload: dict) -> str:
    data = payload.get("data") if isinstance(payload, dict) else None
    kind = data.get("type") if isinstance(data, dict) else None
    return CHANNELS.get(kind, "default")


def collapse_key(payload: dict) -> str | None:
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dict")
    data = payload.get("data")
    if not isinstance(data, dict) or not data.get("type"):
        return None
    if data["type"] in {"promo", "system"}:
        return data["type"]
    if data.get("id"):
        return f"{data['type']}:{data['id']}"
    return None


def is_silent(payload: dict) -> bool:
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dict")
    return "notification" not in payload
