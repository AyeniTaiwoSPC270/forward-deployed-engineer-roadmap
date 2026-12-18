# FDE Programme Redesign — Design Spec

Date: 2026-11-22
Status: awaiting learner review
Supersedes: the 23-course structure in `courses/README.md` and `LEARNER-DASHBOARD.md`

## 1. Problem

The existing repository is a syllabus with a reading list. At 12–15 pages per course and a
quiz whose answers are visible in a separate file, it prepares nobody for a Forward Deployed
Engineer role. Three failures matter:

1. **Coverage.** No mathematics, no algorithms beyond a survey, no operating systems or
   networks below HTTP, no testing discipline, no system design, no security engineering,
   no depth in LLM systems, no data modelling, nothing about selling or scoping work.
2. **Assessment.** "Submit `answers.sql`" is not a test of anything. Nobody fails.
3. **Progression.** The material assumes a learner who can already read code. The learner
   this is for is starting from zero.

The goal is a three-year, zero-cost, beginner-to-employable programme at 15 hours a week,
video-led but build-first, with assessment that can actually be failed and a public record
of the work.

## 2. Constraints

| Constraint | Value | Consequence |
|---|---|---|
| Time | 15 h/week, 122 weeks (~1,830 h) | 6 terms; 40+ courses; weekly cadence is fixed |
| Budget | $0 for exams, cloud, courses | Free-tier credentials first; paid exams gated on freelance income |
| Hardware | 4–8 GB RAM laptop | No local Kubernetes clusters; cloud dev envs and free ARM VM |
| Bandwidth | ~1–2 h video/day, limited data | 480p, downloadable, short clips; transcript-first note-taking |
| Video share | ~7 h/week video, ~8 h building | Every watch block is paired with a build block the same day |
| Starting point | Complete beginner | Term 1 assumes nothing; no "as you know" anywhere |
| Output medium | Screen-first PDF, occasional print | White page, cream panels, deep green + amber; print remains viable |
| Markets | Nigeria-based, remote-for-foreign, relocation | Portfolio and certs must survive an ATS screen and a human skim |

## 3. Principles

1. **Build before you can name it.** Every concept arrives attached to something the learner
   makes in the same week.
2. **One idea per chapter.** A chapter that teaches two things teaches neither.
3. **Assessment is a gate, not a formality.** 70% to pass, hidden tests, timed exams, oral
   defence, resits.
4. **The public record is part of the course.** Five weekday posts, one deployable artefact
   per term.
5. **Free is a design constraint, not an excuse.** Every lab must run on a free tier or the
   learner's own machine.
6. **Nothing is taught that is not used within two weeks.**
7. **Failure is expected and survivable.** Two resits, a recovery plan per course, and a
   documented way back from a lost month.

## 4. Structure

Six terms. Each term is a theme, ends in a capstone a stranger can use, and has a
certificate gate. Two spines run underneath: mathematics (2 h/week, weeks 8–62) and
interview practice (30 min/week, weeks 20–122).

### 4.1 Course numbering

Renumbered by term. Old codes are retired, not reused.

| Range | Term | Theme |
|---|---|---|
| 1xx | 1 | Foundations: how the machine, the network and a program work |
| 2xx | 2 | Software craft: build a tested full-stack application |
| 3xx | 3 | Product and platform: ship to a customer, design under constraints |
| 4xx | 4 | Infrastructure: deploy, observe, secure, operate |
| 5xx | 5 | Data and AI: pipelines, retrieval, evaluation, dashboards |
| 6xx | 6 | Client delivery: scope, price, run the engagement, get hired |
| 9xx | — | Spines: `MATHS-1`, `MATHS-2`, `INTERVIEW` |

### 4.2 Term 1 — Foundations (weeks 1–20)

