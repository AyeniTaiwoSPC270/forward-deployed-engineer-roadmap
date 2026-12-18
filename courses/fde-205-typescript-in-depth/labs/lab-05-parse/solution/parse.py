#!/usr/bin/env python3
"""A runtime parser: schema in, typed value or field errors out.

Usage:  python parse.py <schema.json> <data.json>

stdout: {"ok": true, "value": ...}  (exit 0)
        {"ok": false, "errors": [{"path": "$.a", "code": "..."}]}  (exit 65)

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65

SCHEMA_TYPES = {"string", "integer", "number", "boolean", "null", "array", "object", "union"}


def fail_usage(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(EXIT_USAGE)


def fail_input(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(EXIT_INPUT)


def is_bool(v) -> bool:
    return isinstance(v, bool)


def is_number(v) -> bool:
    return isinstance(v, (int, float)) and not is_bool(v)


def check_schema(s, where: str = "schema", depth: int = 0) -> None:
    if depth > 30:
        fail_input(f"{where}: schema is nested too deeply")
    if not isinstance(s, dict):
        fail_input(f"{where}: expected a schema object")
    kind = s.get("type")
    if kind not in SCHEMA_TYPES:
        fail_input(f"{where}: unknown type {kind!r}")

    for key in ("min", "max"):
        if key in s and not is_number(s[key]):
            fail_input(f"{where}: {key!r} must be a number")
    for key in ("min_length", "max_length", "min_items", "max_items"):
        if key in s:
            if not isinstance(s[key], int) or is_bool(s[key]) or s[key] < 0:
                fail_input(f"{where}: {key!r} must be a non-negative integer")

    if kind == "string" and "enum" in s:
        if not isinstance(s["enum"], list) or not s["enum"]:
            fail_input(f"{where}: 'enum' must be a non-empty list")
        for v in s["enum"]:
            if not isinstance(v, str):
                fail_input(f"{where}: 'enum' values must be strings")
    elif "enum" in s:
        fail_input(f"{where}: 'enum' is only valid for strings")

    if kind == "array":
        check_schema(s.get("items"), f"{where}.items", depth + 1)
    elif kind == "object":
        fields = s.get("fields")
        if not isinstance(fields, dict):
            fail_input(f"{where}: object needs 'fields'")
        for key, sub in fields.items():
            check_schema(sub, f"{where}.{key}", depth + 1)
        optional = s.get("optional", [])
        if not isinstance(optional, list) or not all(isinstance(k, str) for k in optional):
            fail_input(f"{where}: 'optional' must be a list of keys")
        for key in optional:
            if key not in fields:
                fail_input(f"{where}: optional key {key!r} is not a field")
        if "additional" in s and not is_bool(s["additional"]):
            fail_input(f"{where}: 'additional' must be a boolean")
    elif kind == "union":
        of = s.get("of")
        if not isinstance(of, list) or len(of) < 2:
            fail_input(f"{where}: union needs at least two schemas")
        for i, sub in enumerate(of):
            check_schema(sub, f"{where}({i})", depth + 1)


def error(errors: list, path: str, code: str) -> None:
    errors.append({"path": path, "code": code})


def parse(value, schema: dict, path: str, errors: list):
    kind = schema["type"]

    if kind == "string":
        if not isinstance(value, str):
            error(errors, path, "expected-string")
            return None
        if "enum" in schema and value not in schema["enum"]:
            error(errors, path, "enum")
        if "min_length" in schema and len(value) < schema["min_length"]:
            error(errors, path, "min-length")
        if "max_length" in schema and len(value) > schema["max_length"]:
            error(errors, path, "max-length")
        return value

    if kind == "integer":
        if not isinstance(value, int) or is_bool(value):
            error(errors, path, "expected-integer")
            return None
        if "min" in schema and value < schema["min"]:
            error(errors, path, "min")
        if "max" in schema and value > schema["max"]:
            error(errors, path, "max")
        return value

    if kind == "number":
        if not is_number(value):
            error(errors, path, "expected-number")
            return None
        if "min" in schema and value < schema["min"]:
            error(errors, path, "min")
        if "max" in schema and value > schema["max"]:
            error(errors, path, "max")
        return value

    if kind == "boolean":
        if not is_bool(value):
            error(errors, path, "expected-boolean")
            return None
        return value

    if kind == "null":
        if value is not None:
            error(errors, path, "expected-null")
            return None
        return None

    if kind == "array":
        if not isinstance(value, list):
            error(errors, path, "expected-array")
            return None
        if "min_items" in schema and len(value) < schema["min_items"]:
            error(errors, path, "min-items")
        if "max_items" in schema and len(value) > schema["max_items"]:
            error(errors, path, "max-items")
        out = []
        for i, item in enumerate(value):
            out.append(parse(item, schema["items"], f"{path}[{i}]", errors))
        return out

    if kind == "object":
        if not isinstance(value, dict):
            error(errors, path, "expected-object")
            return None
        fields = schema["fields"]
        optional = set(schema.get("optional", []))
        for key, sub in fields.items():
            if key not in value:
                if key not in optional:
                    error(errors, f"{path}.{key}", "missing")
                continue
            parse(value[key], sub, f"{path}.{key}", errors)
        if not schema.get("additional", True):
            for key in value:
                if key not in fields:
                    error(errors, f"{path}.{key}", "unexpected")
        return value

    # union
    for sub in schema["of"]:
        local: list = []
        result = parse(value, sub, path, local)
        if not local:
            return result
    error(errors, path, "union")
    return None


def load(path: str, what: str):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except OSError as exc:
        fail_input(f"cannot read {what} {path}: {exc}")
    except json.JSONDecodeError as exc:
        fail_input(f"invalid json in {what} {path}: {exc}")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        fail_usage("usage: python parse.py <schema.json> <data.json>")

    schema = load(argv[0], "schema")
    check_schema(schema)
    data = load(argv[1], "data")

    errors: list = []
    value = parse(data, schema, "$", errors)

    if errors:
        errors.sort(key=lambda e: (e["path"], e["code"]))
        print(json.dumps({"ok": False, "errors": errors}))
        print(f"error: {len(errors)} field error(s)", file=sys.stderr)
        return EXIT_INPUT

    print(json.dumps({"ok": True, "value": value}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
