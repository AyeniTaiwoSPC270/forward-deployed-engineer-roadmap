#!/usr/bin/env python3
"""Write build/INDEX.md — what exists, how long it is, and what is still to write.

    python tools/make_index.py

Reads the programme map and the built PDFs, so it cannot claim a course exists when the
folder is empty, or a page count that is not in the file.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pymupdf
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import programme as P

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
COURSES = ROOT / "courses"


def volume(code: str, kind: str) -> Path | None:
    found = sorted((BUILD / code.lower()).glob(f"{code}-{kind}.pdf"))
    return found[0] if found else None


def pages(path: Path | None) -> int:
    return len(pymupdf.open(path)) if path else 0


def slides(code: str) -> int:
    found = sorted((BUILD / code.lower()).glob("*.pptx"))
    return len(Presentation(str(found[0])).slides) if found else 0


def main() -> int:
    rows, done, threads = [], 0, 0
    for c in P.COURSES:
        book = volume(c.code, "book")
        labs = volume(c.code, "labs")
        exam = volume(c.code, "exam")
        ans = volume(c.code, "answers")
        deck = slides(c.code)
        pages_book, pages_labs, pages_exam = pages(book), pages(labs), pages(exam)
        if book:
            done += 1
        totals = pages_book + pages_labs + pages_exam + pages(ans)
        threads += totals
        rows.append((c, book, pages_book, pages_labs, pages_exam, pages(ans), deck, totals))

    written = sum(1 for r in rows if r[1])
    out = [
        "# Build index",
        "",
        f"**{written}/{len(rows)} courses have a book.** "
        f"{sum(r[7] for r in rows):,} pages built across books, lab manuals, exam papers and "
        "answer books; "
        f"{sum(r[6] for r in rows)} slides.",
        "",
        "Every course in the map is listed, including the ones not yet written, so the gap is "
        "visible rather than guessed. Regenerate with `python tools/build.py --all`, "
        "`python tools/build_slides.py`, then `python tools/make_index.py`.",
        "",
        "| Code | Course | Term | Weeks | Book | Labs | Exam | Answers | Deck | Status |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for c, book, pb, pl, pe, pa, sl, _ in rows:
        status = "written" if book else "planned"
        out.append(
            f"| `{c.code}` | {c.title} | {c.term} | {c.weeks} | "
            f"{pb or '—'} | {pl or '—'} | {pe or '—'} | {pa or '—'} | "
            f"{sl or '—'} | {status} |"
        )

    out += [
        "",
        "## What each volume is",
        "",
        "| File | Contents |",
        "|---|---|",
        "| `FDE-xxx-book.pdf` | Cover, colophon, contents, chapters, reference appendices |",
        "| `FDE-xxx-labs.pdf` | Lab rules, lab specs, acceptance criteria, rubrics, hint ladders |",
        "| `FDE-xxx-exam.pdf` | Timed closed-book paper, 100 marks, pass 70 |",
        "| `FDE-xxx-answers.pdf` | Model answers, partial-credit rules, marking notes, oral-defence rubric |",
        "| `FDE-xxx-slides.pptx` | 16:9 deck, one slide per session, speaker notes |",
        "",
        "## Reading order, first term",
        "",
        "1. `FDE-100-book.pdf` — the job, the machine, the network, one small program.",
        "2. `FDE-100-labs.pdf` — lab 0 (environment), then labs 1–3.",
        "3. `FDE-100-exam.pdf` at the end of week 3, then `FDE-100-answers.pdf`.",
        "",
        "## Courses without a volume yet",
        "",
        "The 41 courses after FDE-100 are scheduled in `PROGRAMME.md` and `CALENDAR.md` but not "
        "yet written. Each is written before the term it belongs to, in the order in §13 of the "
        "redesign spec. `tools/check_course.py --all` lists what is missing.",
        "",
    ]
    (BUILD / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
    print(f"  -> build/INDEX.md ({written}/{len(rows)} written, {threads:,} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
