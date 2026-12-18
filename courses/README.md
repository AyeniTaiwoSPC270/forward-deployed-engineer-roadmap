# courses/ — one folder per course

The programme is 42 courses, numbered by term. `PROGRAMME.md` is the map; this file explains
what a course folder contains and what "written" means.

## Status

| | |
|---|---|
| Written and built | **FDE-100** — Introduction to Forward Deployed Engineering (weeks 1–3) |
| Scheduled, not written | the other 41, in `tools/programme.py` |
| Retired | `_archive/v1/` — the earlier 23-course structure, kept for reuse, not for study |

`build/INDEX.md` is the authoritative list: it counts pages in the actual PDFs. Do not trust
this table as a progress report; it is a map of intent.

## Numbering

| Range | Term | Theme |
|---|---|---|
| 1xx | 1 | Foundations |
| 2xx | 2 | Software craft |
| 3xx | 3 | Product and platform |
| 4xx | 4 | Infrastructure |
| 5xx | 5 | Data and AI |
| 6xx | 6 | Client delivery |

The last two digits are sequential within the term, not meaningful. Old codes (`FDE-101`,
`FDE-110`, `FDE-240` …) are retired; the mapping is in §5 of the redesign spec.

## What a written course looks like

```
fde-100-introduction-to-fde/
├── book/
│   ├── manifest.json          parts, chapter files, kickers, TOC labels
│   ├── 01-....md …            chapters, in reading order
│   └── assets/*.svg           hand-written diagrams
├── labs/
│   ├── manifest.json
│   ├── 00-how-labs-work.md    how labs are marked, hint ladders, submission rules
│   ├── lab-01-.../
│   │   ├── lab.md             the spec: goal, task, acceptance criteria, rubric, hints
│   │   ├── tests/             hidden tests you run yourself
│   │   ├── starter/           files to copy into submission/
│   │   └── solution/          reference solution, so the tests can be proven to pass
├── exams/
│   ├── exam-01.md             the paper: 100 marks, timed, closed book
│   └── answers/               answers.md, marking.md, self-test-answers.md
└── deck/
    ├── deck.md                slides separated by ---, speaker notes included
    └── manifest.json
```

Each of the four volumes has its own cover and colophon and is meant to be printed separately,
because you sit the exam without the book open.

## The rules a course must satisfy

`python tools/check_course.py --course fde-100` enforces the mechanical ones:

- every file in a manifest exists, and every `.md` in `book/` appears in the manifest
- labs in their own folders have a `tests/` directory
- the exam paper has a mark total and an answer book exists
- the deck has a title slide and at least eight slides
- no placeholder text (`TODO`, `TBD`, `lorem`) anywhere in the volumes

The rules it cannot enforce are the ones that matter: each chapter must teach something you
cannot get from a search result in thirty seconds, and each lab must be hard enough that the
first attempt fails.

## Writing a new course

1. Add or edit the course in `tools/programme.py` (code, title, term, weeks, credits, pages,
   labs, certs, capstone flag).
2. `python tools/make_programme.py && python tools/make_calendar.py` to move the schedule.
3. Write `book/`, `labs/`, `exams/`, `deck/` following the patterns above. Reuse the Markdown
   dialect in `tools/README.md`; there is no other dialect.
4. Prove the tests pass against `labs/*/solution/`, then delete `submission/`.
5. `python tools/build.py --course fde-xxx`, `python tools/build_slides.py --course fde-xxx`,
   `python tools/check_course.py --course fde-xxx`, `python tools/make_index.py`.

A course is finished when the page count is within 10% of target, the lab suite passes on a
reference solution, the exam has a full answer book with partial credit, and a stranger can
follow the first lab without asking a question.
