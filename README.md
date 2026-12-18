# Forward Deployed Engineering — a three-year programme

A complete, zero-cost curriculum that takes someone who has never written a line of code to a
job as a forward-deployed engineer: 42 courses over six terms, 122 weeks, 114 credits, about
1,830 hours at 15 hours a week.

Starts **Monday 23 November 2026**. Ends **Friday 25 March 2029**.

Every course is four printed artefacts, and no slides:

| Artefact | What it is |
|---|---|
| **Book** | 60–150 pages of prose that teaches, with diagrams and end-of-chapter work |
| **Lab manual** | Guided labs with acceptance tests you run yourself, rubrics and hint ladders |
| **Exam paper** | Timed, closed book, 100 marks, pass 70 |
| **Answer book** | Model answers, partial-credit rules, oral-defence questions |
| **Video set** | At least one named video per chapter, inside the book's resource blocks |

Printed volumes merge into a pack per course and per term: `python tools/make_term_packs.py`.

## Start here

1. [`PROGRAMME.md`](PROGRAMME.md) — the whole map: six terms, 42 courses, credits, weeks.
2. [`CALENDAR.md`](CALENDAR.md) — all 122 weeks with dates, courses and what is due.
3. [`ACADEMIC-POLICY.md`](ACADEMIC-POLICY.md) — how you mark yourself, and why the rules are fixed in advance.
4. [`LINKEDIN-PLAYBOOK.md`](LINKEDIN-PLAYBOOK.md) — 610 weekday posts, 150 prompts, twelve formats.
5. [`courses/fde-100-introduction-to-fde/`](courses/fde-100-introduction-to-fde/) — the first course, written and printable.
6. [`build/`](build/) — the built PDFs and decks. [`build/INDEX.md`](build/INDEX.md) lists what exists.

## What exists right now

**22 of the 42 courses are written and built** — every course in Terms 1, 2 and 3, plus
FDE-400 Linux, Networking & Cloud. That is about 3,100 printed pages of book, every one at or
above its page target, plus labs with hidden tests, an exam paper and an answer book per course.

The other **20 courses are scheduled but not written**: FDE-405 to FDE-430 in Term 4, and all of
Terms 5 and 6. Their place in the calendar, their credits and their page targets are fixed in
`tools/programme.py`; the prose is not. [`build/INDEX.md`](build/INDEX.md) marks each as
`written` or `planned`, and `python tools/check_course.py --all` lists what is missing.

## What it costs

Nothing, unless you choose to sit a paid certification exam. Every book, lab, exam and deck in
this repository is generated locally from Markdown; every video resource is free; every
certification path is free-first (Microsoft Learn, AWS Skill Builder, Google Cloud Skills Boost,
freeCodeCamp, Kaggle, Linux Foundation's free courses).

## How the three years are shaped

| Term | Weeks | Theme | Ends in |
|---|---|---|---|
| 1 | 1–20 | Foundations: how computers, networks and programs work | freeCodeCamp Scientific Computing with Python |
| 2 | 21–42 | Software craft: web, TypeScript, React, APIs, databases, tests | freeCodeCamp Responsive Web Design, JavaScript, Back End & APIs |
| 3 | 43–62 | Product and platform: the FDE delivery loop, on real users | freeCodeCamp Front End Libraries and Data Visualization |
| 4 | 63–84 | Infrastructure: Linux, containers, cloud, CI/CD, observability | LFS101 |
| 5 | 85–104 | Data and AI: SQL at depth, pipelines, LLM applications, evaluation | Kaggle Learn certificates |
| 6 | 105–122 | Client delivery: discovery, security, scale, capstone | CS50 SQL |

## The weekly shape

15 hours: about 7 on video (480p, named playlists), 8 building. One weekday LinkedIn post from
`progress/posts.csv`. One Sunday review that updates the dashboard and the hours log.

Video never runs without a build block in the same week. Watching is not the work; it is the
briefing for the work.

## The standard every course must meet

The programme is three years of training to produce a working FDE, so a course is only finished
when all four of these are true. They are machine-checked, not aspirational.

| Rule | Checked by |
|---|---|
| The book reaches its page target in `tools/programme.py` | `python tools/audit_length.py` |
| Every chapter carries at least one curated video (`WATCH`) | `python tools/check_course.py --all` |
| The book teaches read → practise → build → apply, with exercises and a definition of done | review, plus the lab and project that follow each chapter |
| Labs, exam and answers assess the same material as the book | `check_course`, plus the course audit |

A course below its page target or without video coverage is reported as **incomplete**, not
"written". Run both tools before claiming a term is done.

## Beyond the books

| Layer | Where | What it does |
|---|---|---|
| **Progress** | `progress/` | six CSVs of evidence; `python tools/progress.py` writes `progress/STATUS.md` |
| **Badges** | [`badges/`](badges/README.md) | what a course badge and a term certificate need; `tools/make_badges.py` writes the register |
| **Certificates** | `build/certificates/` | printable: `tools/make_certificate.py`, then `tools/certificate_pdf.sh` |
| **Projects** | [`projects/`](projects/README.md) | the five projects, one per term from Term 2, with one rubric |
| **Career** | [`career/`](career/README.md) | 68-question interview bank, CV, job-search plan, the eight stories |
| **Site** | [`site/`](site/README.md) | one page per course, with the chapter videos embedded |

## Repository layout

```
PROGRAMME.md           generated map of all 42 courses
CALENDAR.md            generated week-by-week calendar
LINKEDIN-PLAYBOOK.md   generated posting system
ACADEMIC-POLICY.md     assessment rules
LEARNER-DASHBOARD.md   where you are, updated weekly
courses/               one folder per course, plus _archive/ for retired material
  fde-100-.../book/    chapters + manifest + assets
  fde-100-.../labs/    lab specs + hidden tests + starter files
  fde-100-.../exams/   paper + answer book
badges/                badge and certificate rules, generated register
projects/              the five projects, briefs and the shared rubric
career/                interview bank, CV, job-search plan, stories
site/                  the course site: data.js plus a reference front end
build/                 generated PDFs, packs, certificates, INDEX.md
progress/              CSVs: weeks, labs, exams, certs, posts, interviews, STATUS.md
tools/                 programme map and build scripts; see tools/README.md
docs/                  design spec, role research
```

## Rebuilding

```bash
python -m pip install markdown python-pptx pypdf pymupdf websocket-client requests
python tools/build.py --all          # every written course
python tools/build_slides.py         # every deck
python tools/make_index.py           # build/INDEX.md from what exists
python tools/make_programme.py       # PROGRAMME.md
python tools/make_calendar.py        # CALENDAR.md + progress CSVs
python tools/make_linkedin.py        # LINKEDIN-PLAYBOOK.md + progress/posts.csv
python tools/check_course.py --all   # structural check
python tools/make_term_packs.py      # one pack per course, one per term
python tools/progress.py             # progress/STATUS.md from the CSVs
python tools/make_badges.py          # badges/BADGES.md
python tools/make_certificate.py --name "Your Name"   # build/certificates/*.html
python tools/make_site.py            # site/data.js and data.json
```

PDF rendering uses the installed Chrome; without it the HTML is still written under
`build/<course>/_html/`.

## Licence

CC BY-NC-SA 4.0. See [`LICENSE`](LICENSE). The role research behind the curriculum is in
[`docs/role-research.md`](docs/role-research.md).
