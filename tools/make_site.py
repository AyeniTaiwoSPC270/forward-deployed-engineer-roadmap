#!/usr/bin/env python3
"""Build site/data.json: everything the course site needs, from the books themselves.

    python tools/make_site.py                # write site/data.json
    python tools/make_site.py --copy-pdfs    # also copy the built PDFs into site/files/

The site reads one file. Restyle or rebuild the front end freely; this is the data layer.

Videos come from the WATCH lines inside each chapter. Those lines carry a YouTube *search*
URL, not a video id, so the site cannot embed them until an id is chosen. Add ids with:

    python tools/set_video.py --course fde-400 --chapter 2 --id dQw4w9WgXcQ

They are stored in site/videos.json and merged here. A chapter with no id keeps a search link.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import programme as P

ROOT = Path(__file__).resolve().parent.parent
COURSES = ROOT / "courses"
BUILD = ROOT / "build"
SITE = ROOT / "site"
OVERRIDES = SITE / "videos.json"
OUT = SITE / "data.json"

WATCH = re.compile(r"^WATCH\s*\|\s*(?P<title>[^|]+)\|\s*(?P<url>\S+)\s*(?:\|\s*(?P<note>.+))?$", re.M)
VIDEO_ID = re.compile(r"(?:v=|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})")


def load_overrides() -> dict:
    if OVERRIDES.exists():
        return json.loads(OVERRIDES.read_text(encoding="utf-8"))
    return {}


def videos(chapter_text: str, ids: list) -> list[dict]:
    found = []
    for match in WATCH.finditer(chapter_text):
        url = match.group("url").strip()
        inline = VIDEO_ID.search(url)
        entry = {
            "title": match.group("title").strip(),
            "search": url,
            "video_id": inline.group(1) if inline else None,
            "note": (match.group("note") or "").strip(),
        }
        found.append(entry)

    # Hand-picked ids replace the search links, in order.
    for index, video_id in enumerate(ids):
        if index < len(found):
            found[index]["video_id"] = video_id
        else:
            found.append({"title": f"Video {index + 1}", "search": "", "video_id": video_id, "note": ""})
    return found


def chapter_number(filename: str) -> str:
    match = re.match(r"(\d+)", filename)
    return match.group(1) if match else filename


def course_entry(course: P.Course, overrides: dict) -> dict | None:
    folder = COURSES / course.folder
    manifest_path = folder / "book" / "manifest.json"
    if not manifest_path.exists():
        return None

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mine = overrides.get(course.code.lower(), {})
    build_dir = BUILD / course.code.lower()

    parts = []
    for part in manifest.get("parts", []):
        chapters = []
        for chapter in part.get("chapters", []):
            path = folder / "book" / chapter["file"]
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            number = chapter_number(chapter["file"])
            chapters.append({
                "n": number,
                "title": chapter.get("toc") or chapter["file"],
                "kicker": chapter.get("kicker", f"Chapter {number}"),
                "videos": videos(text, mine.get(number, [])),
            })
        parts.append({"kicker": part.get("kicker", ""), "title": part.get("title", ""),
                      "blurb": part.get("blurb", ""), "chapters": chapters})

    files = {}
    for name in ("book", "labs", "exams", "answers", "pack"):
        path = build_dir / f"{course.code}-{name}.pdf"
        if path.exists():
            files[name] = f"files/{path.name}" if (SITE / "files" / path.name).exists() else f"../build/{course.code.lower()}/{path.name}"

    return {
        "code": course.code,
        "slug": course.slug,
        "title": course.title,
        "short": manifest.get("short", course.title),
        "lede": manifest.get("lede", ""),
        "term": course.term,
        "term_name": P.TERMS[course.term - 1].name,
        "weeks": course.weeks,
        "credits": course.credits,
        "pages": course.pages,
        "labs": course.labs,
        "kind": course.kind,
        "parts": parts,
        "chapters": sum(len(p["chapters"]) for p in parts),
        "videos": sum(1 for p in parts for c in p["chapters"] for _ in c["videos"]),
        "embedded": sum(1 for p in parts for c in p["chapters"] for v in c["videos"] if v["video_id"]),
        "files": files,
        "built": "book" in files,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--copy-pdfs", action="store_true")
    args = ap.parse_args()

    overrides = load_overrides()
    courses = []
    for course in P.COURSES:
        entry = course_entry(course, overrides)
        if entry:
            courses.append(entry)

    if args.copy_pdfs:
        target = SITE / "files"
        target.mkdir(parents=True, exist_ok=True)
        for course in courses:
            for path in (BUILD / course["code"].lower()).glob("*.pdf"):
                shutil.copy2(path, target / path.name)
        print(f"-> {target.relative_to(ROOT)} ({len(list(target.glob('*.pdf')))} files)")

    terms = [{"n": t.n, "name": t.name, "weeks": f"{t.w0}–{t.w1}", "blurb": t.blurb,
              "courses": [c["code"] for c in courses if c["term"] == t.n]} for t in P.TERMS]

    data = {
        "generated": date.today().isoformat(),
        "programme": {
            "title": "Certificate in Forward Deployed Engineering",
            "start": P.START.isoformat(),
            "weeks": P.WEEKS,
            "courses": len(P.COURSES),
            "written": len([c for c in courses if c["built"]]),
        },
        "terms": terms,
        "courses": courses,
    }

    SITE.mkdir(exist_ok=True)
    payload = json.dumps(data, indent=1, ensure_ascii=False)
    OUT.write_text(payload, encoding="utf-8")
    # data.js lets index.html open straight from file:// without a server (no fetch, no CORS).
    (SITE / "data.js").write_text("window.FDE = " + payload + ";\n", encoding="utf-8")

    embedded = sum(c["embedded"] for c in courses)
    total = sum(c["videos"] for c in courses)
    print(f"-> {OUT.relative_to(ROOT)} ({len(courses)} courses, {total} videos, {embedded} with an id)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