| Code | Course | Weeks | Cr | Book pp | Labs | Project |
|---|---|---|---|---|---|---|
| FDE-100 | Introduction to Forward Deployed Engineering | 1–3 | 2 | 90 | 3 | First public repo + "what I think an FDE does" essay |
| FDE-105 | Tools of the Trade: Unix, Git, Editors | 4–6 | 2 | 90 | 4 | Shell toolkit + 10-commit history on a real repo |
| FDE-110 | Computing Foundations: hardware, OS, networks, web | 4–8 | 3 | 110 | 5 | Trace one request end to end, documented |
| FDE-120 | Programming I: Python | 6–14 | 4 | 120 | 8 | Personal data tool that a real person uses |
| FDE-130 | Programming II: Data Structures & Algorithms | 14–20 | 4 | 110 | 8 | Algorithm visualiser, deployed |
| FDE-140 | Mathematics I: discrete maths and complexity | 8–20 | 3 | 100 | 6 | Complexity notebook + growth measurements |

Capstone: publish a Python CLI tool with tests, docs, and a stranger's feedback.
Gate: freeCodeCamp Scientific Computing with Python; CS50x weeks 0–5.

### 4.3 Term 2 — Software craft (weeks 21–42)

| Code | Course | Weeks | Cr | Book pp | Labs | Project |
|---|---|---|---|---|---|---|
| FDE-200 | Web Fundamentals: HTML, CSS, JavaScript | 21–26 | 3 | 110 | 8 | Responsive marketing site, accessible, 95+ Lighthouse |
| FDE-205 | TypeScript in Depth | 24–27 | 2 | 90 | 5 | Typed SDK for a public API |
| FDE-210 | Frontend Engineering: React | 27–33 | 4 | 120 | 8 | Dashboard with real data, loading and error states |
| FDE-215 | Backend Engineering: FastAPI | 30–37 | 4 | 120 | 8 | Documented, authenticated API with rate limits |
| FDE-220 | Databases & SQL | 33–38 | 3 | 110 | 7 | Schema with migrations, indexes, and a slow-query fix |
| FDE-225 | Testing & Quality Engineering | 36–42 | 3 | 100 | 6 | Test suite that catches three real injected bugs |
| FDE-230 | Engineering Practice: review, CI, docs | 38–42 | 2 | 80 | 4 | PR-reviewed contribution to someone else's repo |
| FDE-240 | Mathematics II: probability and linear algebra | 28–42 | 2 | 90 | 5 | Applied notebook: distributions, similarity, gradients |

Capstone: full-stack app with auth, tests, CI, and a live URL.
Gate: freeCodeCamp Responsive Web Design, JavaScript Algorithms & Data Structures,
Back End Development & APIs; CS50x complete.

### 4.4 Term 3 — Product and platform (weeks 43–62)

| Code | Course | Weeks | Cr | Book pp | Labs | Project |
|---|---|---|---|---|---|---|
| FDE-300 | Technical Communication & Documentation | 43–45 | 2 | 80 | 4 | Docs site + 10-minute recorded demo |
| FDE-305 | Integrations: auth, webhooks, queues, third parties | 44–49 | 3 | 110 | 6 | OAuth + webhook receiver + retry queue |
| FDE-310 | Accessibility & Performance | 47–50 | 2 | 80 | 4 | Audit and fix a real site, with before/after numbers |
| FDE-315 | Mobile Delivery: React Native and Expo | 50–55 | 3 | 100 | 5 | Offline-first mobile client for the Term 2 app |
| FDE-320 | System Design I | 53–57 | 3 | 110 | 5 | Three written design docs, one defended aloud |
| FDE-325 | Product Discovery & Scoping | 56–60 | 3 | 90 | 4 | Discovery interviews + scoped proposal for a real SME |
| FDE-330 | AI-Assisted Engineering | 58–62 | 2 | 70 | 3 | Policy + evidence: where AI helped, where it lied |

Capstone: multi-tenant product with a mobile client, design doc, and discovery memo.
Gate: freeCodeCamp Front End Libraries & Data Visualization; Microsoft Applied Skills (2).

### 4.5 Term 4 — Infrastructure (weeks 63–84)

