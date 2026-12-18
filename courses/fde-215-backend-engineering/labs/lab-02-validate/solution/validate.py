#!/usr/bin/env python3
"""Validation at the boundary: schema + body -> typed value or field errors.

Usage:  python validate.py <input.json>
Input:  {"schema": <node>, "body": <json value>}
Output: {"ok": true,  "value": <validated>, "errors": []}
        {"ok": false, "value": null, "errors": [{"loc": [...], "type": "...", "msg": "..."}]}

Exit codes: 0 validated, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import re
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65

TYPES = {"object", "array", "string", "integer", "number", "boolean"}


def die(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def is_bool(value) -> bool:
    return isinstance(value, bool)


def type_ok(kind: str, value) -> bool:
    if kind == "object":
        return isinstance(value, dict)
    if kind == "array":
        return isinstance(value, list)
    if kind == "string":
        return isinstance(value, str)
    if kind == "boolean":
        return is_bool(value)
    if kind == "integer":
        return isinstance(value, int) and not is_bool(value)
    if kind == "number":
        return isinstance(value, (int, float)) and not is_bool(value)
    return False


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def error(loc: list, kind: str, msg: str) -> dict:
    return {"loc": loc, "type": kind, "msg": msg}


def validate(node: dict, value, loc: list, errors: list):
    """Return the validated value; append to `errors` on failure."""
    kind = node["type"]

    if value is None:
        if node.get("nullable"):
            return None
        errors.append(error(loc, f"{kind}_type", f"Input should be a valid {kind}"))
        return None

    if not type_ok(kind, value):
        errors.append(error(loc, f"{kind}_type", f"Input should be a valid {kind}"))
        return None

    if "enum" in node:
        allowed = {canonical(v) for v in node["enum"]}
        if canonical(value) not in allowed:
            errors.append(error(loc, "enum", "Input should be one of the allowed values"))
            return None

    if kind == "string":
        size = len(value)
        if "min_length" in node and size < node["min_length"]:
            errors.append(error(
                loc, "min_length",
                f"String should have at least {node['min_length']} characters"))
        if "max_length" in node and size > node["max_length"]:
            errors.append(error(
                loc, "max_length",
                f"String should have at most {node['max_length']} characters"))
        if "pattern" in node and re.fullmatch(node["pattern"], value) is None:
            errors.append(error(
                loc, "pattern", f"String should match pattern '{node['pattern']}'"))
        return value

    if kind in ("integer", "number"):
        if "ge" in node and value < node["ge"]:
            errors.append(error(
                loc, "ge", f"Input should be greater than or equal to {node['ge']}"))
        if "le" in node and value > node["le"]:
            errors.append(error(
                loc, "le", f"Input should be less than or equal to {node['le']}"))
        return value

    if kind == "boolean":
        return value

    if kind == "array":
        items = node.get("items")
        out = []
        if items is not None:
            for index, item in enumerate(value):
                out.append(validate(items, item, [*loc, str(index)], errors))
        else:
            out = list(value)
        if "min_items" in node and len(value) < node["min_items"]:
            errors.append(error(
                loc, "min_items",
                f"List should have at least {node['min_items']} items"))
        if "max_items" in node and len(value) > node["max_items"]:
            errors.append(error(
                loc, "max_items",
                f"List should have at most {node['max_items']} items"))
        return out

    # object
    fields = node.get("fields", {})
    required = set(node.get("required", []))
    extra = node.get("extra", "forbid")
    out = {}
    for name, child in fields.items():
        if name not in value:
            if name in required:
                errors.append(error([*loc, name], "missing", "Field required"))
            continue
        out[name] = validate(child, value[name], [*loc, name], errors)
    if extra == "forbid":
        for name in value:
            if name not in fields:
                errors.append(error(
                    [*loc, name], "extra_forbidden",
                    "Extra inputs are not permitted"))
    return out


def check_schema(node, path: str) -> None:
    if not isinstance(node, dict):
        die(EXIT_INPUT, f"schema node at {path} must be an object")
    kind = node.get("type")
    if kind not in TYPES:
        die(EXIT_INPUT, f"unknown type {kind!r} at {path}")
    if "pattern" in node:
        try:
            re.compile(node["pattern"])
        except re.error as exc:
            die(EXIT_INPUT, f"bad pattern at {path}: {exc}")
    if kind == "object":
        fields = node.get("fields", {})
        if not isinstance(fields, dict):
            die(EXIT_INPUT, f"'fields' at {path} must be an object")
        for name, child in fields.items():
            check_schema(child, f"{path}.{name}")
        required = node.get("required", [])
        if not isinstance(required, list) or any(
                not isinstance(x, str) for x in required):
            die(EXIT_INPUT, f"'required' at {path} must be a list of strings")
    if kind == "array" and "items" in node:
        check_schema(node["items"], f"{path}[]")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        die(EXIT_USAGE, "usage: python validate.py <input.json>")
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        die(EXIT_INPUT, f"cannot read input: {exc}")
    except json.JSONDecodeError as exc:
        die(EXIT_INPUT, f"invalid JSON: {exc}")

    if not isinstance(data, dict) or "schema" not in data or "body" not in data:
        die(EXIT_INPUT, "need 'schema' and 'body'")
    check_schema(data["schema"], "$")

    errors: list[dict] = []
    value = validate(data["schema"], data["body"], [], errors)
    if errors:
        print(json.dumps({"ok": False, "value": None, "errors": errors},
                         sort_keys=True))
    else:
        print(json.dumps({"ok": True, "value": value, "errors": []},
                         sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
