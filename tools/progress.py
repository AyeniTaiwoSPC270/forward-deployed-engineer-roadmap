#!/usr/bin/env python3
"""Build progress/STATUS.md from the CSVs in progress/ and the built PDFs.

    python tools/progress.py              # write progress/STATUS.md
    python tools/progress.py --week 12    # pretend it is week 12
    python tools/progress.py --check      # exit 1 when the week is behind

The dashboard (LEARNER-DASHBOARD.md) is written by hand and holds the weekly log.
This tool never touches it. It writes one generated page that the dashboard links to,
so the numbers are always derived from evidence rather than memory.
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import programme as P

ROOT = Path(__file__).resolve().parent.parent
PROGRESS = ROOT / "progress"
BUILD = ROOT / "build"
OUT = PROGRESS / "STATUS.md"

HOURS_TARGET = 15
HOURS_FLOOR = 10


def read_csv(name: str) -> list[dict]:
    path = PROGRESS / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return [row for row in csv.DictReader(handle)]


def as_int(value, default: int = 0) -> int:
    try:
        return int(float(str(value).strip()))
    except (TypeError, ValueError):
        return default


def as_float(value, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def current_week(today: date) -> int:
    delta = (today - P.START).days
    return max(1, min(P.WEEKS, delta // 7 + 1))


def written_courses() -> set[str]:
    found = set()
    for course in P.COURSES:
        folder = BUILD / course.code.lower()
        if (folder / f"{course.code}-book.pdf").exists():
            found.add(course.code)
    return found


def collect(week: int) -> dict:
    weeks = read_csv("weeks.csv")
    labs = read_csv("labs.csv")
    exams = read_csv("exams.csv")
    certs = read_csv("certs.csv")
    posts = read_csv("posts.csv")
    interviews = read_csv("interviews.csv")

    logged = sum(as_float(row.get("actual_h")) for row in weeks)
    planned = sum(as_float(row.get("planned_h")) for row in weeks)
    video = sum(as_float(row.get("video_h")) for row in weeks)
    build = sum(as_float(row.get("build_h")) for row in weeks)

    this_week = [row for row in weeks if as_int(row.get("week")) == week]
    week_hours = sum(as_float(row.get("actual_h")) for row in this_week)

    labs_passed = [row for row in labs if str(row.get("passed", "")).strip().lower() in ("yes", "true", "1", "y")]
    exams_passed = [row for row in exams if str(row.get("passed", "")).strip().lower() in ("yes", "true", "1", "y")]
    certs_earned = [row for row in certs if str(row.get("date", "")).strip()]
    posts_done = [row for row in posts if str(row.get("status", "")).strip().lower() in ("posted", "done", "yes", "1")]
    interviews_done = [row for row in interviews if str(row.get("stage", "")).strip()]

    return {
        "week": week,
        "logged": logged,
        "planned": planned,
        "video": video,
        "build": build,
        "week_hours": week_hours,
        "labs": labs_passed,
        "exams": exams_passed,
        "certs": certs_earned,
        "posts": posts_done,
        "interviews": interviews_done,
        "written": written_courses(),
    }


def term_table(data: dict) -> list[str]:
    lines = ["| Term | Weeks | Theme | Courses written | Credits | Status |", "|---|---|---|---|---|---|"]
    for term in P.TERMS:
        courses = [c for c in P.COURSES if c.term == term.n]
        done = [c for c in courses if c.code in data["written"]]
        credits = sum(c.credits for c in done)
        total = sum(c.credits for c in courses)
        if data["week"] < term.w0:
            status = "later"
        elif data["week"] > term.w1:
            status = "done" if len(done) == len(courses) else "closed"
        else:
            status = "current"
        lines.append(
            f"| {term.n} | {term.w0}–{term.w1} | {term.name} | {len(done)} / {len(courses)} | "
            f"{credits} / {total} | {status} |"
        )
    return lines


def course_rows(data: dict, week: int) -> list[str]:
    lines = ["| Course | Weeks | Book | Labs | Exam | Status |", "|---|---|---|---|---|---|"]
    for course in P.COURSES:
        if course.w0 > week + 2:
            continue
        book = "built" if course.code in data["written"] else "not built"
        labs = [row for row in data["labs"] if str(row.get("course", "")).strip().upper() == course.code]
        exam = [row for row in data["exams"] if str(row.get("course", "")).strip().upper() == course.code]
        if course.w1 < week:
            status = "past"
        elif course.w0 <= week <= course.w1:
            status = "**now**"
        else:
            status = "next"
        lines.append(
            f"| `{course.code}` {course.title} | {course.weeks} | {book} | "
            f"{len(labs)} / {course.labs} | {len(exam)} | {status} |"
        )
    return lines


def next_weeks(week: int) -> list[str]:
    lines = ["| Week | Dates | Courses running | Assessment due |", "|---|---|---|---|"]
    for offset in range(0, 3):
        number = week + offset
        if number > P.WEEKS:
            break
        running = [c for c in P.COURSES if c.w0 <= number <= c.w1]
        names = ", ".join(f"`{c.code}`" for c in running) or "—"
        due = "term exam" if number in (20, 42, 62, 84, 104, 122) else "course lab"
        lines.append(f"| {number} | {P.week_range(number)} | {names} | {due} |")
    return lines


def build_report(week: int, data: dict, today: date) -> str:
    term = P.term_of_week(week)
    running = [c for c in P.COURSES if c.w0 <= week <= c.w1]
    pace = "green"
    if data["week_hours"] < HOURS_FLOOR:
        pace = "red"
    elif data["week_hours"] < HOURS_TARGET:
        pace = "amber"

    lines = [
        "# Status — generated",
        "",
        f"**Generated for week {week} of {P.WEEKS}** ({P.week_range(week)}) · term {term.n}, {term.name}",
        f"**Today:** {today.isoformat()} · **Programme start:** {P.START.isoformat()}",
        "",
        "This page is generated by `python tools/progress.py`. Do not edit it by hand; edit the",
        "CSVs in `progress/` and regenerate. The weekly log lives in `LEARNER-DASHBOARD.md`.",
        "",
        "## This week",
        "",
        "| | |",
        "|---|---|",
        f"| Hours logged this week | {data['week_hours']:.1f} / {HOURS_TARGET} (floor {HOURS_FLOOR}) |",
        f"| Pace | {pace} |",
        f"| Courses running | {', '.join(f'`{c.code}`' for c in running) or '—'} |",
        f"| Hours logged, programme | {data['logged']:.1f} / 1,830 |",
        f"| Split | video {data['video']:.1f} h · build {data['build']:.1f} h |",
        "",
        "## Evidence",
        "",
        "| | |",
        "|---|---|",
        f"| Labs passed | {len(data['labs'])} |",
        f"| Exams passed | {len(data['exams'])} |",
        f"| Certifications earned | {len(data['certs'])} |",
        f"| Posts published | {len(data['posts'])} |",
        f"| Interviews logged | {len(data['interviews'])} |",
        f"| Books built | {len(data['written'])} / {len(P.COURSES)} |",
        "",
        "## Terms",
        "",
        *term_table(data),
        "",
        "## Courses near you",
        "",
        *course_rows(data, week),
        "",
        "## The next three weeks",
        "",
        *next_weeks(week),
        "",
        "## If the week collapsed",
        "",
        "Protect the lab and the Sunday review. Let the video go. Log the hours you did, honestly;",
        "a dashboard that flatters you is worse than no dashboard.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", type=int, help="pretend it is this week")
    ap.add_argument("--check", action="store_true", help="exit 1 when the week is behind")
    ap.add_argument("--stdout", action="store_true", help="print instead of writing")
    args = ap.parse_args()

    today = date.today()
    week = args.week or current_week(today)
    if not 1 <= week <= P.WEEKS:
        print(f"week must be between 1 and {P.WEEKS}")
        return 2

    data = collect(week)
    report = build_report(week, data, today)

    if args.stdout:
        print(report)
    else:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(report, encoding="utf-8")
        print(f"-> {OUT.relative_to(ROOT)} (week {week}, {data['week_hours']:.1f} h logged)")

    if args.check:
        if data["week_hours"] < HOURS_FLOOR:
            print(f"behind: {data['week_hours']:.1f} h logged, floor is {HOURS_FLOOR}")
            return 1
        print("on pace")
    return 0


if __name__ == "__main__":
    sys.exit(main())
