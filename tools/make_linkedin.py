#!/usr/bin/env python3
"""Generate LINKEDIN-PLAYBOOK.md and progress/posts.csv.

    python tools/make_linkedin.py

The schedule is derived from the programme map, so a weekday post exists for every week
of the three years and names the course that week is actually about.
"""

from __future__ import annotations

import csv
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import programme as P
from linkedin_data import FORMATS, PROMPTS, RHYTHM

ROOT = Path(__file__).resolve().parent.parent

# Monday is proof, Tuesday teaches, Wednesday builds, Thursday repairs, Friday receipts.
DAY_PLAN = {
    0: {"format": [1], "cats": ["proof"]},
    1: {"format": [5, 6], "cats": ["teach"]},
    2: {"format": [3, 7, 2], "cats": ["build"]},
    3: {"format": [4, 9], "cats": ["fail"]},
    4: {"format": [8, 11, 12], "cats": ["numbers", "essay", "people"]},
}

TERM_ARC = [
    ("Term 1", "Weeks 1–20", "Learning out loud",
     "You have no artefacts yet, so the posts are the artefacts: a trace of a beginner "
     "reading errors properly. Expect 3–12 impressions per post. Post anyway."),
    ("Term 2", "Weeks 21–40", "First things that run",
     "Small apps appear. Screenshots beat sentences. Start every post with an image and "
     "the three-bullet shape; people read those and skip the essays."),
    ("Term 3", "Weeks 41–60", "Product thinking",
     "You begin writing for a user who is not you. Post the decisions: what you cut, what "
     "you measured, what the user said. This is the term that reads like an engineer."),
    ("Term 4", "Weeks 61–82", "Under the floorboards",
     "Infrastructure work photographs badly, so narrate it: the failure, the fix, the "
     "number that moved. This is where posts start attracting working engineers."),
    ("Term 5", "Weeks 83–104", "Data and models",
     "Results with error bars, evals with numbers, and one honest post about something "
     "that did not work. Resist the temptation to sound impressed by your own stack."),
    ("Term 6", "Weeks 105–122", "Delivery",
     "The capstone, the on-call story, the handover. Write for the person who will "
     "inherit the system. This term's posts are the ones recruiters read twice."),
]


def schedule() -> list[dict]:
    by_cat: dict[str, list[int]] = {}
    for idx, (cat, _) in enumerate(PROMPTS, start=1):
        by_cat.setdefault(cat, []).append(idx)

    rows, cat_cursor = [], {c: 0 for c in by_cat}
    for week in range(1, P.WEEKS + 1):
        monday = P.week_start(week)
        courses = P.courses_in_week(week)
        course = " + ".join(c.code for c in courses) or "—"
        for offset in range(5):
            plan = DAY_PLAN[offset]
            day = monday + timedelta(days=offset)
            fmt = plan["format"][(week + offset) % len(plan["format"])]
            cat = plan["cats"][week % len(plan["cats"])]
            pool = by_cat[cat]
            prompt_id = pool[cat_cursor[cat] % len(pool)]
            cat_cursor[cat] += 1
            rows.append({
                "date": day.isoformat(),
                "week": week,
                "term": P.term_of_week(week).n,
                "course": course,
                "format": fmt,
                "prompt_id": prompt_id,
                "prompt": next(p for i, (_, p) in enumerate(PROMPTS, 1) if i == prompt_id),
                "status": "",
            })
    return rows


