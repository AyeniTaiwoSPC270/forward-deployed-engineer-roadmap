#!/usr/bin/env python3
"""Generic inference with constraints.

Usage:  python infer.py <input.json>

Input:  {"signature": {"typeParams": [...], "params": [...], "returns": T},
         "args": [T, ...]}
Output: {"ok": bool, "typeArgs": {...}, "returnType": T|null,
         "errors": [{"code": str, "param": str|null}]}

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


def assignable(s, t) -> bool:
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


def mentions(t, name: str) -> bool:
    if t["kind"] == "param":
        return t["name"] == name
    if t["kind"] in ("union", "intersection"):
        return any(mentions(m, name) for m in t["members"])
    if t["kind"] == "object":
        return any(mentions(p["type"], name) for p in t["props"].values())
    if t["kind"] == "array":
        return mentions(t["elem"], name)
    if t["kind"] == "tuple":
        return any(mentions(i, name) for i in t["items"])
    if t["kind"] == "function":
        return any(mentions(p, name) for p in t["params"]) or mentions(t["returns"], name)
    return False


def first_param(t) -> str | None:
    if t["kind"] == "param":
        return t["name"]
    if t["kind"] in ("union", "intersection"):
        for m in t["members"]:
            found = first_param(m)
            if found:
                return found
    if t["kind"] == "object":
        for p in t["props"].values():
            found = first_param(p["type"])
            if found:
                return found
    if t["kind"] == "array":
        return first_param(t["elem"])
    if t["kind"] == "tuple":
        for i in t["items"]:
            found = first_param(i)
            if found:
                return found
    if t["kind"] == "function":
        for p in t["params"]:
            found = first_param(p)
            if found:
                return found
        return first_param(t["returns"])
    return None


def param_names(t: dict, out: set[str]) -> set[str]:
    if t["kind"] == "param":
        out.add(t["name"])
    elif t["kind"] in ("union", "intersection"):
        for m in t["members"]:
            param_names(m, out)
    elif t["kind"] == "object":
        for p in t["props"].values():
            param_names(p["type"], out)
    elif t["kind"] == "array":
        param_names(t["elem"], out)
    elif t["kind"] == "tuple":
        for i in t["items"]:
            param_names(i, out)
    elif t["kind"] == "function":
        for p in t["params"]:
            param_names(p, out)
        param_names(t["returns"], out)
    return out


class Bindings:
    def __init__(self, names: set[str]):
        self.names = names
        self.values: dict[str, dict] = {}
        self.errors: list[dict] = []

    def bind(self, name: str, value: dict) -> None:
        if name in self.values:
            prev = self.values[name]
            if prev["kind"] == "literal" and value["kind"] == "literal":
                if literal_prim(prev["value"]) == literal_prim(value["value"]):
                    self.values[name] = {"kind": "prim", "name": literal_prim(prev["value"])}
                    return
            if canonical(prev) != canonical(value):
                if assignable(value, prev) or assignable(prev, value):
                    return
                self.errors.append({"code": "conflict", "param": name})
            return
        self.values[name] = value

    def error(self, code: str, param: str | None) -> None:
        self.errors.append({"code": code, "param": param})


def unify(pattern: dict, arg: dict, b: Bindings) -> None:
    kind = pattern["kind"]

    if kind == "param":
        if pattern["name"] not in b.names:
            b.error("unknown-param", pattern["name"])
            return
        b.bind(pattern["name"], arg)
        return

    if kind == "object":
        if arg["kind"] != "object":
            b.error("argument", first_param(pattern))
            return
        for key, prop in pattern["props"].items():
            if key not in arg["props"]:
                if not prop.get("optional", False):
                    b.error("argument", first_param(prop["type"]))
                continue
            unify(prop["type"], arg["props"][key]["type"], b)
        return

    if kind == "array":
        if arg["kind"] == "array":
            unify(pattern["elem"], arg["elem"], b)
        elif arg["kind"] == "tuple":
            for item in arg["items"]:
                unify(pattern["elem"], item, b)
        else:
            b.error("argument", first_param(pattern))
        return

    if kind == "function":
        if arg["kind"] != "function" or len(arg["params"]) != len(pattern["params"]):
            b.error("argument", first_param(pattern))
            return
        for p, a in zip(pattern["params"], arg["params"]):
            unify(p, a, b)
        unify(pattern["returns"], arg["returns"], b)
        return

    if kind in ("union", "intersection"):
        if not assignable(arg, pattern):
            b.error("argument", first_param(pattern))
        return

    if not assignable(arg, pattern):
        b.error("argument", first_param(pattern))


def substitute(t: dict, values: dict[str, dict]) -> dict:
    kind = t["kind"]
    if kind == "param":
        return values[t["name"]]
    out = dict(t)
    if kind == "object":
        out["props"] = {k: {**p, "type": substitute(p["type"], values)}
                        for k, p in t["props"].items()}
    elif kind == "array":
        out["elem"] = substitute(t["elem"], values)
    elif kind == "tuple":
        out["items"] = [substitute(i, values) for i in t["items"]]
    elif kind in ("union", "intersection"):
        out["members"] = [substitute(m, values) for m in t["members"]]
    elif kind == "function":
        out["params"] = [substitute(p, values) for p in t["params"]]
        out["returns"] = substitute(t["returns"], values)
    return out


def is_literal_ish(t: dict) -> bool:
    if t["kind"] == "literal":
        return True
    if t["kind"] == "union":
        return all(m["kind"] == "literal" for m in t["members"])
    return False


def widen(value: dict, constraint: dict | None) -> dict:
    if value["kind"] != "literal":
        return value
    if constraint is not None and is_literal_ish(constraint):
        return value
    name = literal_prim(value["value"])
    return {"kind": "prim", "name": name}


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python infer.py <input.json>", file=sys.stderr)
        return EXIT_USAGE
    try:
        with open(argv[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {argv[0]}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json: {exc}")

    if not isinstance(data, dict) or "signature" not in data:
        fail(EXIT_INPUT, 'input must contain "signature"')
    sig = data["signature"]
    if not isinstance(sig, dict):
        fail(EXIT_INPUT, '"signature" must be an object')

    tp = sig.get("typeParams", [])
    if not isinstance(tp, list):
        fail(EXIT_INPUT, '"typeParams" must be a list')
    constraints: dict[str, dict | None] = {}
    for i, p in enumerate(tp):
        if not isinstance(p, dict) or not isinstance(p.get("name"), str) or not p["name"]:
            fail(EXIT_INPUT, f"typeParams[{i}] needs a name")
        if p["name"] in constraints:
            fail(EXIT_INPUT, f"typeParams[{i}]: duplicate {p['name']!r}")
        if p.get("constraint") is not None:
            check_type(p["constraint"], f"typeParams[{i}].constraint")
        constraints[p["name"]] = p.get("constraint")

    params = sig.get("params")
    if not isinstance(params, list):
        fail(EXIT_INPUT, '"params" must be a list')
    for i, p in enumerate(params):
        check_type(p, f"params[{i}]")
    check_type(sig.get("returns"), "returns")

    args = data.get("args")
    if not isinstance(args, list):
        fail(EXIT_INPUT, '"args" must be a list')
    for i, a in enumerate(args):
        check_type(a, f"args[{i}]")

    declared = set(constraints)
    referenced: set[str] = set()
    for i, p in enumerate(params):
        param_names(p, referenced)
    param_names(sig["returns"], referenced)
    unknown = sorted(referenced - declared)
    if unknown:
        fail(EXIT_INPUT, f"undeclared type parameter {unknown[0]!r}")

    if len(args) != len(params):
        result = {"ok": False, "typeArgs": {}, "returnType": None,
                  "errors": [{"code": "arity", "param": None}]}
        print(json.dumps(result))
        return 0

    b = Bindings(set(constraints))
    for pattern, arg in zip(params, args):
        unify(pattern, arg, b)

    values: dict[str, dict] = {}
    for name in constraints:
        if name in b.values:
            values[name] = widen(b.values[name], constraints[name])

    for name, constraint in constraints.items():
        if name in values and constraint is not None:
            if not assignable(values[name], constraint):
                b.error("constraint", name)

    for name in constraints:
        if name not in values:
            b.error("cannot-infer", name)

    if b.errors:
        print(json.dumps({"ok": False, "typeArgs": values, "returnType": None,
                          "errors": b.errors}))
        return 0

    return_type = substitute(sig["returns"], values)
    print(json.dumps({"ok": True, "typeArgs": values, "returnType": return_type,
                      "errors": []}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
