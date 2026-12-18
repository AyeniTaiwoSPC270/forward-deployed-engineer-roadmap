"""contracts.py — a response shape a stranger can integrate against."""

from __future__ import annotations

import base64
import binascii
import json

STATUS = {
    "invalid_input": 400,
    "unauthenticated": 401,
    "forbidden": 403,
    "not_found": 404,
    "conflict": 409,
    "unprocessable": 422,
    "rate_limited": 429,
    "internal": 500,
}


def error_response(code: str, message: str, field: str | None = None,
                   retry_after: int | None = None) -> dict:
    if code not in STATUS:
        raise ValueError("unknown error code")
    if not isinstance(message, str) or not message.strip():
        raise ValueError("message must be non-empty")
    if field is not None and (not isinstance(field, str) or not field):
        raise ValueError("field must be non-empty")
    error = {"code": code, "message": message}
    if field is not None:
        error["field"] = field
    headers = {}
    if code == "rate_limited":
        if isinstance(retry_after, bool) or not isinstance(retry_after, int) or retry_after < 0:
            raise ValueError("rate_limited requires a non-negative retry_after")
        headers["Retry-After"] = str(retry_after)
    return {"status": STATUS[code], "body": {"error": error}, "headers": headers}


def encode_cursor(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("cursor value must be a non-empty string")
    raw = json.dumps({"k": value}, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode()


def decode_cursor(cursor: str) -> str:
    if not isinstance(cursor, str) or not cursor:
        raise ValueError("cursor must be a non-empty string")
    try:
        payload = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        value = payload["k"]
    except (binascii.Error, ValueError, KeyError, TypeError):
        raise ValueError("malformed cursor") from None
    if not isinstance(value, str) or not value:
        raise ValueError("malformed cursor")
    return value


def paginate(items: list, cursor: str | None = None, limit: int = 20,
             max_limit: int = 100) -> dict:
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("limit must be a positive integer")
    if limit > max_limit:
        raise ValueError("limit exceeds maximum")
    start = 0
    if cursor is not None:
        start = int(decode_cursor(cursor))
        if start < 0:
            raise ValueError("malformed cursor")
    page = items[start:start + limit]
    next_start = start + len(page)
    next_cursor = encode_cursor(str(next_start)) if next_start < len(items) else None
    return {"items": page, "next_cursor": next_cursor}


class IdempotencyStore:
    def __init__(self):
        self._results: dict[str, dict] = {}

    def execute(self, key: str, handler) -> dict:
        if not isinstance(key, str) or not key:
            raise ValueError("key must be a non-empty string")
        if not callable(handler):
            raise ValueError("handler must be callable")
        if key in self._results:
            return {"replayed": True, "response": dict(self._results[key])}
        response = handler()
        if not isinstance(response, dict):
            raise ValueError("handler must return a dict")
        self._results[key] = dict(response)
        return {"replayed": False, "response": dict(response)}
