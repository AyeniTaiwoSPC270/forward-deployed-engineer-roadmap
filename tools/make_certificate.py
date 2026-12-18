#!/usr/bin/env python3
"""Write printable certificates to build/certificates/.

    python tools/make_certificate.py --name "Ada Lovelace"

Writes one programme certificate and six term certificates as HTML, sized for A4 landscape.
Open the file and print to PDF: Ctrl-P, landscape, no margins, background graphics on.

Nothing is claimed that the evidence does not support: the certificate lists the badges the
register says are earned, and prints "in progress" when the count is short.
"""

from __future__ import annotations

import argparse
import csv
import html
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import programme as P

ROOT = Path(__file__).resolve().parent.parent
PROGRESS = ROOT / "progress"
OUT = ROOT / "build" / "certificates"

CSS = """
@page { size: A4 landscape; margin: 0; }
body { margin: 0; font-family: Georgia, 'Times New Roman', serif; background: #f7f5f0; }
.sheet { width: 297mm; height: 210mm; box-sizing: border-box; padding: 18mm 20mm;
         border: 1px solid #d8d2c4; position: relative; background: #fffdf8; }
.frame { position: absolute; inset: 8mm; border: 2px solid #9a8f78; }
.inner { position: relative; height: 100%; display: flex; flex-direction: column; }
.brand { font-size: 9pt; letter-spacing: .35em; text-transform: uppercase; color: #7a6f5a; }
h1 { font-size: 30pt; margin: 4mm 0 1mm; font-weight: normal; }
.sub { font-size: 11pt; color: #554d3e; margin-bottom: 8mm; }
.name { font-size: 24pt; border-bottom: 1px solid #9a8f78; padding-bottom: 2mm; display: inline-block; }
.body { font-size: 11pt; line-height: 1.5; max-width: 200mm; margin-top: 6mm; }
.gate { font-size: 10pt; color: #554d3e; margin-top: 4mm; font-style: italic; }
.facts { margin-top:auto; display: flex; gap: 18mm; font-size: 9pt; color: #554d3e; }
.facts b { display: block; color: #2b2418; font-size: 10pt; }
.sig { position: absolute; right: 0; bottom: 0; text-align: center; font-size: 9pt; color: #554d3e; }
.sig .line { width: 60mm; border-top: 1px solid #554d3e; padding-top: 2mm; margin-top: 12mm; }
.status { position: absolute; right: 0; top: 0; font-size: 9pt; letter-spacing: .2em;
          text-transform: uppercase; color: #9a6b3f; }
"""


def read_csv(name: str) -> list[dict]:
    path = PROGRESS / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return [row for row in csv.DictReader(handle)]


def truthy(value) -> bool:
    return str(value or "").strip().lower() in ("yes", "true", "1", "y")


def earned_courses() -> set[str]:
    labs = read_csv("labs.csv")
    exams = read_csv("exams.csv")
    build = ROOT / "build"
    earned = set()
    for course in P.COURSES:
        book = (build / course.code.lower() / f"{course.code}-book.pdf").exists()
        passed_labs = {str(r.get("lab_id", "")).strip() for r in labs
                       if str(r.get("course", "")).strip().upper() == course.code and truthy(r.get("passed"))}
        exam_ok = any(str(r.get("course", "")).strip().upper() == course.code and truthy(r.get("passed"))
                      for r in exams)
        if book and (not course.labs or len(passed_labs) >= course.labs) and exam_ok:
            earned.add(course.code)
    return earned


def sheet(title: str, subtitle: str, name: str, body: str, gate: str,
          facts: list[tuple[str, str]], status: str) -> str:
    fact_html = "".join(f"<div><b>{html.escape(v)}</b>{html.escape(k)}</div>" for k, v in facts)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)} — {html.escape(name)}</title>
<style>{CSS}</style></head>
<body><div class="sheet"><div class="frame"></div><div class="inner">
<div class="status">{html.escape(status)}</div>
<div class="brand">Certificate in Forward Deployed Engineering</div>
<h1>{html.escape(title)}</h1>
<div class="sub">{html.escape(subtitle)}</div>
<div class="name">{html.escape(name)}</div>
<div class="body">{body}</div>
<div class="gate">{html.escape(gate)}</div>
<div class="facts">{fact_html}</div>
<div class="sig"><div class="line">Programme director</div></div>
</div></div></body></html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="This learner")
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    earned = earned_courses()

    programme_status = "awarded" if len(earned) == len(P.COURSES) else "in progress"
    programme = sheet(
        "Certificate of Completion",
        "Awarded for completing the 42-course programme and the five projects",
        args.name,
        "Having completed 42 courses across six terms — foundations, software craft, product and "
        "platform, infrastructure, data and AI, and client delivery — and having shipped five "
        "projects used by strangers without help.",
        "Capstone engagement judged by three people who did not build it.",
        [("Course badges", f"{len(earned)} / {len(P.COURSES)}"),
         ("Credits", "114"),
         ("Weeks", "122"),
         ("Date", args.date)],
        programme_status,
    )
    (OUT / "programme-certificate.html").write_text(programme, encoding="utf-8")

    written = []
    for term in P.TERMS:
        courses = [c for c in P.COURSES if c.term == term.n]
        got = [c for c in courses if c.code in earned]
        status = "awarded" if len(got) == len(courses) else "in progress"
        page = sheet(
            f"Term {term.n} — {term.name}",
            f"Weeks {term.w0}–{term.w1} · {sum(c.credits for c in courses)} credits",
            args.name,
            html.escape(term.blurb),
            f"Gate: {term.gate}",
            [("Course badges", f"{len(got)} / {len(courses)}"),
             ("Pages read", f"{sum(c.pages for c in got):,}"),
             ("Labs", f"{sum(c.labs for c in got)}"),
             ("Date", args.date)],
            status,
        )
        path = OUT / f"term-{term.n}-{term.name.lower().replace(' ', '-')}.html"
        path.write_text(page, encoding="utf-8")
        written.append(path)

    print(f"-> {OUT.relative_to(ROOT)} (1 programme, {len(written)} term certificates, "
          f"{len(earned)}/{len(P.COURSES)} course badges earned)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
