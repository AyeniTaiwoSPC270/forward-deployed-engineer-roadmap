#!/usr/bin/env python3
"""Control-flow narrowing over a union type.

Usage:  python narrow.py <input.json>

Input:  {"type": <type>, "guards": [<guard>, ...]}
Output: {"narrowed": <type>, "unreachable": bool}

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
GUARD_KINDS = {"typeof", "equals", "nullish", "not-nullish", "in",
               "discriminant", "truthy", "array", "not"}
TYPEOF_NAMES = {"string", "number", "boolean", "undefined", "object", "function"}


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
        fail(EXIT_INPUT, f"{where}: nested too deeply")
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
            check_type(prop["type"], f"{where}.{key}", depth + 1)
    elif kind == "array":
        check_type(t.get("elem"), f"{where}[]", depth + 1)
    elif kind == "tuple":
        items = t.get("items")
        if not isinstance(items, list):
            fail(EXIT_INPUT, f"{where}: tuple needs items")
        for i, item in enumerate(items):
            check_type(item, f"{where}[{i}]", depth + 1)
    elif kind == "union":
        members = t.get("members")
        if not isinstance(members, list) or not members:
            fail(EXIT_INPUT, f"{where}: union needs members")
        for i, m in enumerate(members):
            check_type(m, f"{where}({i})", depth + 1)
    elif kind == "intersection":
        members = t.get("members")
        if not isinstance(members, list) or not members:
            fail(EXIT_INPUT, f"{where}: intersection needs members")
        for i, m in enumerate(members):
            check_type(m, f"{where}({i})", depth + 1)
    elif kind == "function":
        params = t.get("params")
        if not isinstance(params, list):
            fail(EXIT_INPUT, f"{where}: function needs params")
        for i, p in enumerate(params):
            check_type(p, f"{where}(params)[{i}]", depth + 1)
        check_type(t.get("returns"), f"{where}(returns)", depth + 1)
    elif kind == "param":
        if not isinstance(t.get("name"), str) or not t["name"]:
            fail(EXIT_INPUT, f"{where}: param needs a name")


def check_guard(g, where: str = "guards") -> None:
    if not isinstance(g, dict):
        fail(EXIT_INPUT, f"{where}: expected a guard object")
    kind = g.get("kind")
    if kind not in GUARD_KINDS:
        fail(EXIT_INPUT, f"{where}: unknown guard {kind!r}")
    if kind == "typeof":
        if g.get("value") not in TYPEOF_NAMES:
            fail(EXIT_INPUT, f"{where}: typeof needs one of {sorted(TYPEOF_NAMES)}")
    elif kind == "equals":
        if "value" not in g or literal_prim(g["value"]) is None:
            fail(EXIT_INPUT, f"{where}: equals needs a literal value")
    elif kind == "in":
        if not isinstance(g.get("prop"), str):
            fail(EXIT_INPUT, f"{where}: in needs a prop")
    elif kind == "discriminant":
        if not isinstance(g.get("prop"), str):
            fail(EXIT_INPUT, f"{where}: discriminant needs a prop")
        if "value" not in g or literal_prim(g["value"]) is None:
            fail(EXIT_INPUT, f"{where}: discriminant needs a literal value")
    elif kind == "not":
        check_guard(g.get("guard"), f"{where}.guard")


def normalize(members: list) -> dict:
    flat: list = []
    for m in members:
        if m["kind"] == "never":
            continue
        if m["kind"] == "union":
            flat.extend(m["members"])
        else:
            flat.append(m)
    seen: dict[str, dict] = {}
    for m in flat:
        seen[canonical(m)] = m
    members = [seen[k] for k in sorted(seen)]
    if not members:
        return {"kind": "never"}
    if len(members) == 1:
        return members[0]
    return {"kind": "union", "members": members}


def matches_typeof(m: dict, name: str) -> bool:
    kind = m["kind"]
    if kind == "prim":
        if name == "object":
            return m["name"] == "null"
        return m["name"] == name
    if kind == "literal":
        value = m["value"]
        if name == "object":
            return value is None
        if name == "undefined":
            return False
        return literal_prim(value) == name
    if kind in ("object", "array", "tuple"):
        return name == "object"
    if kind == "function":
        return name == "function"
    return False


def accepts_literal(m: dict, value) -> bool:
    kind = m["kind"]
    if kind == "literal":
        if is_bool(value) or is_bool(m["value"]):
            return is_bool(value) and is_bool(m["value"]) and value == m["value"]
        return m["value"] == value
    if kind == "prim":
        return literal_prim(value) == m["name"]
    if kind == "union":
        return any(accepts_literal(x, value) for x in m["members"])
    if kind == "never":
        return False
    if kind in ("unknown", "any"):
        return True
    return False


def has_prop(m: dict, prop: str) -> bool:
    if m["kind"] == "object":
        return prop in m["props"]
    if m["kind"] == "intersection":
        return any(has_prop(x, prop) for x in m["members"])
    return False


def discriminant_is(m: dict, prop: str, value) -> bool:
    if m["kind"] == "object" and prop in m["props"]:
        return accepts_literal(m["props"][prop]["type"], value)
    if m["kind"] == "intersection":
        return any(discriminant_is(x, prop, value) for x in m["members"])
    return False


def is_falsy_literal(m: dict) -> bool:
    if m["kind"] == "literal":
        value = m["value"]
        return value is None or (is_bool(value) and value is False) or value == 0 or value == ""
    if m["kind"] == "prim":
        return m["name"] in ("null", "undefined")
    return False


def keep(m: dict, g: dict) -> dict | None:
    kind = g["kind"]

    if kind == "typeof":
        if m["kind"] == "unknown":
            return {"kind": "prim", "name": g["value"]} if g["value"] in PRIMS else m
        if m["kind"] == "any":
            return m
        return m if matches_typeof(m, g["value"]) else None

    if kind == "equals":
        return m if accepts_literal(m, g["value"]) else None

    if kind == "nullish":
        return m if m["kind"] in ("prim", "literal") and (
            (m["kind"] == "prim" and m["name"] in ("null", "undefined"))
            or (m["kind"] == "literal" and m["value"] is None)
        ) else None

    if kind == "not-nullish":
        return m if not (
            (m["kind"] == "prim" and m["name"] in ("null", "undefined"))
            or (m["kind"] == "literal" and m["value"] is None)
        ) else None

    if kind == "in":
        return m if has_prop(m, g["prop"]) else None

    if kind == "discriminant":
        return m if discriminant_is(m, g["prop"], g["value"]) else None

    if kind == "truthy":
        if m["kind"] in ("unknown", "any"):
            return m
        return None if is_falsy_literal(m) else m

    if kind == "array":
        return m if m["kind"] in ("array", "tuple") else None

    return None


def leaves(t: dict) -> list:
    if t["kind"] != "union":
        return [t]
    out: list = []
    for m in t["members"]:
        out.extend(leaves(m))
    return out


def narrow(t: dict, g: dict) -> dict:
    if t["kind"] == "never":
        return t
    if g["kind"] == "not":
        inner = narrow(t, g["guard"])
        if t["kind"] == "union":
            kept = {canonical(x) for x in (inner["members"] if inner["kind"] == "union" else [inner])}
            rest = [m for m in t["members"] if canonical(m) not in kept]
            return normalize(rest)
        return t if inner["kind"] == "never" else {"kind": "never"}

    members = leaves(t)
    out = []
    for m in members:
        kept = keep(m, g)
        if kept is not None:
            out.append(kept)
    return normalize(out)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python narrow.py <input.json>", file=sys.stderr)
        return EXIT_USAGE
    try:
        with open(argv[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {argv[0]}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json: {exc}")

    if not isinstance(data, dict) or "type" not in data:
        fail(EXIT_INPUT, 'input must be an object with "type"')
    check_type(data["type"], "type")
    guards = data.get("guards", [])
    if not isinstance(guards, list):
        fail(EXIT_INPUT, '"guards" must be a list')
    for i, g in enumerate(guards):
        check_guard(g, f"guards[{i}]")

    current = data["type"]
    for g in guards:
        current = narrow(current, g)

    print(json.dumps({"narrowed": current, "unreachable": current["kind"] == "never"}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
