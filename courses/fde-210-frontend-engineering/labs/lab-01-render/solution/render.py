#!/usr/bin/env python3
"""Render an element tree to HTML, the way a server renderer would.

Usage:  python render.py <input.json>

Input:  {"components": {"Card": <element>}, "element": <element>}
Output: {"html": "..."}

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "source", "track", "wbr"}
ATTR_NAME = {"className": "class", "htmlFor": "for", "tabIndex": "tabindex"}


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def escape_text(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def escape_attr(value: str) -> str:
    return escape_text(value).replace('"', "&quot;")


def check_element(e, where: str, components: dict, depth: int = 0) -> None:
    if depth > 40:
        fail(EXIT_INPUT, f"{where}: nested too deeply")
    if not isinstance(e, dict):
        fail(EXIT_INPUT, f"{where}: expected an element object")
    if "$ref" in e:
        if not isinstance(e["$ref"], str) or not e["$ref"]:
            fail(EXIT_INPUT, f"{where}: $ref must be a prop name")
        return
    t = e.get("type")
    if isinstance(t, str):
        if not t or any(c.isspace() for c in t):
            fail(EXIT_INPUT, f"{where}: bad tag {t!r}")
        if t in components:
            fail(EXIT_INPUT, f"{where}: {t!r} is a component; use {{\"component\": ...}}")
    elif isinstance(t, dict) and isinstance(t.get("component"), str):
        if t["component"] not in components:
            fail(EXIT_INPUT, f"{where}: unknown component {t['component']!r}")
    else:
        fail(EXIT_INPUT, f"{where}: type must be a tag string or a component reference")

    props = e.get("props", {})
    if not isinstance(props, dict):
        fail(EXIT_INPUT, f"{where}: props must be an object")
    for key in props:
        if not isinstance(key, str) or not key:
            fail(EXIT_INPUT, f"{where}: bad prop name")
        if key == "children":
            fail(EXIT_INPUT, f"{where}: use the children field, not a children prop")

    children = e.get("children", [])
    if not isinstance(children, list):
        fail(EXIT_INPUT, f"{where}: children must be a list")
    for i, child in enumerate(children):
        if isinstance(child, (str, int, float)) and not isinstance(child, bool):
            continue
        if child is None or child is False:
            continue
        check_element(child, f"{where}.children[{i}]", components, depth + 1)


def resolve_props(e: dict) -> dict:
    props = dict(e.get("props", {}))
    props["children"] = e.get("children", [])
    return props


def substitute(node, props: dict, components: dict):
    if isinstance(node, dict):
        if "$ref" in node:
            name = node["$ref"]
            if name not in props:
                fail(EXIT_INPUT, f"unknown prop reference {name!r}")
            return props[name]
        out = {k: substitute(v, props, components) for k, v in node.items()}
        return out
    if isinstance(node, list):
        return [substitute(v, props, components) for v in node]
    return node


def flatten(children):
    for child in children:
        if isinstance(child, list):
            yield from flatten(child)
        else:
            yield child


def render_children(children, components: dict) -> str:
    parts = []
    for child in flatten(children):
        if child is None or child is False:
            continue
        if isinstance(child, bool):
            fail(EXIT_INPUT, "a boolean child is not renderable")
        if isinstance(child, (str, int, float)):
            parts.append(escape_text(str(child)))
        else:
            parts.append(render_element(child, components))
    return "".join(parts)


def render_element(e: dict, components: dict) -> str:
    t = e["type"]

    if isinstance(t, dict):
        name = t["component"]
        template = components[name]
        props = resolve_props(e)
        expanded = substitute(template, props, components)
        if isinstance(expanded, list):
            return render_children(expanded, components)
        if isinstance(expanded, (str, int, float)):
            return escape_text(str(expanded))
        return render_element(expanded, components)

    tag = t
    props = e.get("props", {})
    children = e.get("children", [])

    attrs = []
    for key, value in props.items():
        if value is None or value is False:
            continue
        name = ATTR_NAME.get(key, key)
        if value is True:
            attrs.append(name)
        elif isinstance(value, (str, int, float)):
            attrs.append(f'{name}="{escape_attr(str(value))}"')
        else:
            fail(EXIT_INPUT, f"prop {key!r} cannot be rendered as an attribute")
    attr_text = (" " + " ".join(attrs)) if attrs else ""

    if tag in VOID:
        if children:
            fail(EXIT_INPUT, f"<{tag}> is a void element and cannot have children")
        return f"<{tag}{attr_text}>"

    return f"<{tag}{attr_text}>{render_children(children, components)}</{tag}>"


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python render.py <input.json>", file=sys.stderr)
        return EXIT_USAGE
    try:
        with open(argv[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {argv[0]}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json: {exc}")

    if not isinstance(data, dict) or "element" not in data:
        fail(EXIT_INPUT, 'input must contain "element"')
    components = data.get("components", {})
    if not isinstance(components, dict):
        fail(EXIT_INPUT, '"components" must be an object')

    for name, template in components.items():
        check_element(template, f"components.{name}", components)
    check_element(data["element"], "element", components)

    print(json.dumps({"html": render_element(data["element"], components)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