| Code | Course | Weeks | Cr | Book pp | Labs | Project |
|---|---|---|---|---|---|---|
| FDE-400 | Linux, Networking & Cloud | 63–68 | 3 | 110 | 7 | Harden and diagnose a real VM from the shell |
| FDE-405 | Containers & CI/CD | 67–72 | 3 | 110 | 6 | Dockerfile, compose stack, pipeline that blocks bad merges |
| FDE-410 | Infrastructure as Code & Observability | 71–76 | 3 | 100 | 6 | Terraform stack + dashboards + alerts that fire |
| FDE-415 | Kubernetes Operations | 75–80 | 3 | 100 | 6 | k3s on a free ARM VM: deploy, scale, break, recover |
| FDE-420 | Support Engineering | 78–81 | 2 | 80 | 4 | Runbook, escalation policy, 10 real support tickets |
| FDE-425 | Security Engineering | 79–83 | 3 | 110 | 6 | Threat model + fixes against a deliberately vulnerable app |
| FDE-430 | Deployment Lab I | 81–84 | 2 | 60 | 2 | Production deploy with TLS, backups, monitoring, rollback |

Capstone: the Term 2 application, deployed and operated with an incident drill.
Gate: LFS101, Cisco Networking Basics, AWS Skill Builder badges + Cloud Quest,
AWS Cloud Practitioner via Builder Center rewards (if eligible).

### 4.6 Term 5 — Data and AI (weeks 85–104)

| Code | Course | Weeks | Cr | Book pp | Labs | Project |
|---|---|---|---|---|---|---|
| FDE-500 | Data Engineering | 85–91 | 3 | 110 | 6 | Batch pipeline from API to warehouse, scheduled and tested |
| FDE-505 | Analytics Engineering: dbt | 89–94 | 3 | 90 | 5 | Modelled warehouse with tests and lineage docs |
| FDE-510 | Applied ML & LLMs | 92–98 | 3 | 110 | 6 | Classifier with an honest evaluation, not a demo |
| FDE-515 | Retrieval, Evaluation & Agents | 96–101 | 3 | 110 | 6 | RAG assistant with an eval suite and failure taxonomy |
| FDE-520 | Dashboards & Data Visualisation | 99–102 | 2 | 80 | 4 | The learner's own progress dashboard (see §11) |
| FDE-525 | Data Quality & Governance | 100–104 | 2 | 80 | 4 | Data contracts + quality checks on the Term 5 pipeline |
| FDE-530 | AI Cost, Latency & Safety | 101–104 | 2 | 80 | 4 | Cost/latency budget, guardrails, red-team report |

Capstone: a RAG assistant over a real corpus with an eval suite and a cost budget.
Gate: Kaggle Learn certificates, Microsoft AI Applied Skills, AI-900 at the 50% rate.

### 4.7 Term 6 — Client delivery and interview (weeks 105–122)

| Code | Course | Weeks | Cr | Book pp | Labs | Project |
|---|---|---|---|---|---|---|
| FDE-600 | Deployment Lab II: incidents and on-call | 105–108 | 2 | 60 | 2 | On-call rotation with injected incidents |
| FDE-605 | Client Security & Compliance | 106–110 | 2 | 80 | 4 | Security questionnaire answered for a real client |
| FDE-610 | Pricing, Proposals & Contracts | 108–112 | 2 | 80 | 4 | Three proposals at three price points |
| FDE-615 | Freelance Delivery Lab | 113–118 | 3 | 50 | 2 | One paid or pro-bono engagement, delivered |
| FDE-620 | Capstone Engagement | 110–117 | 4 | 40 | — | Six-week end-to-end engagement |
| FDE-630 | Interview Practicum | 115–119 | 3 | 100 | 12 | 12 mock interviews, recorded and rubric-scored |
| FDE-640 | Career Operations | 117–122 | 2 | 80 | 5 | Pipeline of 40 applications, 10 conversations, offer |

Capstone: the engagement itself, plus the story bank and interview loop.
Gate: CS50 SQL; interview loop passed at 70%.

### 4.8 Migration from the old structure

