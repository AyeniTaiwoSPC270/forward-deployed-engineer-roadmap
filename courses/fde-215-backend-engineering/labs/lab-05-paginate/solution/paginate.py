#!/usr/bin/env python3
"""Keyset pagination over an in-memory row set.

Usage:  python paginate.py <input.json>
Input:  {"rows": [...], "limit": 2, "cursor": "..." | null}
Output: {"items": [...], "next": "..." | null, "has_more": bool}

Exit codes: 0 paged, 64 usage, 65 bad input.
"""

from __future__ import annotations

import base64
import binascii
import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65
MAX_LIMIT = 100


def die(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def encode(t: str, i: int) -> str:
    raw = json.dumps({"i": i, "t": t}, sort_keys=True, separators=(",", ":"))
    return base64.urlsafe_b64encode(raw.encode("utf-8")).decode("ascii").rstrip("=")


def decode(cursor: str) -> tuple[str, int]:
    if not isinstance(cursor, str) or not cursor:
        die(EXIT_INPUT, "cursor must be a non-empty string")
    padded = cursor + "=" * (-len(cursor) % 4)
    try:
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
    except (binascii.Error, UnicodeEncodeError, ValueError):
        die(EXIT_INPUT, "cursor is not valid base64url")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        die(EXIT_INPUT, "cursor payload is not JSON")
    if not isinstance(data, dict):
        die(EXIT_INPUT, "cursor payload must be an object")
    t, i = data.get("t"), data.get("i")
    if not isinstance(t, str) or not isinstance(i, int) or isinstance(i, bool):
        die(EXIT_INPUT, "cursor payload needs a string 't' and an integer 'i'")
    return t, i


def sort_key(row: dict) -> tuple[str, int]:
    return (row["created_at"], row["id"])


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        die(EXIT_USAGE, "usage: python paginate.py <input.json>")
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        die(EXIT_INPUT, f"cannot read input: {exc}")
    except json.JSONDecodeError as exc:
        die(EXIT_INPUT, f"invalid JSON: {exc}")

    if not isinstance(data, dict) or "rows" not in data or "limit" not in data:
        die(EXIT_INPUT, "need 'rows' and 'limit'")
    rows = data["rows"]
    if not isinstance(rows, list):
        die(EXIT_INPUT, "'rows' must be a list")
    for row in rows:
        if not isinstance(row, dict):
            die(EXIT_INPUT, "each row must be an object")
        if not isinstance(row.get("id"), int) or isinstance(row.get("id"), bool):
            die(EXIT_INPUT, "each row needs an integer id")
        if not isinstance(row.get("created_at"), str):
            die(EXIT_INPUT, "each row needs a string created_at")

    limit = data["limit"]
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= MAX_LIMIT:
        die(EXIT_INPUT, f"limit must be an integer between 1 and {MAX_LIMIT}")

    cursor = data.get("cursor")
    boundary = None if cursor is None else decode(cursor)

    ordered = sorted(rows, key=sort_key, reverse=True)
    if boundary is not None:
        ordered = [r for r in ordered if sort_key(r) < boundary]

    page = ordered[:limit]
    has_more = len(ordered) > limit
    nxt = encode(page[-1]["created_at"], page[-1]["id"]) if has_more and page else None

    print(json.dumps({"items": page, "next": nxt, "has_more": has_more},
                     sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
