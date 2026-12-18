#!/usr/bin/env python3
"""Generate a printable course pack for every course that does not have one.

    python tools/make_packs.py            # all courses missing a book/
    python tools/make_packs.py --course fde-210
    python tools/make_packs.py --force    # overwrite hand-written books too (never do this)

A pack is a real, self-contained volume assembled from the course's own material:
the syllabus (why it exists, outcomes, the week-by-week plan, how it is marked), the
assignment briefs, and the quiz paper. It is not a substitute for a written book -
the three pilot courses have hand-written chapters - but it is printable, paginated,
and contains everything a learner needs to work through the course offline.

Generated files, all inside courses/<slug>/book/:

    manifest.json           the course volume
    manifest-answers.json   the answer book (quiz key)
    00-course.md            syllabus, cleaned for print
    01-work.md              assignment briefs
    02-test.md              quiz paper
    deck.md                 one slide per teaching week
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COURSES = ROOT / "courses"

PILOTS = {"fde-100-introduction-to-fde", "fde-101-foundations-of-computing",
          "fde-110-programming-i-python"}
ARCHIVED = {"fde-130-developer-tooling-unix"}


# --------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------

def table_value(text: str, label: str) -> str:
    m = re.search(rf"^\|\s*\*\*{re.escape(label)}\*\*\s*\|([^|]*)\|", text, re.M)
    return m.group(1).strip() if m else ""


def split_h1(text: str) -> tuple[str, str]:
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("# "):
            return line[2:].strip(), "\n".join(lines[i + 1:])
    return "", text


def clean_body(text: str) -> str:
    """Make a course file fit to print as a chapter."""
    text = text.replace("\r\n", "\n")
    # section headings: "## 3. Weekly plan" -> "## Weekly plan" (the builder numbers them)
    text = re.sub(r"^##\s+\d+\.\s*", "## ", text, flags=re.M)
    # the syllabus key/value table has no header row; an empty thead prints as a black bar
    text = re.sub(r"^\|\s*\|\s*\|\s*\n\|-[-|]*\|\s*$", "| Field | Detail |\n|---|---|",
                  text, flags=re.M)
    # local file links are dead on paper - name the thing, not the file
    text = re.sub(r"\[`([^`]+)`\]\([^)]*\)", r"`\1`", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\.md\)", r"\1", text)
    text = text.replace("`quiz-key.md`", "the answer book")
    text = text.replace("`assignments.md`", "the briefs in this volume")
    text = text.replace("`quiz.md`", "the paper in this volume")
    text = text.replace("`syllabus.md`", "the plan of work")
    # section numbers refer to the raw markdown; the book numbers them per chapter instead
    for old, new in (("§3", "the weekly plan"), ("§4", "the study method"),
                     ("§5", "the assessment section"), ("§6", "the auto-graded tests"),
                     ("§7", "the portfolio artefact")):
        text = text.replace(old, new)
    # horizontal rules are handled by the builder's chapter/part structure
    text = re.sub(r"^---\s*$", "", text, flags=re.M)
    # the print design has no emoji: strip them rather than let a font fallback draw one
    text = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]", "", text)
    text = re.sub(r"^(#{2,6})\s+\s*", r"\1 ", text, flags=re.M)
    # a list glued to the paragraph above it is read as one run-on sentence on paper;
    # markdown only starts a list after a blank line
    for _ in range(3):
        text = re.sub(
            r"(?m)^((?![ \t]*(?:[-*+]|\d+\.)\s)(?!\|)(?!>)(?!:)(?!\s*$).*)\n(?=[ \t]*[-*+]\s)",
            r"\1\n\n", text)
        text = re.sub(
            r"(?m)^((?![ \t]*(?:[-*+]|\d+\.)\s)(?!\|)(?!>)(?!:)(?!\s*$).*)\n(?=[ \t]*\d+\.\s)",
            r"\1\n\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def first_sentence(text: str) -> str:
    body = re.split(r"^##\s+\d+\.\s*Why this course exists\s*$", text, flags=re.M)
    if len(body) < 2:
        return ""
    para = body[1].strip().split("\n\n")
    for block in para:
        block = block.strip()
        if block and not block.startswith(("#", "|", ">", "-", "*")):
            block = re.sub(r"`", "", block)
            sentences = re.split(r"(?<=[.!?])\s+", block)
            out = " ".join(sentences[:2])
            return out if len(out) <= 240 else out[:237].rsplit(" ", 1)[0] + "…"
    return ""


def weekly_plan(text: str) -> tuple[list[str], list[list[str]]]:
    """Return (header, rows) of the weekly plan table."""
    m = re.search(r"^\|\s*Week\s*\|.*?^\s*$", text, re.M | re.S)
    if not m:
        return [], []
    lines = [l for l in m.group(0).splitlines() if l.strip().startswith("|")]
    if len(lines) < 2:
        return [], []
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells and cells[0]:
            rows.append(cells)
    return header, rows


def assessment_rows(text: str) -> list[list[str]]:
    m = re.search(r"^\|\s*ID\s*\|.*?^\s*$", text, re.M | re.S)
    if not m:
        return []
    lines = [l for l in m.group(0).splitlines() if l.strip().startswith("|")]
    out = []
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) > 2 and cells[0].startswith("`"):
            out.append(cells)
    return out


def plain(cell: str) -> str:
    cell = re.sub(r"\*\*([^*]+)\*\*", r"\1", cell)
    cell = re.sub(r"\*([^*]+)\*", r"\1", cell)
    cell = re.sub(r"\s{2,}", " ", cell)
    cell = re.sub(r"`([^`]+)`", r"\1", cell)
    cell = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cell)
    return cell.strip()


# --------------------------------------------------------------------------
# generation
# --------------------------------------------------------------------------

def make_deck(code: str, title: str, credits: str, weeks: str, term: str,
              header: list[str], rows: list[list[str]],
              marks: list[list[str]], passage: str) -> str:
    out = ["!!! title", "", "---", "",
           f"# {title}", "", f"!!! section Weeks {weeks} · {credits}", "", "---", ""]

    def col(name: str) -> int | None:
        for i, h in enumerate(header):
            if name.lower() in h.lower():
                return i
        return None

    ci_focus, ci_watch = col("focus"), col("watch")
    ci_work = col("deliverable") or col("deliverables") or col("work")

    for row in rows:
        week = plain(row[0]).replace("**", "")
        focus = plain(row[ci_focus]) if ci_focus is not None and ci_focus < len(row) else ""
        if len(focus) > 62:                      # a slide title is one line, not a paragraph
            focus = focus[:59].rsplit(" ", 1)[0] + "…"
        out.append(f"# Week {week} — {focus}" if focus else f"# Week {week}")
        out.append("")
        if ci_watch is not None and ci_watch < len(row) and plain(row[ci_watch]):
            out.append(f"- Watch / read: {plain(row[ci_watch])}")
        work = plain(row[ci_work]) if ci_work is not None and ci_work < len(row) else ""
        if work and work not in ("—", "-", "–"):
            out.append(f"- Due this week: {work}")
        out += ["", f"> note: Open the course book at this week's plan, then work the practice"
                    f" blocks for this topic in order. Take the quiz before the lab, not after.",
                "", "---", ""]

    if marks:
        out += ["# How this course is marked", ""]
        for cells in marks:
            ident, kind, points = plain(cells[0]), plain(cells[1]), plain(cells[2])
            out.append(f"- {ident} — {kind} · {points} pts")
        out += ["", "> note: Labs and quizzes are steady points; the project is the only artefact"
                    " a hiring manager will ever see.", "", "---", ""]

    if passage:
        out += ["# Why this course exists", "", f"- {passage}",
                "", "> note: Read this slide aloud at the start of the first session.", "", "---", ""]

    out += ["# Where to look things up", "",
            "- The course book, in this volume — chapters follow the weeks",
            "- The free resources listed on each week's slide",
            "- The answer book, but only after you have written your answers down",
            "", "> note: All listed resources are free at the time of writing.", ""]
    return "\n".join(out)


def build_course(folder: Path, force: bool) -> str:
    syllabus = folder / "syllabus.md"
    if not syllabus.exists():
        return "skip (no syllabus)"
    book = folder / "book"
    if (book / "manifest.json").exists() and not force:
        return "skip (book exists)"

    text = syllabus.read_text(encoding="utf-8")
    raw_title, body = split_h1(text)
    m = re.match(r"(FDE-\d+)\s*·\s*(.+)", raw_title)
    code, title = (m.group(1), m.group(2).strip()) if m else (folder.name.split("-")[0].upper(), raw_title)

    credits = table_value(text, "Credits") or ""
    weeks_field = table_value(text, "Weeks") or ""
    weeks, _, term = weeks_field.partition("·")
    weeks, term = weeks.strip(), term.strip()
    prereq = table_value(text, "Prerequisites") or ""

    plans_h, plans_r = weekly_plan(text)
    marks = assessment_rows(text)
    passage = first_sentence(text)

    book.mkdir(exist_ok=True)
    loop_figure = (
        ":::figure ../../_shared/fde-loop.svg \"The six-stage loop every course in this "
        "programme serves: discover, prototype, deploy, operate, prove, tell.\"\n:::\n"
    )
    (book / "00-course.md").write_text(
        f"# {title}\n\n{loop_figure}\n" + clean_body(body), encoding="utf-8")
    (book / "01-work.md").write_text(
        "# The work\n\n" + clean_body(split_h1((folder / "assignments.md").read_text(encoding="utf-8"))[1])
        if (folder / "assignments.md").exists() else "# The work\n\n", encoding="utf-8")
    (book / "02-test.md").write_text(
        "# Test yourself\n\n" + clean_body(split_h1((folder / "quiz.md").read_text(encoding="utf-8"))[1])
        if (folder / "quiz.md").exists() else "# Test yourself\n\n", encoding="utf-8")

    points = 0
    for cells in marks:
        try:
            points = max(points, sum(int(re.sub(r"\D", "", c[2])) for c in marks if re.sub(r"\D", "", c[2])))
        except ValueError:
            pass

    manifest = {
        "code": code,
        "slug": "book",
        "title": title,
        "short": title.split(":")[0],
        "lede": passage or f"The complete materials for {code}: the week-by-week plan, the assignment briefs and the quiz paper, in one printable volume.",
        "motif": title[0].upper(),
        "programme": "Certificate in Forward Deployed Engineering",
        "credits": credits,
        "weeks": weeks,
        "term": term,
        "author": "the programme author",
        "shelf": "24 books",
        "mark": f"FDE · {code.split('-')[1]}",
        "about": (f"The course pack for {code} {title}. It contains the syllabus and its "
                  f"week-by-week plan, every assignment brief with its rubric, and the quiz "
                  f"paper — everything needed to work through the course on paper. "
                  f"Prerequisite: {prereq}." if prereq else
                  f"The course pack for {code} {title}, containing the syllabus, the assignment "
                  f"briefs and the quiz paper."),
        "parts": [
            {"kicker": "The course", "title": "Plan of work",
             "blurb": "Why the course exists, what you will be able to do at the end, the week"
                      " it happens, and where to watch or read it.",
             "chapters": [{"file": "00-course.md", "kicker": f"{code} · Plan of work",
                           "toc": f"{title} — the plan of work"}]},
            {"kicker": "The work", "title": "Assignment briefs",
             "blurb": "Every brief, its rubric and its due week. Read the rubric before you start,"
                      " not after.",
             "chapters": [{"file": "01-work.md", "kicker": f"{code} · Assignments",
                           "toc": "The work — briefs and rubrics"}]},
            {"kicker": "The check", "title": "Quiz paper",
             "blurb": "Closed book, timed. Answers live in the answer book so this volume can be"
                      " handed to somebody else.",
             "chapters": [{"file": "02-test.md", "kicker": f"{code} · Quiz and exam",
                           "toc": "Test yourself — the paper"}]},
        ],
    }
    (book / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")

    answers = {
        "code": code,
        "slug": "answers",
        "title": "Answer Book",
        "short": "Answers & marking notes",
        "lede": f"Marking companion to {code} {title}. Keep it closed until you have written your answers down.",
        "motif": title[0].upper(),
        "programme": "Certificate in Forward Deployed Engineering",
        "credits": f"Companion to {code} · {credits}".strip(),
        "weeks": weeks,
        "term": term,
        "author": "the programme author",
        "shelf": "24 books",
        "mark": "FDE · Answer book",
        "about": (f"The marking companion to the {code} course pack: quiz and exam answers with "
                  f"the notes that explain what a half-correct answer is missing."),
        "parts": [{
            "kicker": "Marking", "title": "Keys and guides",
            "blurb": "Mark in a different colour, on the day you submit.",
            "chapters": [{"file": "../quiz-key.md", "kicker": f"{code} · Quiz and exam",
                          "toc": "Answers, with marking notes"}],
        }],
    }
    (book / "manifest-answers.json").write_text(
        json.dumps(answers, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    (book / "deck.md").write_text(
        make_deck(code, title, credits, weeks, term, plans_h, plans_r, marks, passage),
        encoding="utf-8")
    return f"built ({len(plans_r)} week slides, {len(marks)} assessments)"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", help="one course folder prefix, e.g. fde-210")
    ap.add_argument("--force", action="store_true", help="overwrite existing manifests")
    args = ap.parse_args()

    folders = sorted(p for p in COURSES.iterdir() if p.is_dir() and p.name.startswith("fde-"))
    for folder in folders:
        if folder.name in PILOTS or folder.name in ARCHIVED:
            continue
        if args.course and not folder.name.startswith(args.course):
            continue
        print(f"  {folder.name:<40} {build_course(folder, args.force)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
