"""Hidden tests for FDE-200 Lab 1 — render.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "render.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/render.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.attrs = []
        self.text = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attrs.append((tag, dict(attrs)))
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, data):
        if data.strip():
            self.text.append(data.strip())


def parse(path):
    page = Page()
    page.feed(Path(path).read_text(encoding="utf-8"))
    return page


def build(tmp_path, data, name="data.json"):
    src = tmp_path / name
    src.write_text(json.dumps(data), encoding="utf-8")
    out = tmp_path / "page.html"
    proc = run(src, out)
    assert proc.returncode == 0, proc.stderr
    return out


FULL = {
    "title": "Invoices — Acme",
    "lang": "en",
    "heading": "Invoices",
    "intro": "Everything waiting for approval.",
    "items": [{"name": "Order #1042", "href": "/m/1"}, {"name": "Order #1043", "href": "/m/2"}],
    "images": [{"src": "/logo.png", "alt": "Acme", "width": 32, "height": 32},
               {"src": "/line.png", "alt": ""}],
    "form": {"action": "/invoices", "fields": [
        {"name": "amount", "label": "Amount", "type": "number", "required": True},
        {"name": "note", "label": "Note", "type": "textarea"},
    ]},
}


def test_doctype_and_lang(tmp_path):
    path = build(tmp_path, FULL)
    out = parse(path)
    assert "html" in out.tags
    html_attrs = dict(out.attrs[out.tags.index("html")][1])
    assert html_attrs["lang"] == "en"
    assert path.read_text(encoding="utf-8").startswith("<!doctype html>")


def test_title_and_meta(tmp_path):
    out = parse(build(tmp_path, FULL))
    assert "Invoices — Acme" in " ".join(out.text)
    metas = [dict(a) for t, a in out.attrs if t == "meta"]
    assert any(m.get("charset") == "utf-8" for m in metas)
    assert any("viewport" in (m.get("name") or "") for m in metas)


def test_landmarks_and_heading(tmp_path):
    out = parse(build(tmp_path, FULL))
    for tag in ("header", "main", "footer"):
        assert tag in out.tags
    assert out.tags.count("h1") == 1
    mains = [a for t, a in out.attrs if t == "main"]
    assert mains[0].get("id") == "main"


def test_skip_link_points_at_main(tmp_path):
    out = parse(build(tmp_path, FULL))
    links = [a for t, a in out.attrs if t == "a"]
    assert any(a.get("href") == "#main" for a in links)


def test_items_render_as_list_of_links(tmp_path):
    out = parse(build(tmp_path, FULL))
    assert out.tags.count("li") == 2
    hrefs = [a.get("href") for a in (dict(x) for t, x in out.attrs) if "href" in a]
    assert "/m/1" in hrefs and "/m/2" in hrefs


def test_images_have_alt_even_when_empty(tmp_path):
    out = parse(build(tmp_path, FULL))
    imgs = [dict(a) for t, a in out.attrs if t == "img"]
    assert len(imgs) == 2
    assert all("alt" in img for img in imgs)
    assert imgs[1]["alt"] == ""


def test_images_get_dimensions_when_given(tmp_path):
    out = parse(build(tmp_path, FULL))
    img = next(dict(a) for t, a in out.attrs if t == "img")
    assert img["width"] == "32" and img["height"] == "32"


def test_form_labels_match_inputs(tmp_path):
    out = parse(build(tmp_path, FULL))
    ids = {}
    for tag, attrs in out.attrs:
        attrs = dict(attrs)
        if tag == "input" or tag == "textarea":
            ids[attrs.get("id")] = attrs
    fors = [dict(a).get("for") for t, a in out.attrs if t == "label"]
    assert set(fors) == set(ids)
    assert "required" in ids["amount"]
    assert ids["amount"]["type"] == "number"


def test_escaping(tmp_path):
    data = dict(FULL, heading="<script>alert(1)</script>", intro='A & B "quoted"')
    path = build(tmp_path, data)
    text = path.read_text(encoding="utf-8")
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in text
    assert "<script>alert(1)</script>" not in text
    out = parse(path)
    assert out.tags.count("script") == 1     # only the deferred app.js in head


def test_no_items_still_valid(tmp_path):
    data = dict(FULL, items=[], images=[])
    out = parse(build(tmp_path, data))
    assert "main" in out.tags
    assert out.tags.count("ul") == 0


def test_output_is_utf8_and_reports_bytes(tmp_path):
    src = tmp_path / "d.json"
    src.write_text(json.dumps(FULL), encoding="utf-8")
    out = tmp_path / "p.html"
    proc = run(src, out)
    assert proc.returncode == 0
    payload = json.loads(proc.stdout)
    assert payload["bytes"] == len(out.read_text(encoding="utf-8").encode("utf-8"))


def test_missing_alt_is_65(tmp_path):
    src = tmp_path / "d.json"
    src.write_text(json.dumps({"title": "t", "lang": "en", "heading": "h", "intro": "i",
                               "images": [{"src": "/x.png"}]}), encoding="utf-8")
    assert run(src, tmp_path / "o.html").returncode == 65


def test_missing_heading_is_65(tmp_path):
    src = tmp_path / "d.json"
    src.write_text(json.dumps({"title": "t", "lang": "en", "intro": "i"}), encoding="utf-8")
    assert run(src, tmp_path / "o.html").returncode == 65


def test_form_without_fields_is_65(tmp_path):
    data = dict(FULL, form={"action": "/x", "fields": []})
    src = tmp_path / "d.json"
    src.write_text(json.dumps(data), encoding="utf-8")
    assert run(src, tmp_path / "o.html").returncode == 65


def test_bad_json_is_65(tmp_path):
    src = tmp_path / "d.json"
    src.write_text("{oops", encoding="utf-8")
    assert run(src, tmp_path / "o.html").returncode == 65


def test_usage_is_64():
    assert run().returncode == 64


def test_error_keeps_stdout_clean(tmp_path):
    src = tmp_path / "d.json"
    src.write_text(json.dumps({"title": "t"}), encoding="utf-8")
    proc = run(src, tmp_path / "o.html")
    assert proc.returncode == 65
    assert proc.stdout.strip() == ""
    assert proc.stderr.startswith("error:")