| Old code | New code | Note |
|---|---|---|
| FDE-100 Introduction to FDE | FDE-100 | rewritten at 90 pp |
| FDE-101 Foundations of Computing | FDE-110 | absorbed hardware/OS/networks/web |
| FDE-110 Programming I: Python | FDE-120 | rewritten |
| FDE-120 Programming II: Data Structures | FDE-130 | rewritten with algorithms |
| FDE-130 Developer Tooling & Unix (archived) | FDE-105 | unarchived, back in Term 1 |
| FDE-140 Technical Communication | FDE-300 | moved to Term 3 |
| FDE-210 Web Fundamentals | FDE-200 | rewritten |
| FDE-220 Frontend: React + TypeScript | FDE-205 + FDE-210 | split into TypeScript and React |
| FDE-230 Backend: FastAPI | FDE-215 | rewritten |
| FDE-240 Databases & SQL | FDE-220 | rewritten |
| FDE-250 Engineering Practice | FDE-230 | tightened |
| FDE-310 Linux, Networking & Cloud | FDE-400 | rewritten |
| FDE-320 Containers & CI/CD | FDE-405 | rewritten |
| FDE-330 IaC & Observability | FDE-410 | rewritten |
| FDE-340 Security & Reliability | FDE-425 | rewritten as security engineering |
| FDE-350 Deployment Lab I | FDE-430 | rewritten |
| FDE-360 Support Engineering | FDE-420 | rewritten |
| FDE-410 Data Engineering | FDE-500 | rewritten |
| FDE-420 Applied ML & LLMs | FDE-510 | rewritten |
| FDE-430 Retrieval & Evaluation | FDE-515 | rewritten as retrieval, evaluation and agents |
| FDE-440 Customer Discovery | FDE-325 | product discovery and scoping |
| FDE-450 Deployment Lab II | FDE-600 | incidents and on-call |
| FDE-490 Capstone Engagement | FDE-620 | tightened |
| FDE-495 Interview Practicum | FDE-630 | rewritten with 12 mocks |
| — | FDE-140, 240, 305, 310, 315, 320, 330, 415, 505, 520, 525, 530, 605, 610, 615, 640 | new |

Old course folders move to `courses/_archive/` after their material has been carried over;
nothing is deleted. Old codes are never reused.

### 4.9 Totals

42 courses (40 + 2 maths), 114 credits, ~4,000 book pages, 122 weeks.
Term boundaries: 20 / 42 / 62 / 84 / 104 / 122.

## 5. What each course ships

Four artefacts, each its own PDF or deck. Answer keys never appear in a book or a deck.

1. **Book** (80–120 pp). Cover, colophon, contents, 4–8 chapters, closing "what this looks
   like on a client engagement" chapter, and a one-page summary the learner can revise from.
   Chapter shape: why this exists → the one idea → worked example → the trap → do it
   yourself → what to read/watch next.
2. **Lab manual** (25–45 pp). 3–8 labs. Each lab: goal, starting state, constraints,
   acceptance criteria, hidden test command, rubric, and a "if you're stuck" ladder that
   gives hints in escalating order without giving the answer.
3. **Exam book** (12–20 pp) plus **answer book** (separate file). Timed, closed book, 70%
   pass mark, marking notes with partial credit.
4. **Deck** (12–28 slides). One slide per session, speaker notes, no answers.

### 5.1 Repository layout

```
courses/fde-120-programming-i-python/
  book/        chapters, manifest.json, assets/
  labs/        lab-01/ ... lab-NN/ (spec.md, tests/, starter/, solution/)
  exams/       exam-01.md, manifest.json
  answers/     answers.json, marking.md
  deck/        deck.md
```

The builder concatenates each part into a volume with its own cover and page numbers.
Hidden tests live in `labs/<lab>/tests/` and the lab manual says, in one sentence, not to
open them until the acceptance criteria are met.

## 6. Weekly operating system (15 h)

