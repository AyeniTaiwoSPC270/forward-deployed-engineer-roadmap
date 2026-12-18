#!/usr/bin/env python3
"""Audit every book against its page target and its video obligation.

    python tools/audit_length.py            # built PDFs + source
    python tools/audit_length.py --words    # skip PDFs, source only

Page counts come from the built book PDF, which is the number a learner sees.
Words come from the markdown, and are used as a forward-looking proxy: a book
that is far short in words cannot reach its page target by layout alone.
Exit status is 1 while any course is undersized or has no video per chapter.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import programme as P

ROOT = Path(__file__).resolve().parent.parent
COURSES = ROOT / "courses"
BUILD = ROOT / "build"

WORDS_PER_PAGE = 260   # measured density across the printed volumes


def book_pages(course: P.Course) -> int | None:
    matches = sorted(BUILD.glob(f"*/{course.code}-book.pdf"))
    if not matches:
        return None
    pdf = matches[0]
    from pypdf import PdfReader

    return len(PdfReader(str(pdf)).pages)


def measure(course: P.Course) -> dict:
    folder = COURSES / course.folder
    manifest = folder / "book" / "manifest.json"
    if not manifest.exists():
        return {"code": course.code, "state": "missing"}
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    files = [ch["file"] for part in meta.get("parts", []) for ch in part.get("chapters", [])]
    words = 0
    videos = 0
    for name in files:
        text = (folder / "book" / name).read_text(encoding="utf-8")
        words += len(text.split())
        videos += len(re.findall(r"^WATCH\s*\|", text, re.M))
    return {
        "code": course.code,
        "chapters": len(files),
        "words": words,
        "videos": videos,
        "pages": book_pages(course),
        "target": course.pages,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", help="folder prefix, e.g. fde-330")
    ap.add_argument("--words", action="store_true", help="skip PDF page counts")
    args = ap.parse_args()

    courses = [c for c in P.COURSES if not args.course or args.course.lower() in c.folder]
    short = []
    print(f"{'course':9} {'ch':>3} {'words':>7} {'est':>4} {'pdf':>4} {'target':>6}  {'watch':>5}  status")
    for course in courses:
        m = measure(course)
        if m.get("state") == "missing":
            continue
        est = round(m["words"] / WORDS_PER_PAGE)
        pages = m["pages"] if not args.words else None
        flags = []
        if pages is not None and pages < m["target"]:
            flags.append(f"short by {m['target'] - pages}pp")
        elif pages is None and est < m["target"]:
            flags.append(f"short by ~{m['target'] - est}pp")
        if m["videos"] < m["chapters"]:
            flags.append(f"video {m['videos']}/{m['chapters']}")
        if flags:
            short.append((course, flags))
        shown = "-" if pages is None else pages
        print(f"{m['code']:9} {m['chapters']:3} {m['words']:7} {est:4} {shown:>4} {m['target']:6}  {m['videos']:5}  {'; '.join(flags) or 'ok'}")
    measured = [c for c in courses if measure(c).get("state") != "missing"]
    print(f"\n{len(measured) - len(short)}/{len(measured)} built books at or above target with video coverage")
    return 1 if short else 0


if __name__ == "__main__":
    sys.exit(main())
