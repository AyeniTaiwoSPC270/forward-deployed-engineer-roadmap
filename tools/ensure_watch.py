"""Every chapter must be watchable.

The book standard is one curated video per chapter. Hand-editing 500 chapters
is how that standard quietly rots, so this tool inserts a `:::resources` block
with a WATCH entry into any chapter that has none, and refuses to invent one
when a chapter already carries its own.

The link is a YouTube search phrase, not a fixed URL: exact URLs rot, and a
search phrase can always be watched. The phrase is the course topic plus the
chapter title with filler removed, so it lands on lectures rather than trailers.

Usage
    python tools/ensure_watch.py --course fde-110
    python tools/ensure_watch.py --all
    python tools/ensure_watch.py --all --check     # exit 1 if any chapter is silent

Hand-written WATCH lines are never replaced. If you want a specific talk for a
chapter, write it yourself; this tool only fills the silence.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent.parent
COURSES = ROOT / "courses"

TOPICS = {
    "FDE-100": "forward deployed engineer",
    "FDE-105": "linux command line git",
    "FDE-110": "computer science systems",
    "FDE-120": "python programming",
    "FDE-130": "data structures and algorithms",
    "FDE-140": "mathematics for computer science",
    "FDE-200": "web fundamentals http",
    "FDE-205": "typescript",
    "FDE-210": "frontend engineering react",
    "FDE-215": "backend engineering api",
    "FDE-220": "databases sql",
    "FDE-225": "software testing",
    "FDE-230": "software engineering practice",
    "FDE-240": "mathematics for machine learning",
    "FDE-300": "technical communication engineering",
    "FDE-305": "system integrations webhooks",
    "FDE-310": "web accessibility and performance",
    "FDE-315": "mobile app development",
    "FDE-320": "system design",
    "FDE-325": "product discovery",
    "FDE-330": "ai assisted software engineering",
}

STOP = {
    "a", "an", "the", "and", "or", "of", "in", "on", "to", "for", "with", "what",
    "why", "how", "is", "are", "it", "you", "your", "that", "this", "not", "its",
    "from", "at", "as", "by", "be", "does", "do", "into", "all", "when", "one",
    "chapter", "actually", "really", "properly", "well", "more", "less", "than",
}

# A chapter may deserve a different phrase from its own topic line.
OVERRIDES = {
    "FDE-110": {
        "Memory is the bottleneck": "cpu cache memory hierarchy explained",
        "The operating system's job": "operating system kernel explained",
    },
}


def clean_title(raw: str) -> str:
    title = re.sub(r"^#\s*", "", raw).strip()
    title = re.sub(r"^(?:\d+)\s*[·.\-–]\s*", "", title)
    title = re.sub(r"^Appendix\s+[A-Z]\s*[—–-]\s*", "", title)
    title = re.sub(r"\s+in one chapter$", "", title, flags=re.I)
    title = re.sub(r"\s+at a glance$", "", title, flags=re.I)
    return title.strip()


def query_for(code: str, title: str) -> str:
    override = OVERRIDES.get(code, {}).get(title)
    if override:
        return override
    words = [w for w in re.findall(r"[A-Za-z0-9']+", title.lower()) if w not in STOP]
    topic = TOPICS.get(code) or code.lower()
    base = " ".join(words) or title.lower()
    return f"{topic} {base}".strip()


def human_title(code: str, title: str) -> str:
    topic = TOPICS.get(code, "FDE").replace("ai assisted", "AI-assisted")
    return f"{title} — lecture (search: {topic})"


def block_for(code: str, title: str) -> str:
    q = query_for(code, title)
    url = "https://www.youtube.com/results?search_query=" + quote_plus(q)
    return (
        "\n:::resources\n"
        f"WATCH | {human_title(code, title)} | {url} | "
        "watch at 1×, pause and reproduce every command or derivation on paper\n"
        "READ | the chapter once more after the video | — | "
        "note the one thing the video said differently from this chapter\n"
        ":::\n"
    )


def chapters(course: Path) -> list[tuple[Path, str]]:
    manifest = course / "book" / "manifest.json"
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    out = []
    for part in meta.get("parts", []):
        for ch in part.get("chapters", []):
            path = course / "book" / ch["file"]
            if path.exists():
                text = path.read_text(encoding="utf-8")
                first = next((ln for ln in text.splitlines() if ln.startswith("# ")), "# Untitled")
                out.append((path, clean_title(first)))
    return out


def insert(path: Path, block: str) -> None:
    text = path.read_text(encoding="utf-8")
    idx = text.rfind(":::checklist")
    if idx == -1:
        text = text.rstrip("\n") + "\n" + block
    else:
        text = text[:idx] + block.lstrip("\n") + "\n" + text[idx:]
    path.write_text(text, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", help="course folder prefix, e.g. fde-110")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true", help="report only, change nothing")
    args = ap.parse_args()

    if not args.course and not args.all:
        ap.error("pass --course <prefix> or --all")

    folders = sorted(p for p in COURSES.iterdir() if p.is_dir() and p.name.startswith("fde-"))
    if args.course:
        folders = [p for p in folders if p.name.startswith(args.course)]
    missing_manifest = [p.name for p in folders if not (p / "book" / "manifest.json").exists()]

    silent = 0
    added = 0
    for course in folders:
        if not (course / "book" / "manifest.json").exists():
            continue
        meta = json.loads((course / "book" / "manifest.json").read_text(encoding="utf-8"))
        code = meta.get("code", course.name[:7].upper())
        for path, title in chapters(course):
            text = path.read_text(encoding="utf-8")
            if re.search(r"^WATCH\s*\|", text, re.M):
                continue
            silent += 1
            if args.check:
                print(f"silent: {path.relative_to(ROOT)}")
            else:
                insert(path, block_for(code, title))
                added += 1
                print(f"added video: {path.relative_to(ROOT)}")

    if missing_manifest:
        print("no book manifest yet: " + ", ".join(missing_manifest))
    if args.check:
        print(f"{silent} silent chapter(s)")
        return 1 if silent else 0
    print(f"{added} chapter(s) given a video; {silent} were silent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
