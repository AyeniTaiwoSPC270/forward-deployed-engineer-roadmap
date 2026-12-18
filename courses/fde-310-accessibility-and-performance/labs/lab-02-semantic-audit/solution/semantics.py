"""semantics.py — the structural checks an automated audit can actually make."""

from __future__ import annotations

from html.parser import HTMLParser

VOID = {"img", "input", "br", "hr", "meta", "link", "source"}


class _Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = []
        self.images = []
        self.buttons = []
        self.inputs = []
        self.labels = {}
        self._heading = None
        self._button = None
        self._in_label = None
        self._label_text = []
        self._stack = []
        self.div_buttons = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading = {"level": int(tag[1]), "text": ""}
        elif tag == "img":
            self.images.append({"src": attrs.get("src", ""), "alt": attrs.get("alt")})
        elif tag == "button":
            self._button = {
                "text": "",
                "aria_label": attrs.get("aria-label"),
                "title": attrs.get("title"),
            }
        elif tag == "input":
            self.inputs.append(
                {
                    "id": attrs.get("id"),
                    "type": attrs.get("type", "text"),
                    "aria_label": attrs.get("aria-label"),
                    "placeholder": attrs.get("placeholder"),
                }
            )
        elif tag == "label":
            self._in_label = attrs.get("for")
            self._label_text = []
        elif tag == "div" and ("onclick" in attrs or attrs.get("role") == "button"):
            self.div_buttons += 1
        if tag not in VOID:
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if self._heading is not None and tag == self._heading_tag():
            self.headings.append({"level": self._heading["level"], "text": self._heading["text"].strip()})
            self._heading = None
        elif tag == "button" and self._button is not None:
            self._button["text"] = self._button["text"].strip()
            self.buttons.append(self._button)
            self._button = None
        elif tag == "label" and self._in_label is not None:
            self.labels[self._in_label] = " ".join(self._label_text).strip()
            self._in_label = None

    def _heading_tag(self):
        return f"h{self._heading['level']}"

    def handle_data(self, data):
        if self._heading is not None:
            self._heading["text"] += data
        if self._button is not None:
            self._button["text"] += data
        if self._in_label is not None:
            self._label_text.append(data)


def _parse(html: str) -> _Collector:
    if not isinstance(html, str):
        raise ValueError("html must be a string")
    collector = _Collector()
    collector.feed(html)
    collector.close()
    return collector


def headings(html: str) -> list[dict]:
    return _parse(html).headings


def images(html: str) -> list[dict]:
    return _parse(html).images


def buttons(html: str) -> list[dict]:
    return _parse(html).buttons


def inputs(html: str) -> list[dict]:
    collector = _parse(html)
    found = []
    for item in collector.inputs:
        if item["type"] in {"hidden", "submit", "button", "reset"}:
            found.append(dict(item, labelled=True))
            continue
        labelled = bool(item["aria_label"]) or (item["id"] is not None and item["id"] in collector.labels)
        found.append(dict(item, labelled=labelled))
    return found


def audit(html: str) -> dict:
    collector = _parse(html)
    problems = []
    levels = [h["level"] for h in collector.headings]
    if not levels:
        problems.append("no_h1")
    elif levels.count(1) == 0:
        problems.append("no_h1")
    elif levels.count(1) > 1:
        problems.append("multiple_h1")
    previous = 0
    for level in levels:
        if previous and level > previous + 1:
            problems.append(f"heading_skip:{previous}->{level}")
            break
        previous = level
    if any(image["alt"] is None for image in collector.images):
        problems.append("image_missing_alt")
    for button in collector.buttons:
        if not button["text"] and not button["aria_label"] and not button["title"]:
            problems.append("button_missing_name")
            break
    for item in collector.inputs:
        if item["type"] in {"hidden", "submit", "button", "reset"}:
            continue
        labelled = bool(item["aria_label"]) or (item["id"] is not None and item["id"] in collector.labels)
        if not labelled:
            problems.append("input_missing_label")
            break
    if collector.div_buttons:
        problems.append("div_button")
    return {
        "headings": len(collector.headings),
        "images": len(collector.images),
        "buttons": len(collector.buttons),
        "inputs": len(collector.inputs),
        "problems": problems,
        "ok": not problems,
    }
