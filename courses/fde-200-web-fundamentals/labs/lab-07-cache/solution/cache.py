#!/usr/bin/env python3
"""Decide what the browser does with a cached response.

Usage:  python cache.py <input.json>
Input: {"cache_control": "max-age=60, no-cache", "age": 30,
        "has_etag": true, "request_cache": "default"}

Output: {"fresh": bool, "action": "use"|"revalidate"|"fetch",
         "reason": "...", "max_age": 60|null}

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def load(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {path}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json in {path}: {exc}")
    if not isinstance(data, dict):
        fail(EXIT_INPUT, "top level must be a JSON object")
    return data


def parse_cache_control(value: str) -> dict:
    directives = {}
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            name, _, argument = part.partition("=")
            directives[name.strip().lower()] = argument.strip().strip('"')
        else:
            directives[part.lower()] = True
    return directives


def decide(cache_control: str, age: int, has_etag: bool, request_cache: str) -> dict:
    if request_cache in ("reload", "no-store"):
        return {"fresh": False, "action": "fetch", "reason": f"request cache {request_cache}",
                "max_age": None}

    directives = parse_cache_control(cache_control)
    max_age = None
    if "max-age" in directives:
        try:
            max_age = int(directives["max-age"])
        except (TypeError, ValueError):
            fail(EXIT_INPUT, "max-age must be an integer")

    if "no-store" in directives:
        return {"fresh": False, "action": "fetch", "reason": "no-store", "max_age": max_age}

    if "no-cache" in directives:
        if has_etag:
            return {"fresh": False, "action": "revalidate", "reason": "no-cache with validator",
                    "max_age": max_age}
        return {"fresh": False, "action": "fetch", "reason": "no-cache without validator",
                "max_age": max_age}

    if max_age is not None and age < max_age:
        return {"fresh": True, "action": "use", "reason": "within max-age", "max_age": max_age}

    if has_etag:
        return {"fresh": False, "action": "revalidate", "reason": "stale with validator",
                "max_age": max_age}

    return {"fresh": False, "action": "fetch", "reason": "stale without validator",
            "max_age": max_age}


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        fail(EXIT_USAGE, "usage: cache.py <input.json>")

    data = load(argv[1])
    cache_control = data.get("cache_control", "")
    if not isinstance(cache_control, str):
        fail(EXIT_INPUT, '"cache_control" must be a string')
    age = data.get("age", 0)
    if isinstance(age, bool) or not isinstance(age, int) or age < 0:
        fail(EXIT_INPUT, '"age" must be a non-negative integer')
    has_etag = data.get("has_etag", False)
    if not isinstance(has_etag, bool):
        fail(EXIT_INPUT, '"has_etag" must be a boolean')
    request_cache = data.get("request_cache", "default")
    if request_cache not in ("default", "reload", "no-store", "no-cache", "force-cache"):
        fail(EXIT_INPUT, "unsupported request_cache mode")

    if request_cache == "force-cache":
        result = {"fresh": True, "action": "use", "reason": "force-cache", "max_age": None}
    else:
        result = decide(cache_control, age, has_etag, request_cache)

    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
