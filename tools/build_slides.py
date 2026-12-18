#!/usr/bin/env python3
"""Build a course deck as PowerPoint (.pptx).

    python tools/build_slides.py --course fde-100

`deck.md` inside a course's `book/` folder is split on a line containing only
`---`. Each slide starts with an H1 and is one of four kinds, chosen by a tag
line:

    # Slide title            <- ordinary bullet slide
    !!! section              <- section divider (dark, big number optional)
    !!! title                <- opening slide (uses the course cover meta)
    !!! quote                <- one large quotation
    !!! code                 <- monospace block, verbatim

Bullets are `- ` lines; nested bullets are indented two or more spaces and
render at the second level. A trailing `> note: ...` block becomes the speaker
notes. Layout is deliberately plain: Georgia titles, Segoe UI body, deep green
and amber, 16:9.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"

GREEN_900 = RGBColor(0x10, 0x23, 0x1B)
GREEN_800 = RGBColor(0x14, 0x36, 0x2A)
GREEN_600 = RGBColor(0x24, 0x61, 0x4A)
AMBER_600 = RGBColor(0xC4, 0x7A, 0x14)
AMBER_200 = RGBColor(0xF0, 0xD9, 0xA8)
INK = RGBColor(0x1B, 0x1A, 0x17)
INK_SOFT = RGBColor(0x4A, 0x47, 0x41)
PAPER = RGBColor(0xFF, 0xFD, 0xF9)
CREAM = RGBColor(0xFA, 0xEE, 0xD3)

TITLE_FONT = "Georgia"
BODY_FONT = "Segoe UI"
MONO_FONT = "Consolas"


def new_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def blank(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def rect(slide, x, y, w, h, colour, line=None):
    from pptx.enum.shapes import MSO_SHAPE

    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = colour
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    return shape


def text(slide, x, y, w, h, runs, *, font=BODY_FONT, size=18, colour=INK,
         bold=False, italic=False, align=PP_ALIGN.LEFT, spacing=1.0, anchor=None):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if anchor is not None:
        tf.vertical_anchor = anchor

    if isinstance(runs, str):
        runs = [runs]

    for i, line in enumerate(runs):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.line_spacing = spacing
        run = para.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.color.rgb = colour
        run.font.bold = bold
        run.font.italic = italic
    return box


def footer(slide, meta: dict, number: int, dark: bool = False):
    colour = AMBER_600 if dark else RGBColor(0x7C, 0x77, 0x6E)
    text(slide, Inches(0.7), Inches(6.95), Inches(9), Inches(0.3),
         f"{meta['code']} · {meta.get('short', meta['title'])}",
         font=BODY_FONT, size=9, colour=colour)
    text(slide, Inches(11.9), Inches(6.95), Inches(0.8), Inches(0.3),
         str(number), font=BODY_FONT, size=9, colour=colour, align=PP_ALIGN.RIGHT)


def slide_title(prs, meta, slide_no):
    s = blank(prs)
    rect(s, 0, 0, prs.slide_width, prs.slide_height, GREEN_900)
    rect(s, Inches(11.0), Inches(-1.2), Inches(3.6), Inches(3.6), GREEN_900, line=AMBER_600)

    text(s, Inches(1.0), Inches(1.0), Inches(9), Inches(0.4),
         meta.get("programme", "").upper(), font=BODY_FONT, size=12,
         colour=AMBER_600, bold=True)
    text(s, Inches(1.0), Inches(1.45), Inches(9), Inches(0.4),
         f"{meta['code']}  ·  {meta.get('weeks', '')}", font=MONO_FONT, size=13,
         colour=RGBColor(0x9F, 0xB3, 0xA7))
    text(s, Inches(1.0), Inches(2.3), Inches(9.6), Inches(2.2),
         meta["title"], font=TITLE_FONT, size=44, colour=PAPER, spacing=1.02)
    text(s, Inches(1.0), Inches(4.55), Inches(8.4), Inches(1.2),
         meta.get("lede", ""), font=TITLE_FONT, size=17, colour=AMBER_200,
         italic=True, spacing=1.25)
    text(s, Inches(1.0), Inches(6.5), Inches(9), Inches(0.4),
         f"{meta.get('credits', '')}  ·  {meta.get('term', '')}",
         font=BODY_FONT, size=11, colour=RGBColor(0x9F, 0xB3, 0xA7))
    text(s, Inches(1.0), Inches(6.85), Inches(9), Inches(0.4),
         "Free resources · CC BY-NC-SA 4.0", font=BODY_FONT, size=10,
         colour=AMBER_600)
    return s


def slide_section(prs, meta, title, kicker, slide_no):
    s = blank(prs)
    rect(s, 0, 0, prs.slide_width, prs.slide_height, GREEN_800)
    if kicker:
        text(s, Inches(1.0), Inches(2.35), Inches(9), Inches(0.4),
             kicker.upper(), font=BODY_FONT, size=12, colour=AMBER_600, bold=True)
    text(s, Inches(1.0), Inches(2.8), Inches(10.4), Inches(2.0),
         title, font=TITLE_FONT, size=40, colour=PAPER, spacing=1.05)
    rect(s, Inches(1.0), Inches(5.0), Inches(2.2), Pt(3), AMBER_600)
    footer(s, meta, slide_no, dark=True)
    return s


def slide_quote(prs, meta, quote, attribution, slide_no):
    s = blank(prs)
    rect(s, 0, 0, prs.slide_width, prs.slide_height, CREAM)
    text(s, Inches(1.2), Inches(2.3), Inches(10.9), Inches(2.4),
         f"\u201c{quote}\u201d", font=TITLE_FONT, size=34, colour=GREEN_800,
         italic=True, spacing=1.2)
    if attribution:
        text(s, Inches(1.2), Inches(5.1), Inches(9), Inches(0.5),
             f"— {attribution}", font=BODY_FONT, size=14, colour=INK_SOFT)
    footer(s, meta, slide_no)
    return s


def slide_bullets(prs, meta, title, kicker, bullets, slide_no, notes=""):
    s = blank(prs)
    rect(s, 0, 0, prs.slide_width, prs.slide_height, PAPER)
    rect(s, 0, 0, Inches(0.32), prs.slide_height, GREEN_800)

    if kicker:
        text(s, Inches(0.95), Inches(0.55), Inches(10), Inches(0.35),
             kicker.upper(), font=BODY_FONT, size=11, colour=AMBER_600, bold=True)

    text(s, Inches(0.95), Inches(0.95), Inches(11.4), Inches(1.1),
         title, font=TITLE_FONT, size=30, colour=GREEN_900, spacing=1.05)
    rect(s, Inches(0.95), Inches(2.0), Inches(2.0), Pt(2.5), AMBER_600)

    y = Inches(2.35)
    h = Inches(4.3)
    box = s.shapes.add_textbox(Inches(0.95), y, Inches(11.4), h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    first = True
    for level, item in bullets:
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        para.level = level
        para.space_after = Pt(10 if level == 0 else 6)
        para.line_spacing = 1.15
        bullet_char = "■  " if level == 0 else "–  "
        run = para.add_run()
        run.text = bullet_char + item
        run.font.name = BODY_FONT
        run.font.size = Pt(18 if level == 0 else 15)
        run.font.color.rgb = INK if level == 0 else INK_SOFT
        if level == 0:
            run.font.bold = level == 0 and item.endswith(":")
            if run.font.bold:
                run.font.color.rgb = GREEN_800

    if notes:
        s.notes_slide.notes_text_frame.text = notes
    footer(s, meta, slide_no)
    return s


def slide_code(prs, meta, title, lines, slide_no, notes=""):
    s = blank(prs)
    rect(s, 0, 0, prs.slide_width, prs.slide_height, PAPER)
    rect(s, 0, 0, Inches(0.32), prs.slide_height, GREEN_800)
    text(s, Inches(0.95), Inches(0.55), Inches(11), Inches(0.6),
         title, font=TITLE_FONT, size=26, colour=GREEN_900)

    panel = rect(s, Inches(0.95), Inches(1.55), Inches(11.4), Inches(4.9), GREEN_900)
    panel.line.fill.background()

    tb = s.shapes.add_textbox(Inches(1.25), Inches(1.85), Inches(10.8), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.line_spacing = 1.15
        run = para.add_run()
        run.text = line
        run.font.name = MONO_FONT
        run.font.size = Pt(14)
        run.font.color.rgb = AMBER_200 if line.lstrip().startswith(("$", "#")) else RGBColor(0xDF, 0xE9, 0xE2)

    if notes:
        s.notes_slide.notes_text_frame.text = notes
    footer(s, meta, slide_no)
    return s


def parse_deck(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8")
    blocks = re.split(r"^\s*---\s*$", raw, flags=re.MULTILINE)
    slides = []
    for block in blocks:
        lines = [ln.rstrip() for ln in block.splitlines()]
        title, kind, kicker, bullets, code, notes, quote, attribution = None, "bullets", "", [], [], [], None, ""
        in_notes = False
        for ln in lines:
            s = ln.strip()
            if not s:
                continue
            if s.startswith("> note:"):
                in_notes = True
                notes.append(s[len("> note:"):].strip())
                continue
            if in_notes:
                if s.startswith(">"):
                    notes.append(s.lstrip("> ").strip())
                continue
            if s.startswith("!!!"):
                kind = s[3:].strip().split()[0] if s[3:].strip() else "bullets"
                rest = " ".join(s[3:].strip().split()[1:])
                if rest:
                    kicker = rest
                continue
            if s.startswith("# "):
                title = s[2:].strip()
                continue
            if s.startswith("- "):
                bullets.append((0, s[2:].strip()))
                continue
            if s.startswith("  - "):
                bullets.append((1, s[4:].strip()))
                continue
            code.append(ln)
        # on a code slide every line is verbatim, including ones that look like bullets
        if kind == "code" and bullets:
            code = [t for _, t in bullets]
            bullets = []

        slides.append(dict(kind=kind, title=title, kicker=kicker, bullets=bullets,
                           code=code, notes="\n".join(notes), quote=title,
                           attribution=kicker))
    return [s for s in slides if s["kind"] or s["title"] or s["bullets"] or s["code"]]


def build(course_dir: Path) -> Path:
    book = course_dir / "book"
    deck_src = course_dir / "deck" / "deck.md"
    if not deck_src.exists():
        deck_src = book / "deck.md"      # older layout
    if not deck_src.exists():
        raise SystemExit(f"no deck.md in {course_dir}")
    manifest = deck_src.parent / "manifest.json"
    if not manifest.exists():
        manifest = book / "manifest.json"
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    slides = parse_deck(deck_src)

    prs = new_deck()
    n = 0
    for s in slides:
        n += 1
        if s["kind"] == "title":
            slide_title(prs, meta, n)
        elif s["kind"] == "section":
            slide_section(prs, meta, s["title"] or "", s["kicker"], n)
        elif s["kind"] == "quote":
            slide_quote(prs, meta, s["quote"] or "", s["attribution"] or "", n)
        elif s["kind"] == "code":
            slide_code(prs, meta, s["title"] or "", s["code"], n, s["notes"])
        else:
            # a slide with no bullets is a big statement: treat as quote-like
            if not s["bullets"] and s["title"]:
                slide_section(prs, meta, s["title"], s["kicker"], n)
            else:
                slide_bullets(prs, meta, s["title"] or "", s["kicker"],
                              s["bullets"], n, s["notes"])

    out_dir = BUILD / meta["code"].lower()
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{meta['code']}-slides.pptx"
    prs.save(out)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--course")
    args = ap.parse_args()

    decks = sorted([*ROOT.glob("courses/*/deck/deck.md"),
                    *ROOT.glob("courses/*/book/deck.md")])
    if args.course:
        decks = [d for d in decks if args.course.lower() in str(d).lower()]
    if not decks:
        print("no deck.md found")
        return 1

    for d in decks:
        out = build(d.parent.parent)
        print(f"  -> {out.relative_to(ROOT)}  ({len(Presentation(str(out)).slides)} slides)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
