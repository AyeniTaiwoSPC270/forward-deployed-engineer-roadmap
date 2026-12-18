#!/usr/bin/env python3
"""Check that a course folder has everything the programme promises.

    python tools/check_course.py --course fde-100
    python tools/check_course.py --all

Fails loudly on the things that silently ruin a course: a missing manifest, a
chapter listed but not written, a lab with no tests, an answer key sitting in a
book, or a deck that leaks answers.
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

# a book may discuss answers; it must not contain a key. Keep this narrow to avoid
# flagging ordinary prose ("the solution is to...").
ANSWER_HINTS = re.compile(r"\b(answer key|solutions manual|worked answers|model answers)\b", re.I)


def built_pages(course_folder: Path, code: str) -> int | None:
    """Page count of the built book, when it exists. The PDF is the promise."""
    matches = sorted((ROOT / "build").glob(f"*/{code}-book.pdf"))
    if not matches:
        return None
    try:
        from pypdf import PdfReader

        return len(PdfReader(str(matches[0])).pages)
    except Exception:
        return None


def check_book(folder: Path, problems: list[str], notes: list[str], target_pages: int = 0,
               code: str = "") -> None:
    manifest = folder / "book" / "manifest.json"
    if not manifest.exists():
        problems.append("book/manifest.json missing")
        return
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    chapters = [ch for part in meta.get("parts", []) for ch in part.get("chapters", [])]
    if not chapters:
        problems.append("book manifest lists no chapters")
    words = 0
    videos = 0
    for ch in chapters:
        path = folder / "book" / ch["file"]
        if not path.exists():
            problems.append(f"book chapter missing: {ch['file']}")
            continue
        text = path.read_text(encoding="utf-8")
        words += len(text.split())
        videos += len(re.findall(r"^WATCH\s*\|", text, re.M))
        if ANSWER_HINTS.search(text):
            problems.append(f"possible answer key in book chapter: {ch['file']}")
        if len(text.split()) < 250:
            notes.append(f"thin chapter ({len(text.split())} words): {ch['file']}")
    # Every course must be watchable: at least one curated video per chapter.
    if videos < len(chapters):
        problems.append(f"video: {videos} WATCH entries for {len(chapters)} chapters (one per chapter required)")
    # Page targets are a promise: ~140 words of prose per printed page is the floor.
    if target_pages:
        need = target_pages * 140
        notes.append(f"book: {len(chapters)} chapters, {words:,} words for {target_pages} pp")
        if words < need:
            problems.append(f"book too short: {words:,} words, needs ~{need:,} for {target_pages} pages")
        pages = built_pages(folder, code) if code else None
        if pages is not None:
            notes.append(f"built: {pages} pp of {target_pages}")
            if pages < target_pages:
                problems.append(f"built book is {pages} pages, target {target_pages}")
    else:
        notes.append(f"book: {len(chapters)} chapters, {words:,} words")


def check_labs(folder: Path, problems: list[str], notes: list[str]) -> None:
    labs_dir = folder / "labs"
    if not labs_dir.exists():
        problems.append("labs/ missing")
        return
    manifest = labs_dir / "manifest.json"
    if not manifest.exists():
        problems.append("labs/manifest.json missing")
        return
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    labs = [ch for part in meta.get("parts", []) for ch in part.get("chapters", [])]
    for lab in labs:
        spec = labs_dir / lab["file"]
        if not spec.exists():
            problems.append(f"lab spec missing: {lab['file']}")
            continue
        lab_dir = spec.parent
        if lab_dir == labs_dir:
            continue          # front matter ("how labs work"), not a lab
        if not (lab_dir / "tests").exists():
            problems.append(f"{lab_dir.name}: no tests/ directory")
        else:
            if not list((lab_dir / "tests").glob("test_*.py")):
                problems.append(f"{lab_dir.name}: tests/ has no test_*.py")
    real_labs = [lab for lab in labs if (labs_dir / lab["file"]).parent != labs_dir]
    notes.append(f"labs: {len(real_labs)}")


def check_exam(folder: Path, problems: list[str], notes: list[str]) -> None:
    if not (folder / "exams" / "manifest.json").exists():
        problems.append("exams/manifest.json missing")
        return
    if not (folder / "answers" / "manifest.json").exists():
        problems.append("answers/manifest.json missing")
        return
    if not (folder / "answers" / "marking.md").exists():
        problems.append("answers/marking.md missing — the marker needs notes")
    notes.append("exam + answer volume present")


def check_deck(folder: Path, problems: list[str], notes: list[str]) -> None:
    deck = folder / "deck" / "deck.md"
    if not deck.exists():
        # decks are optional: the programme ships books, labs, papers and answers.
        notes.append("no deck")
        return
    text = deck.read_text(encoding="utf-8")
    if re.search(r"^#\s*Answer", text, re.M):
        problems.append("deck contains an answer slide")
    notes.append(f"deck: {len(re.findall(r'^---$', text, re.M)) + 1} slides")


def check(course: P.Course) -> tuple[list[str], list[str]]:
    problems: list[str] = []
    notes: list[str] = []
    folder = COURSES / course.folder
    if not folder.exists():
        return [f"folder missing: courses/{course.folder}"], []
    check_book(folder, problems, notes, course.pages, course.code)
    if course.labs:
        check_labs(folder, problems, notes)
    check_exam(folder, problems, notes)
    check_deck(folder, problems, notes)
    return problems, notes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", help="folder prefix, e.g. fde-100")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    targets = [c for c in P.COURSES if (args.all or (args.course and args.course in c.folder))]
    if not targets:
        print("no matching course in the programme map")
        return 1

    failed = 0
    for course in targets:
        problems, notes = check(course)
        head = f"{course.code} {course.title}"
        if problems:
            failed += 1
            print(f"FAIL  {head}")
            for p in problems:
                print(f"        - {p}")
        else:
            print(f"ok    {head}  ({'; '.join(notes)})")
    print(f"\n{len(targets) - failed}/{len(targets)} courses complete")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
