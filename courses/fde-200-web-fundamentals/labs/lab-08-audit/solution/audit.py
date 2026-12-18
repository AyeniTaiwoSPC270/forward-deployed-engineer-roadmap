#!/usr/bin/env python3
"""Audit a page for the mechanical accessibility rules, or compute contrast.

Usage:
  python audit.py <page.html>
  python audit.py contrast <foreground> <background>

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser

EXIT_USAGE = 64
EXIT_INPUT = 65

GENERIC_LINK_TEXT = {"click here", "here", "read more", "more", "link"}
CONTROLS = {"input", "select", "textarea"}


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_lang = None
        self.title = ""
        self.in_title = False
        self.headings = []
        self.images = []
        self.controls = []
        self.label_for = set()
        self.wrapping_labels = 0
        self.links = []
        self.link_text = []
        self.main_count = 0
        self.open_link = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.html_lang = attrs.get("lang")
        elif tag == "title":
            self.in_title = True
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(tag)
        elif tag == "img":
            self.images.append(attrs)
        elif tag == "main":
            self.main_count += 1
        elif tag == "label":
            if attrs.get("for"):
                self.label_for.add(attrs["for"])
            else:
                self.wrapping_labels += 1
        elif tag in CONTROLS:
            self.controls.append(attrs)
        elif tag == "a":
            self.open_link = attrs
            self.links.append(attrs)
            self.link_text.append("")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "a":
            self.open_link = None

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.open_link is not None and self.link_text:
            self.link_text[-1] += data


def parse(path: str) -> Collector:
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {path}: {exc}")
    collector = Collector()
    try:
        collector.feed(text)
    except Exception as exc:  # html.parser is forgiving; a hard failure is input
        fail(EXIT_INPUT, f"cannot parse {path}: {exc}")
    return collector


def audit(page: Collector) -> list[dict]:
    issues = []

    if not page.html_lang:
        issues.append({"rule": "html-lang-missing", "detail": "<html> has no lang"})
    if not page.title.strip():
        issues.append({"rule": "title-missing", "detail": "no <title> text"})

    if page.main_count == 0:
        issues.append({"rule": "main-missing", "detail": "no <main>"})
    elif page.main_count > 1:
        issues.append({"rule": "main-multiple", "detail": f"{page.main_count} <main> elements"})

    h1s = page.headings.count("h1")
    if h1s != 1:
        issues.append({"rule": "h1-count", "detail": f"{h1s} <h1> elements"})

    levels = [int(tag[1]) for tag in page.headings]
    for previous, current in zip(levels, levels[1:]):
        if current > previous + 1:
            issues.append({"rule": "heading-skip",
                           "detail": f"h{previous} -> h{current}"})

    for image in page.images:
        if "alt" not in image:
            issues.append({"rule": "img-missing-alt", "detail": image.get("src", "(no src)")})

    labelled = set(page.label_for)
    has_wrapping = page.wrapping_labels > 0
    for control in page.controls:
        kind = (control.get("type") or "text").lower()
        if kind == "hidden":
            continue
        if control.get("id") in labelled:
            continue
        if control.get("aria-label") or control.get("aria-labelledby"):
            continue
        if has_wrapping and control.get("id") is None:
            continue
        issues.append({"rule": "control-missing-label",
                       "detail": control.get("id") or control.get("name") or "(unnamed)"})

    for link, text in zip(page.links, page.link_text):
        stripped = " ".join(text.split()).lower()
        if not stripped:
            issues.append({"rule": "link-empty",
                           "detail": link.get("href", "(no href)")})
        elif stripped in GENERIC_LINK_TEXT:
            issues.append({"rule": "link-generic-text", "detail": stripped})

    issues.sort(key=lambda item: (item["rule"], item["detail"]))
    return issues


def channel(value: int) -> float:
    c = value / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_colour: str) -> float:
    match = re.fullmatch(r"#([0-9a-fA-F]{6})", hex_colour.strip())
    if not match:
        fail(EXIT_INPUT, f"expected a #rrggbb colour, got {hex_colour!r}")
    digits = match.group(1)
    r, g, b = (int(digits[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(fg: str, bg: str) -> dict:
    a, b = luminance(fg), luminance(bg)
    lighter, darker = max(a, b), min(a, b)
    ratio = (lighter + 0.05) / (darker + 0.05)
    return {
        "ratio": round(ratio, 2),
        "passes_normal": ratio >= 4.5,
        "passes_large": ratio >= 3.0,
        "passes_ui": ratio >= 3.0,
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        fail(EXIT_USAGE, "usage: audit.py <page.html> | audit.py contrast <fg> <bg>")

    if argv[1] == "contrast":
        if len(argv) < 4:
            fail(EXIT_USAGE, "usage: audit.py contrast <foreground> <background>")
        print(json.dumps(contrast(argv[2], argv[3]), sort_keys=True))
        return 0

    page = parse(argv[1])
    issues = audit(page)
    print(json.dumps({"issues": issues, "count": len(issues)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
