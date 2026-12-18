#!/usr/bin/env python3
"""The router: which handler owns this request, and why.

Usage:  python route.py <input.json>
Input:  {"routes": [{"method": "GET", "path": "/tickets/{id}"}],
         "request": {"method": "GET", "path": "/tickets/7"}}
Output: {"status": 200, "route": 0, "params": {"id": "7"}}
        {"status": 405, "allow": ["GET"]}
        {"status": 404}

Exit codes: 0 checked, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65

CONVERTERS = {"int": lambda s: s.isdigit(), "str": lambda s: s != ""}


def die(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def split_path(path: str) -> list[str]:
    if not path.startswith("/"):
        raise ValueError(f"path must start with '/': {path!r}")
    if path == "/":
        return []
    segments = path[1:].split("/")
    # A trailing slash is preserved as an empty final segment: it matches nothing,
    # so '/tickets/' is not '/tickets'. An empty interior segment is malformed.
    for seg in segments[:-1]:
        if seg == "":
            raise ValueError(f"empty segment in {path!r}")
    return segments


def parse_route(pattern: str) -> list[tuple[str, str | None]]:
    """Turn '/tickets/{id:int}' into [('lit','tickets'), ('param','id')]."""
    out: list[tuple[str, str | None]] = []
    for seg in split_path(pattern):
        if seg.startswith("{") and seg.endswith("}"):
            inner = seg[1:-1]
            name, _, conv = inner.partition(":")
            if not name:
                raise ValueError(f"empty parameter name in {pattern!r}")
            conv = conv or "str"
            if conv not in CONVERTERS:
                raise ValueError(f"unknown converter {conv!r} in {pattern!r}")
            out.append((f"param:{name}", conv))
        elif "{" in seg or "}" in seg:
            raise ValueError(f"bad segment {seg!r} in {pattern!r}")
        else:
            out.append((f"lit:{seg}", None))
    return out


def match(parts: list[tuple[str, str | None]], segments: list[str]) -> dict | None:
    if len(parts) != len(segments):
        return None
    params: dict[str, str] = {}
    for (kind, arg), seg in zip(parts, segments):
        if kind.startswith("lit:"):
            if kind[4:] != seg:
                return None
        else:
            name = kind[6:]
            if not CONVERTERS[arg](seg):
                return None
            if name in params:
                raise ValueError(f"duplicate parameter {name!r}")
            params[name] = seg
    return params


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        die(EXIT_USAGE, "usage: python route.py <input.json>")
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        die(EXIT_INPUT, f"cannot read input: {exc}")
    except json.JSONDecodeError as exc:
        die(EXIT_INPUT, f"invalid JSON: {exc}")

    if not isinstance(data, dict):
        die(EXIT_INPUT, "input must be an object")
    routes = data.get("routes")
    request = data.get("request")
    if not isinstance(routes, list) or not isinstance(request, dict):
        die(EXIT_INPUT, "need 'routes' (list) and 'request' (object)")

    method = request.get("method")
    raw_path = request.get("path")
    if not isinstance(method, str) or not isinstance(raw_path, str):
        die(EXIT_INPUT, "request needs string 'method' and 'path'")
    method = method.upper()
    path = raw_path.split("?", 1)[0]

    parsed: list[list[tuple[str, str | None]]] = []
    for index, route in enumerate(routes):
        if not isinstance(route, dict):
            die(EXIT_INPUT, f"route {index} must be an object")
        r_method = route.get("method")
        r_path = route.get("path")
        if not isinstance(r_method, str) or not isinstance(r_path, str):
            die(EXIT_INPUT, f"route {index} needs string 'method' and 'path'")
        try:
            parsed.append(parse_route(r_path))
        except ValueError as exc:
            die(EXIT_INPUT, str(exc))

    try:
        segments = split_path(path)
    except ValueError as exc:
        die(EXIT_INPUT, str(exc))

    allowed: list[str] = []
    for index, parts in enumerate(parsed):
        try:
            params = match(parts, segments)
        except ValueError as exc:
            die(EXIT_INPUT, str(exc))
        if params is None:
            continue
        r_method = routes[index]["method"].upper()
        if r_method != method:
            allowed.append(r_method)
            continue
        print(json.dumps({"status": 200, "route": index, "params": params},
                         sort_keys=True))
        return 0

    if allowed:
        print(json.dumps({"status": 405, "allow": sorted(set(allowed))},
                         sort_keys=True))
        return 0
    print(json.dumps({"status": 404}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
