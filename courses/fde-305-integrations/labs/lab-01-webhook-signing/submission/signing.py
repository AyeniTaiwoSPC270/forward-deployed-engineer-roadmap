"""signing.py — HMAC webhook signatures with replay protection."""

from __future__ import annotations

import hashlib
import hmac


def _body_bytes(body) -> bytes:
    if isinstance(body, bytes):
        return body
    if isinstance(body, str):
        return body.encode("utf-8")
    raise ValueError("body must be str or bytes")


def _timestamp(timestamp) -> str:
    if isinstance(timestamp, bool) or not isinstance(timestamp, int) or timestamp < 0:
        raise ValueError("timestamp must be a non-negative integer")
    return str(timestamp)


def signature(secret: str, timestamp: int, body) -> str:
    if not isinstance(secret, str) or not secret:
        raise ValueError("secret must be a non-empty string")
    message = _timestamp(timestamp).encode("utf-8") + b"." + _body_bytes(body)
    return hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()


def header(secret: str, timestamp: int, body) -> str:
    return f"t={_timestamp(timestamp)},v1={signature(secret, timestamp, body)}"


def parse_header(value: str) -> tuple[int, str]:
    if not isinstance(value, str):
        raise ValueError("header must be a string")
    parts = {}
    for item in value.split(","):
        if "=" not in item:
            raise ValueError("malformed header")
        key, raw = item.split("=", 1)
        parts[key.strip()] = raw.strip()
    if "t" not in parts or "v1" not in parts:
        raise ValueError("header needs t and v1")
    try:
        timestamp = int(parts["t"])
    except ValueError as exc:
        raise ValueError("timestamp must be an integer") from exc
    return timestamp, parts["v1"]


def verify(secret: str, header_value: str, body, now: int, tolerance: int = 300) -> bool:
    if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
        raise ValueError("tolerance must be a non-negative integer")
    if isinstance(now, bool) or not isinstance(now, int):
        raise ValueError("now must be an integer timestamp")
    try:
        timestamp, received = parse_header(header_value)
        expected = signature(secret, timestamp, body)
    except ValueError:
        return False
    if abs(now - timestamp) > tolerance:
        return False
    return hmac.compare_digest(expected, received)
