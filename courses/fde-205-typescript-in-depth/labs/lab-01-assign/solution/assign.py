#!/usr/bin/env python3
"""Structural assignability, as TypeScript defines it.

Usage:  python assign.py <input.json>

Input:  {"source": <type>, "target": <type>}
Output: {"assignable": bool, "reason": str, "path": str}

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65

PRIMS = {"string", "number", "boolean", "null", "undefined"}
KINDS = {"prim", "literal", "object", "array", "tuple", "union",
         "intersection", "function", "never", "unknown", "any", "param"}


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def canonical(t) -> str:
    return json.dumps(t, sort_keys=True, separators=(",", ":"))


def is_bool(v) -> bool:
    return isinstance(v, bool)


def literal_prim(value) -> str | None:
    if is_bool(value):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    if value is None:
        return "null"
    return None


def check_type(t, where: str = "type", depth: int = 0) -> None:
    if depth > 40:
        fail(EXIT_INPUT, f"{where}: type is nested too deeply")
    if not isinstance(t, dict):
        fail(EXIT_INPUT, f"{where}: expected a type object")
    kind = t.get("kind")
    if kind not in KINDS:
        fail(EXIT_INPUT, f"{where}: unknown kind {kind!r}")

    if kind == "prim":
        if t.get("name") not in PRIMS:
            fail(EXIT_INPUT, f"{where}: bad primitive {t.get('name')!r}")
    elif kind == "literal":
        if "value" not in t or literal_prim(t["value"]) is None:
            fail(EXIT_INPUT, f"{where}: bad literal value")
    elif kind == "object":
        props = t.get("props")
        if not isinstance(props, dict):
            fail(EXIT_INPUT, f"{where}: object needs props")
        for key, prop in props.items():
            if not isinstance(prop, dict) or not isinstance(prop.get("type"), dict):
                fail(EXIT_INPUT, f"{where}: property {key!r} needs a type")
            if not is_bool(prop.get("optional", False)):
                fail(EXIT_INPUT, f"{where}: property {key!r} optional must be a boolean")
            check_type(prop["type"], f"{where}.{key}", depth + 1)
    elif kind == "array":
        check_type(t.get("elem"), f"{where}[]", depth + 1)
    elif kind == "tuple":
        items = t.get("items")
        if not isinstance(items, list):
            fail(EXIT_INPUT, f"{where}: tuple needs items")
        for i, item in enumerate(items):
            check_type(item, f"{where}[{i}]", depth + 1)
    elif kind in ("union", "intersection"):
        members = t.get("members")
        if not isinstance(members, list) or not members:
            fail(EXIT_INPUT, f"{where}: {kind} needs members")
        for i, m in enumerate(members):
            check_type(m, f"{where}({i})", depth + 1)
    elif kind == "function":
        params = t.get("params")
        if not isinstance(params, list):
            fail(EXIT_INPUT, f"{where}: function needs params")
        for i, p in enumerate(params):
            check_type(p, f"{where}(params)[{i}]", depth + 1)
        check_type(t.get("returns"), f"{where}(returns)", depth + 1)
        if "method" in t and not is_bool(t["method"]):
            fail(EXIT_INPUT, f"{where}: method must be a boolean")


def assignable(src, tgt, path: str = "$") -> tuple[bool, str, str]:
    sk, tk = src["kind"], tgt["kind"]

    if sk == "any" or tk == "any":
        return True, "any", path
    if sk == "never":
        return True, "never", path
    if tk == "never":
        return False, "never", path
    if tk == "unknown":
        return True, "unknown", path
    if sk == "unknown":
        return False, "unknown", path

    if tk == "union":
        for m in tgt["members"]:
            ok, _, _ = assignable(src, m, path)
            if ok:
                return True, "union", path
        return False, "union", path

    if sk == "union":
        for m in src["members"]:
            ok, reason, sub = assignable(m, tgt, path)
            if not ok:
                return False, reason, sub
        return True, "union", path

    if tk == "intersection":
        for m in tgt["members"]:
            ok, reason, sub = assignable(src, m, path)
            if not ok:
                return False, reason, sub
        return True, "intersection", path

    if sk == "intersection":
        for m in src["members"]:
            ok, _, _ = assignable(m, tgt, path)
            if ok:
                return True, "intersection", path
        return False, "intersection", path

    if sk == "prim" and tk == "prim":
        return (True, "primitive", path) if src["name"] == tgt["name"] else (False, "primitive", path)

    if sk == "literal" and tk == "prim":
        return (True, "literal", path) if literal_prim(src["value"]) == tgt["name"] else (False, "literal", path)

    if sk == "prim" and tk == "literal":
        return False, "literal", path

    if sk == "literal" and tk == "literal":
        if is_bool(src["value"]) != is_bool(tgt["value"]):
            return False, "literal", path
        return (True, "literal", path) if src["value"] == tgt["value"] else (False, "literal", path)

    if tk == "object":
        if sk != "object":
            return False, "object", path
        for key, prop in tgt["props"].items():
            if key not in src["props"]:
                if prop.get("optional", False):
                    continue
                return False, "object-missing", f"{path}.{key}"
            ok, reason, sub = assignable(src["props"][key]["type"], prop["type"], f"{path}.{key}")
            if not ok:
                return False, reason, sub
        return True, "object", path

    if sk == "object" and tk != "object":
        return False, "object", path

    if tk == "array":
        if sk == "array":
            ok, reason, sub = assignable(src["elem"], tgt["elem"], f"{path}[]")
            return (True, "array", path) if ok else (False, reason, sub)
        if sk == "tuple":
            for item in src["items"]:
                ok, reason, sub = assignable(item, tgt["elem"], f"{path}[]")
                if not ok:
                    return False, reason, sub
            return True, "array", path
        return False, "array", path

    if tk == "tuple":
        if sk != "tuple":
            return False, "tuple", path
        if len(src["items"]) != len(tgt["items"]):
            return False, "tuple-length", path
        for i, (a, b) in enumerate(zip(src["items"], tgt["items"])):
            ok, reason, sub = assignable(a, b, f"{path}[{i}]")
            if not ok:
                return False, reason, sub
        return True, "tuple", path

    if tk == "function":
        if sk != "function":
            return False, "function", path
        if len(src["params"]) != len(tgt["params"]):
            return False, "function-params", f"{path}()"
        for i, (s, t) in enumerate(zip(src["params"], tgt["params"])):
            if tgt.get("method") or src.get("method"):
                forward, _, _ = assignable(s, t)
                backward, _, _ = assignable(t, s)
                ok = forward or backward
            else:
                ok, _, _ = assignable(t, s)
            if not ok:
                return False, "function-params", f"{path}()"
        ok, reason, sub = assignable(src["returns"], tgt["returns"], f"{path}()")
        if not ok:
            return False, "function-returns", sub
        return True, "function", path

    return False, "primitive", path


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python assign.py <input.json>", file=sys.stderr)
        return EXIT_USAGE
    try:
        with open(argv[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {argv[0]}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json: {exc}")

    if not isinstance(data, dict) or "source" not in data or "target" not in data:
        fail(EXIT_INPUT, 'input must be an object with "source" and "target"')
    check_type(data["source"], "source")
    check_type(data["target"], "target")

    ok, reason, path = assignable(data["source"], data["target"])
    print(json.dumps({"assignable": ok, "reason": reason, "path": path}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