def playbook(rows: list[dict]) -> str:
    posts = len(rows)
    first, last = rows[0]["date"], rows[-1]["date"]
    out = [
        "# The posting plan",
        "",
        f"{posts} weekday posts from {first} to {last}, five a week for three years, "
        "one every weekday. The schedule is generated from the programme map, so each post "
        "belongs to the course you are actually studying that week.",
        "",
        "Regenerate with `python tools/make_linkedin.py`. Tick progress in "
        "`progress/posts.csv`.",
        "",
        "---",
        "",
        "## What this is for, and what it is not",
        "",
        "This is not personal branding. It is a forcing function with a public receipt.",
        "",
        "Writing a post about a bug requires you to know what the bug was. Writing an "
        "explanation requires you to understand the thing. In a self-taught programme with "
        "no classmates and no deadlines, those two requirements are most of the discipline.",
        "",
        "Three rules keep it honest:",
        "",
        "1. **Only post what happened.** No invented projects, no hypothetical users, no "
        "borrowed metrics.",
        "2. **Never post a secret or a private URL.** Screenshot your own terminal, not a "
        "client's system.",
        "3. **A skipped day is fine; a faked day is not.** The schedule has slack built in "
        "for illness, exams, and the weeks when nothing worked.",
        "",
        "The secondary effect, which you should not optimise for directly, is that after "
        "about eighteen months of this, hiring managers arrive already knowing what you can do.",
        "",
        "---",
        "",
        "## Set up the profile once",
        "",
        "One sitting, then leave it alone except for the headline.",
        "",
        "- **Photo.** Plain background, one colour shirt, shoulders visible, natural light. "
        "A phone photo against a wall is enough; do not use an avatar or a logo.",
        "- **Headline.** The pattern that works: `Learning to build and ship software · "
        "Forward-deployed engineering, 2026–2029`. Change it once a term, not weekly.",
        "- **About.** Four short paragraphs: what you are doing now, what you are learning, "
        "what you have built so far (link one thing), what you want next. No adjectives "
        "about passion.",
        "- **Featured.** One link: your public repository or the deployed capstone. Update "
        "it when something better exists.",
        "- **Experience.** Add the programme as an entry only if you can describe it as work: "
        "`Self-directed engineering programme, 15 h/week, 42 courses`. Honest, checkable.",
        "",
        "---",
        "",
        "## The weekly rhythm",
        "",
        "Five posts, one per weekday, each tied to what that day's study actually produced. "
        "Twenty minutes to write, twenty minutes to reply.",
        "",
        "| Day | Job of the post | Formats | What it looks like |",
        "|---|---|---|---|",
    ]
    for day, job, fmts, note in RHYTHM:
        out.append(f"| {day} | {job} | {fmts} | {note} |")
    out += [
        "",
        "Fridays are the only posts that may be longer than 250 words. Everything else "
        "fits on one phone screen without scrolling twice.",
        "",
        "---",
        "",
        "## The twelve formats",
        "",
        "Rotate formats rather than inventing new ones. A format you have used thirty times "
        "takes eight minutes; a new one takes forty.",
        "",
    ]
    for f in FORMATS:
        out += [
            f"### {f['id']}. {f['name']}",
            "",
            f"*Best on:* {f['when']}",
            "",
            f"{f['shape']}",
            "",
            f"> {f['example']}",
            "",
        ]
    out += [
        "---",
        "",
        "## The three-year arc",
        "",
        "The same five slots, a different job each term. What changes is the material, not "
        "the discipline.",
        "",
        "| Term | Weeks | Theme | What the posts become |",
        "|---|---|---|---|",
    ]
    for term, weeks, theme, desc in TERM_ARC:
        out.append(f"| {term} | {weeks} | {theme} | {desc} |")
    out += [
        "",
        "---",
        "",
        "## How to use the 150 prompts",
        "",
        "Each weekday draws from a category: Monday proof, Tuesday teaching, Wednesday "
        "building, Thursday failure, Friday numbers or essays or people. Prompts are consumed "
        "in order and wrap around, so the set lasts about five months and comes back around "
        "four times in three years — by then your answer should be completely different.",
        "",
        "- Open `progress/posts.csv`, find today, read the prompt and the assigned format.",
        "- Answer from this week's real work. Ten minutes of writing, not an hour of editing.",
        "- Mark the row `done`, or `skipped` with one word why. Skipping is data.",
        "- If a prompt cannot be answered honestly this week, swap it with another in the "
        "same category and say so in the row.",
        "",
        "Do not batch-write a month of posts. The material comes from the week.",
        "",
        "---",
        "",
        "## The 150 prompts",
        "",
    ]
    groups = {
        "proof": "Proof of work", "log": "Learning log", "teach": "Teach one thing",
        "build": "Build in public", "fail": "Failure and repair",
        "numbers": "Numbers", "essay": "Essays", "people": "People",
    }
    current = None
    for idx, (cat, text) in enumerate(PROMPTS, start=1):
        if cat != current:
            current = cat
            out += ["", f"### {groups[cat]}", ""]
        out.append(f"{idx}. {text}")
    out += [
        "",
        "---",
        "",
        "## Recycling, and what not to do",
        "",
        "After eight weeks you may reuse a format, never a post. If you want to revisit a "
        "topic, write the version your current self would write and say what changed.",
        "",
        "What not to do:",
        "",
        "- No 'excited to announce' without the thing announced.",
        "- No engagement-bait questions you do not need answered.",
        "- No AI-generated posts about learning; the writing is the learning.",
        "- No hashtag walls. Three at most, only if they are real communities.",
        "- No screenshots of other people's dashboards with your caption on top.",
        "- No daily streak announcements. The work is the announcement.",
        "",
        "---",
        "",
        "## Reply routine",
        "",
        "Twenty minutes, same slot each day:",
        "",
        "1. Reply to every comment on your last two posts, with substance, not thanks.",
        "2. Comment on three posts by people one step ahead of you. Ask a real question.",
        "3. Follow five people per week who do the job you want, and read what they argue about.",
        "",
        "Posting without replying is a diary. Replying is how a stranger becomes a contact.",
        "",
        "---",
        "",
        "## First five posts, scripted",
        "",
        "Week 1, so you are not staring at a blank box:",
        "",
        "**Monday (format 1).** `Day one of a three-year plan to become a forward-deployed "
        "engineer. 42 courses, 15 hours a week, starting with how a request reaches a server. "
        "I will post what I actually do, including the weeks it goes badly.`",
        "",
        "**Tuesday (format 5).** Explain what DNS does in five sentences, ending with the one "
        "thing you still cannot explain.",
        "",
        "**Wednesday (format 2).** Screenshot of your terminal after Lab 0. Three bullets: "
        "environment works, three things broke, next is the trace lab.",
        "",
        "**Thursday (format 4).** The first error message you did not understand, and how you "
        "read it the second time.",
        "",
        "**Friday (format 8).** Hours studied, what got finished, what slipped. Numbers only "
        "you can check.",
        "",
        "---",
        "",
        "## The only metrics worth watching",
        "",
        "| Metric | Check | Healthy |",
        "|---|---|---|",
        "| Posts written from real work | `progress/posts.csv` | 8 in any 10 weekdays |",
        "| Replies received per post | LinkedIn notifications | Rising across a term |",
        "| Profile views | Analytics | 3–5× baseline by week 40 |",
        "| Inbound conversations | DMs, comments | One a month by term 3 |",
        "| Artefacts a stranger can use | Your own audit | One per course, minimum |",
        "",
        "Impressions are noise for the first year. Write for the person who will read your "
        "posts in 2029, because that is the person who will hire you.",
        "",
        "---",
        "",
        "## Files",
        "",
        "| File | What it is |",
        "|---|---|",
        "| `LINKEDIN-PLAYBOOK.md` | This document, regenerated by `tools/make_linkedin.py` |",
        "| `progress/posts.csv` | Every scheduled post with date, course, format, prompt, status |",
        "| `tools/linkedin_data.py` | The 12 formats and the 150 prompts, editable |",
        "",
        f"Total: {posts} scheduled posts across {P.WEEKS} weeks.",
        "",
    ]
    return "\n".join(out)


def main() -> int:
    rows = schedule()
    (ROOT / "LINKEDIN-PLAYBOOK.md").write_text(playbook(rows), encoding="utf-8")

    path = ROOT / "progress" / "posts.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["date", "week", "term", "course", "format",
                                           "prompt_id", "prompt", "status"])
        w.writeheader()
        w.writerows(rows)

    cats = {}
    for cat, _ in PROMPTS:
        cats[cat] = cats.get(cat, 0) + 1
    print(f"  -> LINKEDIN-PLAYBOOK.md ({len(rows)} posts, {len(PROMPTS)} prompts)")
    print(f"  -> progress/posts.csv")
    print(f"     prompt categories: {cats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
