#!/usr/bin/env python3
"""Mapped and conditional type operations, evaluated.

Usage:  python typemap.py <input.json>

Input:  {"type": <type>, "ops": [<op>, ...]}
Output: {"result": <type>}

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
OPS = {"partial", "required", "pick", "omit", "keyof", "index",
       "conditional", "exclude"}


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


def check_type(t, where: str, depth: int = 0) -> None:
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
    elif kind == "param":
        if not isinstance(t.get("name"), str) or not t["name"]:
            fail(EXIT_INPUT, f"{where}: param needs a name")


def assignable(s: dict, t: dict) -> bool:
    sk, tk = s["kind"], t["kind"]
    if sk == "any" or tk == "any":
        return True
    if sk == "never":
        return True
    if tk == "never":
        return False
    if tk == "unknown":
        return True
    if sk == "unknown":
        return False
    if tk == "union":
        return any(assignable(s, m) for m in t["members"])
    if sk == "union":
        return all(assignable(m, t) for m in s["members"])
    if tk == "intersection":
        return all(assignable(s, m) for m in t["members"])
    if sk == "intersection":
        return any(assignable(m, t) for m in s["members"])
    if sk == "prim" and tk == "prim":
        return s["name"] == t["name"]
    if sk == "literal" and tk == "prim":
        return literal_prim(s["value"]) == t["name"]
    if sk == "prim" and tk == "literal":
        return False
    if sk == "literal" and tk == "literal":
        if is_bool(s["value"]) or is_bool(t["value"]):
            return is_bool(s["value"]) and is_bool(t["value"]) and s["value"] == t["value"]
        return s["value"] == t["value"]
    if tk == "object":
        if sk != "object":
            return False
        for key, prop in t["props"].items():
            if key not in s["props"]:
                if prop.get("optional", False):
                    continue
                return False
            if not assignable(s["props"][key]["type"], prop["type"]):
                return False
        return True
    if sk == "object":
        return False
    if tk == "array":
        if sk == "array":
            return assignable(s["elem"], t["elem"])
        if sk == "tuple":
            return all(assignable(i, t["elem"]) for i in s["items"])
        return False
    if tk == "tuple":
        if sk != "tuple" or len(s["items"]) != len(t["items"]):
            return False
        return all(assignable(a, b) for a, b in zip(s["items"], t["items"]))
    if tk == "function":
        if sk != "function" or len(s["params"]) != len(t["params"]):
            return False
        if not all(assignable(tp, sp) for sp, tp in zip(s["params"], t["params"])):
            return False
        return assignable(s["returns"], t["returns"])
    return False


def normalize(members: list) -> dict:
    flat: list = []
    for m in members:
        if m["kind"] == "never":
            continue
        if m["kind"] == "union":
            flat.extend(m["members"])
        else:
            flat.append(m)
    seen = {canonical(m): m for m in flat}
    keys = sorted(seen)
    if not keys:
        return {"kind": "never"}
    if len(keys) == 1:
        return seen[keys[0]]
    return {"kind": "union", "members": [seen[k] for k in keys]}


def object_op(t: dict, where: str) -> dict:
    if t["kind"] != "object":
        fail(EXIT_INPUT, f"{where}: expected an object type, got {t['kind']}")
    return t


def op_partial(t: dict, optional: bool) -> dict:
    t = object_op(t, "partial/required")
    props = {k: {**v, "optional": optional} for k, v in t["props"].items()}
    return {"kind": "object", "props": props}


def key_list(op: dict, name: str) -> list[str]:
    keys = op.get("keys")
    if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
        fail(EXIT_INPUT, f'"{name}" needs a list of string keys')
    return keys


def op_pick(t: dict, keys: list[str]) -> dict:
    t = object_op(t, "pick")
    for key in keys:
        if key not in t["props"]:
            fail(EXIT_INPUT, f"pick: no property {key!r}")
    return {"kind": "object", "props": {k: t["props"][k] for k in keys}}


def op_omit(t: dict, keys: list[str]) -> dict:
    t = object_op(t, "omit")
    return {"kind": "object", "props": {k: v for k, v in t["props"].items() if k not in keys}}


def op_keyof(t: dict) -> dict:
    t = object_op(t, "keyof")
    return normalize([{"kind": "literal", "value": k} for k in t["props"]])


def op_index(t: dict, key: str) -> dict:
    if t["kind"] == "union":
        return normalize([op_index(m, key) for m in t["members"]])
    t = object_op(t, "index")
    if key not in t["props"]:
        fail(EXIT_INPUT, f"index: no property {key!r}")
    return t["props"][key]["type"]


def apply_op(t: dict, op: dict, index: int) -> dict:
    if not isinstance(op, dict):
        fail(EXIT_INPUT, f"ops[{index}]: expected an object")
    name = op.get("op")
    if name not in OPS:
        fail(EXIT_INPUT, f"ops[{index}]: unknown op {name!r}")

    if name == "partial":
        return op_partial(t, True)
    if name == "required":
        return op_partial(t, False)
    if name == "pick":
        return op_pick(t, key_list(op, "pick"))
    if name == "omit":
        return op_omit(t, key_list(op, "omit"))
    if name == "keyof":
        return op_keyof(t)
    if name == "index":
        key = op.get("key")
        if not isinstance(key, str):
            fail(EXIT_INPUT, f'ops[{index}]: "index" needs a string key')
        return op_index(t, key)
    if name == "exclude":
        if "type" not in op:
            fail(EXIT_INPUT, f'ops[{index}]: "exclude" needs a type')
        check_type(op["type"], f"ops[{index}].type")
        members = t["members"] if t["kind"] == "union" else [t]
        kept = [m for m in members if not assignable(m, op["type"])]
        return normalize(kept)

    if "extends" not in op or "then" not in op or "else" not in op:
        fail(EXIT_INPUT, f'ops[{index}]: "conditional" needs extends, then and else')
    check_type(op["extends"], f"ops[{index}].extends")
    check_type(op["then"], f"ops[{index}].then")
    check_type(op["else"], f"ops[{index}].else")
    return op["then"] if assignable(t, op["extends"]) else op["else"]


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python typemap.py <input.json>", file=sys.stderr)
        return EXIT_USAGE
    try:
        with open(argv[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {argv[0]}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json: {exc}")

    if not isinstance(data, dict) or "type" not in data:
        fail(EXIT_INPUT, 'input must contain "type"')
    check_type(data["type"], "type")
    ops = data.get("ops", [])
    if not isinstance(ops, list):
        fail(EXIT_INPUT, '"ops" must be a list')

    current = data["type"]
    for i, op in enumerate(ops):
        current = apply_op(current, op, i)

    print(json.dumps({"result": current}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
