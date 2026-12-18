#!/usr/bin/env python3
"""Choose the real YouTube video for a chapter, so the site can embed it.

    python tools/set_video.py --course fde-400 --chapter 2 --id dQw4w9WgXcQ
    python tools/set_video.py --course fde-400 --chapter 2 --list
    python tools/set_video.py --report          # which chapters still need a video

The id is the 11 characters after `v=` in a YouTube URL. The title of the chosen video is
not recorded: the site shows the video you chose, and you checked it yourself.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VALUE = re.compile(r"(?:v=|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})")

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OVERRIDES = SITE / "videos.json"
DATA = SITE / "data.json"


def load() -> dict:
    if OVERRIDES.exists():
        return json.loads(OVERRIDES.read_text(encoding="utf-8"))
    return {}


def save(data: dict) -> None:
    SITE.mkdir(exist_ok=True)
    OVERRIDES.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def clean_id(value: str) -> str:
    match = VALUE.search(value)
    if match:
        return match.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", value):
        return value
    raise SystemExit(f"not a YouTube id or URL: {value}")


def report() -> int:
    if not DATA.exists():
        print("run python tools/make_site.py first")
        return 2
    data = json.loads(DATA.read_text(encoding="utf-8"))
    missing = 0
    for course in data["courses"]:
        gaps = [f"{c['n']} {c['title']}" for p in course["parts"] for c in p["chapters"]
                if not any(v["video_id"] for v in c["videos"])]
        if gaps:
            missing += len(gaps)
            print(f"{course['code']}: {len(gaps)} of {course['chapters']} chapters without an id")
    print(f"{missing} chapters still need a chosen video")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--course")
    ap.add_argument("--chapter")
    ap.add_argument("--id")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    if args.report:
        return report()

    if not (args.course and args.chapter):
        ap.error("--course and --chapter are required unless you pass --report")

    course = args.course.lower()
    chapter = args.chapter.zfill(2) if args.chapter.isdigit() else args.chapter
    data = load()
    chapters = data.setdefault(course, {})

    if args.list or not args.id:
        print(json.dumps(chapters.get(chapter, []), indent=1))
        return 0

    video_id = clean_id(args.id)
    current = chapters.setdefault(chapter, [])
    if video_id in current:
        print(f"{course} chapter {chapter} already has {video_id}")
        return 0
    current.append(video_id)
    save(data)
    print(f"{course} chapter {chapter}: added {video_id} (position {len(current)})")
    print("next: python tools/make_site.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