| Slot | Hours | What |
|---|---|---|
| Mon–Fri, 1 h | 5 | Assigned video at 1.25–1.5×, notes in own words, transcript skimmed |
| Mon–Fri, 1 h | 5 | Same-day exercises, typed not pasted |
| Saturday, 4 h | 4 | Lab or project block; commit; write the log |
| Sunday, 1 h | 1 | Self-mark against the rubric; plan the week |
| Daily, 20 min | ~1.7 | LinkedIn post written from the day's log |

Rules: no video without the paired build block; every lab ends in a commit; every week
ends with a log entry of five lines (what I built, what broke, what I learned, what I'll
do Monday, one link). The log is the input for both LinkedIn and the dashboard.

## 7. Assessment

| Instrument | Weight | Pass condition |
|---|---|---|
| Labs (hidden tests) | 40% | Every lab's acceptance tests pass; late labs capped at 60% |
| Timed exam | 25% | ≥70%, closed book, 2 h, one attempt per sitting |
| Oral defence (recorded, 5 min) | 15% | Explains a design choice and one trade-off; rubric on clarity and correctness |
| Code review | 10% | Meets the published checklist; no critical findings unaddressed |
| Public artefact | 10% | Deployed, linkable, works for a stranger |

Course pass mark 70%; distinction 85%. Two resits per instrument, then the course repeats.
Term capstone is separately judged: three strangers must be able to use it without help.
Mock engagements (Terms 3 and 6) use deliberately ambiguous briefs and a scope change at
the midpoint.

Anti-cheating is social, not technical: the oral defence is recorded, the artefact is
public, and the learner must explain any line of their own code.

## 8. Certifications

Free first, paid later. Each certification is attached to the course that prepares it, and
the exam is scheduled in the week after that course ends.

| Term | Credential | Cost | Attached to |
|---|---|---|---|
| 1 | freeCodeCamp Scientific Computing with Python | $0 | FDE-120 |
| 1 | CS50x certificate (Harvard, free) | $0 | FDE-110/120/130 |
| 2 | freeCodeCamp Responsive Web Design | $0 | FDE-200 |
| 2 | freeCodeCamp JavaScript Algorithms & Data Structures | $0 | FDE-200/210 |
| 2 | freeCodeCamp Back End Development & APIs | $0 | FDE-215 |
| 2 | CS50P (Python) certificate | $0 | FDE-120 |
| 3 | freeCodeCamp Front End Libraries + Data Visualization | $0 | FDE-210 |
| 3 | Microsoft Applied Skills (2 credentials, free labs) | $0 | FDE-215/305 |
| 4 | Linux Foundation LFS101 | $0 | FDE-400 |
| 4 | Cisco Networking Academy: Networking Basics, Python Essentials | $0 | FDE-400 |
| 4 | AWS Skill Builder badges + Cloud Quest | $0 | FDE-400/405 |
| 4 | AWS Cloud Practitioner via Builder Center rewards (if eligible) | $0 | FDE-405 |
| 5 | Kaggle Learn: Python, Pandas, SQL, Intro ML | $0 | FDE-500/510 |
| 5 | Microsoft AI Applied Skills | $0 | FDE-510/515 |
| 5 | AZ-900 / AI-900 at Virtual Training Day 50% rate | ~$50 | FDE-400/510 |
| 6+ | Terraform Associate | ~$70 | FDE-410 |
| 6+ | AWS Solutions Architect Associate | ~$150 | FDE-400/410 |
| 6+ | CKA | ~$445 | FDE-415 |
| 6+ | dbt Analytics Engineering / Databricks | ~$200 each | FDE-505 |
| 6+ | CompTIA Security+ | ~$404 | FDE-425, only for regulated clients |

Paid exams unlock only after the first freelance invoice. Until then the free credential
plus the public artefact is the signal.

## 9. Video curriculum

7 h/week, chosen per week, with channel + playlist + episode + watch time. Principles:
short over long, build-along over lecture, official docs over random blogs, and every
entry names a search phrase as well as a link so a rename doesn't break the plan.

Core sources by term:

