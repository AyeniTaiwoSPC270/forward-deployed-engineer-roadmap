#!/usr/bin/env python3
"""Turn a raised exception into an HTTP error response.

Usage:  python errors.py <input.json>
Input:  {"exceptions": [{"name": "NotFound", "bases": ["AppError"]}, ...],
         "handlers": [{"exception": "AppError", "status": 404, "detail": "..."}, ...],
         "raised": {"exception": "NotFound", "message": "..."}}
Output: {"status": 404, "detail": "...", "headers": {...}, "handler": "AppError"}

Exit codes: 0 answered (including 500), 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65

GENERIC_500 = "Internal Server Error"


def die(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def linearise(name: str, bases: dict) -> list[str]:
    """Pre-order, left-to-right, first visit wins."""
    seen: set[str] = set()
    order: list[str] = []

    def walk(cls: str) -> None:
        if cls in seen:
            return
        seen.add(cls)
        order.append(cls)
        for base in bases.get(cls, []):
            walk(base)

    walk(name)
    return order


def has_cycle(name: str, bases: dict, stack: tuple = ()) -> bool:
    if name in stack:
        return True
    return any(has_cycle(base, bases, (*stack, name))
               for base in bases.get(name, []))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        die(EXIT_USAGE, "usage: python errors.py <input.json>")
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        die(EXIT_INPUT, f"cannot read input: {exc}")
    except json.JSONDecodeError as exc:
        die(EXIT_INPUT, f"invalid JSON: {exc}")

    if not isinstance(data, dict) or "exceptions" not in data or "handlers" not in data:
        die(EXIT_INPUT, "need 'exceptions' and 'handlers'")
    exceptions = data["exceptions"]
    if not isinstance(exceptions, list):
        die(EXIT_INPUT, "'exceptions' must be a list")

    bases: dict[str, list[str]] = {}
    for entry in exceptions:
        if not isinstance(entry, dict):
            die(EXIT_INPUT, "each exception must be an object")
        name = entry.get("name")
        parents = entry.get("bases", [])
        if not isinstance(name, str) or not name:
            die(EXIT_INPUT, "exception needs a non-empty string name")
        if not isinstance(parents, list) or any(
                not isinstance(b, str) for b in parents):
            die(EXIT_INPUT, f"'bases' of {name} must be a list of strings")
        if name in bases:
            die(EXIT_INPUT, f"duplicate exception {name!r}")
        bases[name] = parents

    for name, parents in bases.items():
        for base in parents:
            if base not in bases:
                die(EXIT_INPUT, f"{name} inherits from unknown class {base!r}")
    for name in bases:
        if has_cycle(name, bases):
            die(EXIT_INPUT, f"inheritance cycle at {name!r}")

    handlers = data["handlers"]
    if not isinstance(handlers, list):
        die(EXIT_INPUT, "'handlers' must be a list")
    handler_for: dict[str, dict] = {}
    for entry in handlers:
        if not isinstance(entry, dict):
            die(EXIT_INPUT, "each handler must be an object")
        target = entry.get("exception")
        if not isinstance(target, str) or target not in bases:
            die(EXIT_INPUT, f"handler for unknown exception {target!r}")
        if target in handler_for:
            die(EXIT_INPUT, f"duplicate handler for {target!r}")
        status = entry.get("status")
        if not isinstance(status, int) or isinstance(status, bool) or not 100 <= status <= 599:
            die(EXIT_INPUT, f"bad status in handler for {target!r}")
        headers = entry.get("headers", {})
        if not isinstance(headers, dict) or any(
                not isinstance(k, str) or not isinstance(v, str)
                for k, v in headers.items()):
            die(EXIT_INPUT, f"bad headers in handler for {target!r}")
        handler_for[target] = entry

    raised = data.get("raised")
    if not isinstance(raised, dict):
        die(EXIT_INPUT, "'raised' must be an object")
    name = raised.get("exception")
    if not isinstance(name, str):
        die(EXIT_INPUT, "'raised.exception' must be a string")
    message = raised.get("message", "")
    if not isinstance(message, str):
        die(EXIT_INPUT, "'raised.message' must be a string")

    chain = linearise(name, bases) if name in bases else [name]

    handler = None
    for cls in chain:
        if cls in handler_for:
            handler = handler_for[cls]
            break

    if handler is None:
        print(json.dumps({
            "status": 500,
            "detail": GENERIC_500,
            "headers": {"Content-Type": "application/json"},
            "handler": None,
        }, sort_keys=True))
        return 0

    status = handler["status"]
    detail = handler.get("detail")
    if detail is None:
        detail = message if handler.get("use_message") else "Error"
    headers = {"Content-Type": "application/json"}
    if status == 401:
        headers["WWW-Authenticate"] = "Bearer"
    if status == 429:
        headers["Retry-After"] = "1"
    headers.update(handler.get("headers", {}))
    if status == 405 and "Allow" not in headers:
        die(EXIT_INPUT, "a 405 handler must set an Allow header")

    print(json.dumps({
        "status": status,
        "detail": detail,
        "headers": dict(sorted(headers.items())),
        "handler": handler["exception"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
