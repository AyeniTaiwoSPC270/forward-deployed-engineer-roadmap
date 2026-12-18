#!/usr/bin/env python3
"""Render a semantic HTML page from a JSON description.

Usage:  python render.py <data.json> <out.html>

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys
from html import escape

EXIT_USAGE = 64
EXIT_INPUT = 65


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def text(value, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(EXIT_INPUT, f'"{field}" must be a non-empty string')
    return value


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


def slug(value: str) -> str:
    cleaned = [c.lower() if c.isalnum() else "-" for c in value]
    out = "".join(cleaned)
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-") or "field"


def render(data: dict) -> str:
    title = text(data.get("title"), "title")
    lang = text(data.get("lang"), "lang")
    heading = text(data.get("heading"), "heading")
    intro = text(data.get("intro"), "intro")

    items = data.get("items", [])
    if not isinstance(items, list):
        fail(EXIT_INPUT, '"items" must be a list')

    images = data.get("images", [])
    if not isinstance(images, list):
        fail(EXIT_INPUT, '"images" must be a list')

    form = data.get("form")
    fields = []
    action = None
    if form is not None:
        if not isinstance(form, dict):
            fail(EXIT_INPUT, '"form" must be an object')
        action = text(form.get("action"), "form.action")
        fields = form.get("fields")
        if not isinstance(fields, list) or not fields:
            fail(EXIT_INPUT, '"form.fields" must be a non-empty list')

    lines = [
        "<!doctype html>",
        f'<html lang="{escape(lang)}">',
        "<head>",
        '  <meta charset="utf-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1">',
        f"  <title>{escape(title)}</title>",
        '  <link rel="stylesheet" href="/styles.css">',
        '  <script src="/app.js" defer></script>',
        "</head>",
        "<body>",
        '  <a class="skip" href="#main">Skip to content</a>',
        "  <header>",
        f"    <p>{escape(data.get('site', title))}</p>",
        "  </header>",
        '  <main id="main">',
        f"    <h1>{escape(heading)}</h1>",
        f"    <p>{escape(intro)}</p>",
    ]

    if items:
        lines.append('    <ul class="items">')
        for index, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                fail(EXIT_INPUT, "each item must be an object")
            name = text(item.get("name"), f"items[{index}].name")
            href = text(item.get("href"), f"items[{index}].href")
            lines.append(f'      <li><a href="{escape(href, quote=True)}">{escape(name)}</a></li>')
        lines.append("    </ul>")

    if images:
        lines.append('    <div class="images">')
        for index, image in enumerate(images, start=1):
            if not isinstance(image, dict):
                fail(EXIT_INPUT, "each image must be an object")
            src = text(image.get("src"), f"images[{index}].src")
            if "alt" not in image:
                fail(EXIT_INPUT, f'images[{index}] needs an "alt" (empty is allowed)')
            alt = image["alt"]
            if not isinstance(alt, str):
                fail(EXIT_INPUT, f"images[{index}].alt must be a string")
            width = image.get("width")
            height = image.get("height")
            dims = ""
            if isinstance(width, int) and isinstance(height, int):
                dims = f' width="{width}" height="{height}"'
            lines.append(
                f'      <img src="{escape(src, quote=True)}" alt="{escape(alt, quote=True)}"{dims}>'
            )
        lines.append("    </div>")

    if form is not None:
        lines.append(f'    <form action="{escape(action, quote=True)}" method="post">')
        for index, field in enumerate(fields, start=1):
            if not isinstance(field, dict):
                fail(EXIT_INPUT, "each field must be an object")
            name = text(field.get("name"), f"form.fields[{index}].name")
            label = text(field.get("label"), f"form.fields[{index}].label")
            kind = field.get("type", "text")
            if not isinstance(kind, str):
                fail(EXIT_INPUT, f"form.fields[{index}].type must be a string")
            field_id = slug(name)
            required = " required" if field.get("required") else ""
            lines.append(f'      <label for="{field_id}">{escape(label)}</label>')
            if kind == "textarea":
                lines.append(f'      <textarea id="{field_id}" name="{escape(name)}"{required}></textarea>')
            else:
                lines.append(
                    f'      <input id="{field_id}" name="{escape(name)}" type="{escape(kind)}"{required}>'
                )
        lines.append('      <button type="submit">Submit</button>')
        lines.append("    </form>")

    lines += ["  </main>", "  <footer>", f"    <p>{escape(title)}</p>", "  </footer>", "</body>", "</html>"]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        fail(EXIT_USAGE, "usage: render.py <data.json> <out.html>")
    data = load(argv[1])
    html = render(data)
    try:
        with open(argv[2], "w", encoding="utf-8") as fh:
            fh.write(html)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot write {argv[2]}: {exc}")
    print(json.dumps({"op": "render", "bytes": len(html.encode("utf-8"))}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