| Term | Sources |
|---|---|
| 1 | CS50x (Harvard), CS50P, MIT Missing Semester, freeCodeCamp Python, Corey Schafer, ArjanCodes, 3Blue1Brown (essence of linear algebra/calculus), Abdul Bari or MIT 6.006 for algorithms |
| 2 | Kevin Powell (CSS), Web Dev Simplified, Matt Pocock + Jack Herrington (TypeScript), freeCodeCamp React, Hussein Nasser (databases), pgexercises |
| 3 | React Native docs + Expo, Jack Herrington, ByteByteGo + Gaurav Sen (system design), Google web.dev (performance, a11y) |
| 4 | TechWorld with Nana (Docker, K8s, CI/CD), NetworkChuck (Linux, networking), Hussein Nasser (networking deep dives), AWS Skill Builder, KodeKloud free labs |
| 5 | Karpathy Zero to Hero, DeepLearning.AI short courses, StatQuest, dbt Learn, Databricks Community, freeCodeCamp data engineering |
| 6 | Interviewing: NeetCode, System Design Interview (ByteByteGo), Exponent mocks, plus recorded mock reviews |

Every course ends its watch list with one long-form build (4–8 h, split across the term)
chosen so it cannot be copy-pasted into the capstone.

## 10. LinkedIn system

Cadence: five weekday posts for the 122 weeks of the programme (~610 posts), continuing
through the job search to roughly 750 over three calendar years. Never a blank page.

- **12 formats**: build note, bug autopsy, concept explainer, before/after, tool comparison,
  "what I got wrong", screenshot walkthrough, reading note, milestone, question to the
  network, client-style story, weekly recap.
- **Weekly rhythm**: Mon build note · Tue concept explainer · Wed bug autopsy · Thu demo
  screenshot · Fri reflection + next week's plan.
- **150 written prompts** for Terms 1–4; thereafter the generator drafts from the log.
- **Generator**: `tools/make_linkedin.py` reads `progress/log/*.md` and `progress/labs.csv`
  and emits five drafts per week with hook, body, hashtags, and an image suggestion.
- **Rules**: the post names what broke and what it cost; no motivational filler; no
  screenshots of tutorials; one link maximum; the weekly recap is the only post that may
  mention hours.

## 11. Dashboard

The learner builds this in FDE-520, so the data model is fixed now and lives in the repo:

```
progress/
  weeks.csv        week, start_date, term, course, planned_h, actual_h, video_h, build_h
  labs.csv         lab_id, course, started, submitted, attempts, score, passed
  exams.csv        exam_id, course, date, score, passed
  certs.csv        credential, provider, date, cost, url
  posts.csv        date, format, url, impressions, comments
  interviews.csv   company, stage, date, outcome, notes
```

The dashboard is a static site reading those CSVs: streak, hours vs plan, pass rate,
next deadline, certification progress, and a "what to do today" card. Built in Term 5,
used from Term 1 onward.

## 12. Build tooling changes

| Tool | Change |
|---|---|
| `tools/build.py` | Volume types: `book`, `labs`, `exam`, `answers`. Per-volume covers, page numbering, running heads. Reads `labs/manifest.json` and `exams/manifest.json` |
| `tools/build_slides.py` | Reads `deck/deck.md` in the new layout |
| `tools/make_packs.py` | Retired. Superseded by real courses; kept only for archived material |
| `tools/make_calendar.py` | New: emits `CALENDAR.md` + `progress/weeks.csv` from the course map |
| `tools/make_linkedin.py` | New: prompt bank + weekly drafts from logs |
| `tools/make_index.py` | Updated for 4 artefact types and terms |
| `tools/check_course.py` | New: validates a course folder (manifest, chapters, lab tests present, answer keys not in book/deck) |

No new dependencies beyond what is installed (`markdown`, `pypdf`, `pymupdf`, `pptx`).

## 13. Delivery order

