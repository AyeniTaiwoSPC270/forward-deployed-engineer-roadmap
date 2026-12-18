"""Hidden tests for FDE-110 Lab 5 — ship a page.

Run from the lab directory:  python -m pytest tests/ -q
"""

import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SITE = LAB / "submission" / "site"
TSV = LAB / "submission" / "measure.tsv"
NOTES = LAB / "submission" / "notes.md"
PAGES = ["index.html", "about.html", "404.html"]


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = []
        self.metas = {}
        self.links = []
        self.images = []
        self.styles = []
        self.headings = []
        self._in = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag == "meta":
            if attrs.get("charset"):
                self.metas["charset"] = attrs["charset"]
            if attrs.get("name"):
                self.metas[attrs["name"]] = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.links.append(attrs.get("href"))
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag in {"img", "script"} and attrs.get("src"):
            self.links.append(attrs["src"])
            if tag == "img":
                self.images.append(attrs.get("alt"))
        if tag == "style" or attrs.get("style"):
            self.styles.append(tag)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append(int(tag[1]))
        if tag in {"title", "p", "a", "h1", "h2", "li"}:
            self._in = tag

    def handle_endtag(self, tag):
        if tag == self._in:
            self._in = None

    def handle_data(self, data):
        self.text.append(data)


def parse(page):
    doc = Doc()
    doc.feed((SITE / page).read_text(encoding="utf-8"))
    return doc


def test_site_files_exist():
    assert SITE.is_dir(), "expected submission/site/"
    for page in PAGES:
        assert (SITE / page).is_file(), f"missing {page}"
    assert (SITE / "style.css").is_file(), "missing style.css"


@pytest.mark.parametrize("page", PAGES)
def test_boilerplate_and_meta(page):
    raw = (SITE / page).read_text(encoding="utf-8")
    assert raw.lstrip().lower().startswith("<!doctype html>")
    doc = parse(page)
    assert doc.metas.get("charset", "").lower() == "utf-8"
    assert "width=device-width" in doc.metas.get("viewport", "")
    title = re.search(r"<title>(.*?)</title>", raw, re.S | re.I)
    assert title, "no <title>"
    assert 10 <= len(title.group(1).strip()) <= 70
    assert len(doc.metas.get("description", "")) >= 40


@pytest.mark.parametrize("page", PAGES)
def test_landmarks_present(page):
    tags = parse(page).tags
    for landmark in ("header", "nav", "main", "footer"):
        assert landmark in tags, f"{page} has no <{landmark}>"
    assert tags.count("nav") >= 1


@pytest.mark.parametrize("page", PAGES)
def test_headings(page):
    doc = parse(page)
    assert doc.headings.count(1) == 1, f"{page} needs exactly one h1"
    assert doc.headings[0] == 1, f"{page} starts with h{doc.headings[0]} before h1"
    for previous, current in zip(doc.headings, doc.headings[1:]):
        assert current <= previous + 1, f"{page} skips from h{previous} to h{current}"


@pytest.mark.parametrize("page", PAGES)
def test_images_have_alt(page):
    for alt in parse(page).images:
        assert alt is not None and alt.strip(), f"image without alt in {page}"


@pytest.mark.parametrize("page", PAGES)
def test_no_inline_or_obsolete_styling(page):
    raw = (SITE / page).read_text(encoding="utf-8").lower()
    assert "style=" not in raw, f"inline style in {page}"
    assert "<font" not in raw and "<center" not in raw
    assert 'rel="stylesheet"' in raw


@pytest.mark.parametrize("page", PAGES)
def test_links_resolve(page):
    for link in parse(page).links:
        if link.startswith(("http://", "https://", "mailto:", "#")):
            continue
        assert not link.startswith(("file:", "/")), f"absolute path in {page}: {link}"
        target = (SITE / link.split("#")[0].split("?")[0])
        assert target.exists(), f"dead link in {page}: {link}"


def test_404_links_home():
    hrefs = parse("404.html").links
    assert "index.html" in hrefs


def test_site_size_budget():
    total = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
    assert total < 200 * 1024, f"site is {total / 1024:.1f} KB"


def test_measure_tsv_shape():
    assert TSV.is_file(), "expected submission/measure.tsv"
    rows = [line for line in TSV.read_text(encoding="utf-8").splitlines() if line.strip()]
    header = rows[0].lower().split("\t")
    assert header == ["url", "status", "ttfb_ms", "bytes"], header
    assert len(rows) == 10, f"expected header + 9 rows, got {len(rows)}"
    for row in rows[1:]:
        url, status, ttfb, size = row.split("\t")
        assert url.startswith("/"), url
        assert status == "200", f"{url} returned {status}"
        assert float(ttfb) >= 0
        assert int(size) > 0


def test_measure_tsv_covers_three_loads_per_page():
    rows = [line.split("\t") for line in TSV.read_text(encoding="utf-8").splitlines()[1:] if line.strip()]
    counts = {}
    for url, *_ in rows:
        counts[url] = counts.get(url, 0) + 1
    assert set(counts) == {"/index.html", "/about.html", "/404.html"}, counts
    assert sorted(counts.values()) == [3, 3, 3]


def test_notes_explain_measurements():
    assert NOTES.is_file(), "expected submission/notes.md"
    text = NOTES.read_text(encoding="utf-8")
    assert len(text.split()) >= 200, "notes.md needs at least 200 words"
    assert "curl" in text.lower() or "http.server" in text.lower()
