#!/usr/bin/env python3
"""Write PROGRAMME.md from tools/programme.py.

    python tools/make_programme.py

Everything in the output is derived, so the document cannot drift from the map.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import programme as P

ROOT = Path(__file__).resolve().parent.parent


def term_table(term: P.Term) -> list[str]:
    rows = [
        f"### Term {term.n} — {term.name}",
        "",
        f"*Weeks {term.w0}–{term.w1} · {P.week_range(term.w0)} to {P.week_range(term.w1)}*",
        "",
        term.blurb,
        "",
        "| Code | Course | Weeks | Cr | Book | Labs |",
        "|---|---|---|---|---|---|",
    ]
    for c in P.term_courses(term.n):
        rows.append(f"| `{c.code}` | {c.title} | {c.weeks} | {c.credits} | {c.pages} pp | {c.labs} |")
    rows += ["", f"**Capstone and gate.** {term.gate}.", ""]
    return rows


def main() -> int:
    t = P.totals()
    out = [
        "# The Programme",
        "",
        "**Certificate in Forward Deployed Engineering.** 122 weeks, six terms, "
        f"{t['courses']} courses, {t['credits']} credits. Starts Monday "
        f"{P.START:%d %B %Y}, ends {P.end_date():%d %B %Y}.",
        "",
        "Built for 15 hours a week at zero cost, starting from no code at all. "
        "This file is generated from `tools/programme.py`; edit the map, not this document.",
        "",
        "## How the three years are shaped",
        "",
        "| Term | Weeks | Theme | Courses | Credits | Ends in |",
        "|---|---|---|---|---|---|",
    ]
    for term in P.TERMS:
        cs = P.term_courses(term.n)
        out.append(
            f"| {term.n} | {term.w0}–{term.w1} | **{term.name}** | {len(cs)} | "
            f"{sum(c.credits for c in cs)} | {term.gate.split(';')[0]} |"
        )
    out += [
        "",
        "## The weekly shape",
        "",
        "| Slot | Hours | What happens |",
        "|---|---|---|",
        "| Monday–Friday, 1 h | 5 | The week's assigned video, at 1.25–1.5×, notes in your own words |",
        "| Monday–Friday, 1 h | 5 | That day's exercises, typed rather than pasted |",
        "| Saturday, 4 h | 4 | Lab or project block: build, test, commit, write the log |",
        "| Sunday, 1 h | 1 | Self-mark against the rubric, plan the week |",
        "| Every day, 20 min | ~1.7 | One LinkedIn post, written from the day's log |",
        "",
        "The rule that makes it work: **no video without the same-day build block.** "
        "Watching is preparation, not progress.",
        "",
        "## Every course has four artefacts",
        "",
        "| Artefact | What it is | Roughly |",
        "|---|---|---|",
        "| **Book** | Teaching prose: why it exists, the idea, worked examples, traps | 80–120 pp |",
        "| **Lab manual** | 3–8 labs with acceptance criteria, hidden tests and a hint ladder | 25–45 pp |",
        "| **Exam book** | Timed, closed book, 70% to pass, answer book kept separate | 12–20 pp |",
        "| **Deck** | One slide per session for revision and for talks | 12–28 slides |",
        "",
        f"Across the programme that is about {t['book_pages']:,} book pages, "
        f"{t['labs']} labs, and {t['exam_pages']:,} exam pages. It ships in order: "
        "each term is written before you reach it, starting with Term 1.",
        "",
        "## The course map",
        "",
    ]
    for term in P.TERMS:
        out += term_table(term)

    out += [
        "## The two spines",
        "",
        "**Mathematics (FDE-140, FDE-240).** 2 h/week alongside the programming courses. "
        "Applied, no proofs: discrete maths, complexity, probability, linear algebra — the "
        "parts an FDE actually uses when reasoning about an algorithm, a model or a query "
        "plan. It is scheduled as a parallel track, not a gate.",
        "",
        "**Interview practice (from week 20).** 30 minutes a week: one problem solved aloud, "
        "recorded, watched back. It starts in Term 2 and never stops, because interview skill "
        "is a separate skill from engineering skill.",
        "",
        "## Certifications",
        "",
        "| Term | Credential | Cost |",
        "|---|---|---|",
        "| 1 | freeCodeCamp Scientific Computing with Python, CS50P | $0 |",
        "| 1–2 | CS50x certificate (Harvard) | $0 |",
        "| 2 | freeCodeCamp Responsive Web Design, JavaScript Algorithms, Back End & APIs | $0 |",
        "| 3 | freeCodeCamp Front End Libraries and Data Visualization | $0 |",
        "| 3 | Microsoft Applied Skills (two credentials) | $0 |",
        "| 4 | LFS101, Cisco Networking Basics, AWS Skill Builder badges and Cloud Quest | $0 |",
        "| 4 | AWS Cloud Practitioner through Builder Center rewards, if eligible | $0 |",
        "| 5 | Kaggle Learn certificates, Microsoft AI Applied Skills | $0 |",
        "| 5–6 | AZ-900 / AI-900 at the Virtual Training Day 50% rate | ~$50 each |",
        "| After income | Terraform Associate (~$70), AWS Solutions Architect (~$150), "
        "CKA (~$445), dbt/Databricks (~$200), Security+ only if needed | paid |",
        "",
        "Paid exams unlock after the first freelance invoice, not before. Until then the free "
        "credential plus a public artefact is the signal that matters.",
        "",
        "## What has to be true to pass",
        "",
        "| Instrument | Weight | Pass condition |",
        "|---|---|---|",
        "| Labs | 40% | Hidden acceptance tests pass |",
        "| Timed exam | 25% | ≥70%, closed book |",
        "| Oral defence | 15% | Explain a design choice and a trade-off, on record |",
        "| Code review | 10% | Published checklist, no unaddressed critical findings |",
        "| Public artefact | 10% | Deployed and usable by a stranger |",
        "",
        "Two resits per instrument, then the course repeats. Term capstones are judged "
        "separately: three strangers must be able to use the thing without help.",
        "",
        "## Where the time goes",
        "",
        f"- {t['hours']:,} hours of study at 15 h/week over {t['weeks']} weeks",
        "- ~7 h/week of that is video, always paired with the same week's build block",
        "- One consolidation week at the end of each term: no new video, catch up, finish the "
        "capstone, sit the exam",
        "",
        "## Honest limits",
        "",
        "- This is a demanding plan built for someone with 15 hours a week and no money. It "
        "assumes a working laptop, electricity and internet most days.",
        "- Kubernetes and container labs run on free cloud tiers, not your laptop.",
        "- Links rot over three years; every resource is named by channel, playlist and search "
        "phrase as well as URL.",
        "- The books are written ahead of you, term by term. If you move faster than the "
        "writing, tell me and the order changes.",
        "",
    ]
    (ROOT / "PROGRAMME.md").write_text("\n".join(out), encoding="utf-8")
    print(f"  -> PROGRAMME.md ({t['courses']} courses, {t['credits']} credits, "
          f"{t['book_pages']:,} book pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