| Phase | Contents | When |
|---|---|---|
| P0 | This spec, `PROGRAMME.md`, calendar, `progress/` schema, tooling changes | now |
| P1 | FDE-100 complete (book, labs, exam, deck) — enough for week 1 | now |
| P2a | FDE-105 and FDE-110 | before week 4 |
| P2b | FDE-120 | before week 6 |
| P2c | FDE-140 | before week 8 |
| P2d | FDE-130 | before week 14 |
| P3 | Term 2 courses | before week 21 |
| P4 | Term 3 | before week 43 |
| P5 | Term 4 | before week 63 |
| P6 | Term 5 | before week 85 |
| P7 | Term 6 | before week 105 |

Each phase is reviewed before the next begins: page counts verified by building, and the
book read for the "does this teach" test rather than the "does it cover" test.

## 14. Risks

| Risk | Mitigation |
|---|---|
| Writing 4,000 pages takes longer than the learner expects | Phased delivery, Term 1 first; page counts measured, never estimated |
| Link rot in a three-year plan | Channel + playlist + search phrase, never a bare URL |
| $0 budget collides with paid exams | Free ladder first; paid exams gated on income; AWS/Microsoft free paths documented |
| 8 GB laptop cannot run the labs | Cloud dev environments and a free ARM VM from Term 4; light local stack in Terms 1–3 |
| Content correctness | Every lab is executed before shipping; every claim that can be tested is tested; the learner is told to prefer official docs where they disagree |
| Burnout over 122 weeks | Two recovery weeks per year built into the calendar; a documented restart procedure |
| Assessment without a proctor | Recorded oral defence + public artefact + code review; the learner cannot fake explaining their own code |

## 15. Success measures

- Term capstones usable by three strangers without help.
- 80% of labs pass on first or second attempt.
- 12 recorded mock interviews scored ≥70% before applying seriously.
- 40 applications, 10 first conversations, 3 final rounds, 1 offer by week 122.
- A public record of 600+ posts and 12+ deployed artefacts.

## 16. Out of scope

- Proctored certification delivery, university accreditation, or anything that requires
  paying for a service.
- A hosted learning platform. Everything stays in the repository and printable PDFs.
- Mobile app development beyond what a client engagement needs (FDE-315 is the ceiling).

## 17. As built — 22 November 2026

Delivery status after the first phase, measured rather than estimated.

| Item | Planned | Built | Note |
|---|---|---|---|
| Courses in the map | 42 | 42 | `tools/programme.py`, 114 credits, 122 weeks |
| Courses written | 42 | **1** | FDE-100 only; the other 41 are `planned` in `build/INDEX.md` |
| FDE-100 book | ~70 pp | 69 pp | 15 chapters + 2 appendices, 5 parts |
| FDE-100 labs | 25 pp | 21 pp | Lab 0 (environment) + 3 labs, 14 hidden tests |
| FDE-100 exam / answers | 12 / 12 pp | 6 / 14 pp | Paper is deliberately short; answer book carries partial credit |
| FDE-100 deck | 19 slides | 19 slides | |
| LinkedIn posts | ~610 | 610 | `progress/posts.csv`, 150 prompts, 12 formats |

Deviations from the plan, and why:

1. **Page targets scale with course length.** A 3-week course cannot carry 90 pages without
   padding. `pages` in the map now follows weeks × ~5, so FDE-100 targets 70 and the year-long
   courses target 120–150. The total book page count dropped from 4,900 to 3,880 as a result.
2. **Labs ship reference solutions.** `labs/*/solution/` exists so the hidden tests can be
   proven to pass. Every suite was executed against its solution before shipping; two test
   bugs and one builder bug were found this way.
3. **The old 23-course structure is archived, not deleted.** `courses/_archive/v1/` holds it;
   `tools/make_packs.py` is retired but kept so the archive can still be reprinted.
4. **`progress/posts.csv` is owned by `make_linkedin.py`,** not `make_calendar.py`, so the
   schedule cannot be half-regenerated.
5. **The exam volume prints no contents page,** because a one-chapter volume with a contents
   page is a wasted leaf.

Known gaps in the shipped course: no video links yet inside FDE-100 chapters (the resource
blocks cite channels and search phrases, not episode URLs, because links rot); audio/print
checking was visual only, on three spreads.
