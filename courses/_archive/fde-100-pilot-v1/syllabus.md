# FDE-100 · Introduction to Forward Deployed Engineering

| | |
|---|---|
| **Credits** | 3 (72 hours) |
| **Weeks** | 1–6 · 23 Nov 2026 – 3 Jan 2027 |
| **Prerequisites** | None |
| **Assessment** | 100 points — see §5 |
| **Pass mark** | 70/100 |

---

## 1. Why this course exists

Two years is a long time to spend on a plan you have not checked. This course does four things before any technical depth arrives: it shows you the job so you can decide whether you want it, it installs the working environment every later course assumes, it teaches the two habits (terminal and git) that separate people who finish from people who restart, and it makes you publish something in week 6 so "I am learning" becomes "here is what I built".

It also replaces the old FDE-130 tooling course: the terminal and git weeks here are that course's first half, taught earlier and with a reason to use them immediately.

## 2. Learning outcomes

By the end you can:

1. Describe what a forward deployed engineer does in a week, and name which later course trains each part.
2. Explain the programme's structure, assessment model and pass rules without looking them up.
3. Install, verify and document a working development environment on a fresh machine.
4. Navigate a filesystem and combine commands with pipes without a file manager.
5. Use git for a real workflow: init, add, commit, push, and read `status` and `log` fluently.
6. Publish a page to a public URL and diagnose the four most common reasons it does not appear.

## 3. Weekly plan

| Week | Focus | Watch / read (all free) | Hours | Deliverable |
|---|---|---|---|---|
| **1** | The role; the market; the 122-week map | YC Startup School "How to talk to users" · three real FDE job postings | 12 | `A1` |
| **2** | How the programme works; assessment; the log | `courses/README.md` §9–10 · `ACADEMIC-POLICY.md` | 12 | log started |
| **3** | Your machine: OS, editor, terminal, Python, accounts | VS Code getting started · *Missing Semester* L1 · GitHub "Set up Git" | 12 | `A2`, `Q1` |
| **4** | The terminal: tree, paths, permissions, pipes | *Missing Semester* L2 · Linux Journey · explainshell | 12 | `L1` |
| **5** | Git: three states, commit messages, remotes | *Pro Git* ch. 2–3 · *Missing Semester* L6 · Learn Git Branching | 12 | `L2`, `A3` |
| **6** | Ship: static page, GitHub Pages, diagnosing a 404 | MDN "Getting started with HTML" · GitHub Pages quickstart | 12 | `P1`, `E1` |

**Daily shape:** Mon concept · Tue guided practice · Wed problems · Thu assignment · Fri quiz · Sat build · Sun review (§10 of the catalogue).

## 4. Study method for this course

- **Do the commands, do not watch them.** Every video in this course is 20 minutes; every exercise is 60. The ratio is deliberate.
- **Keep one document open all week** (`work/FDE-100/notes.md`). Anything you had to look up twice goes in it.
- **Publish early.** Deploy a blank page in week 1 if you like. A URL that 404s for three weeks teaches more than none.

## 5. Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 15 | W1 | W1 Sun | Three job postings, requirements extracted and counted |
| `Q1` | Quiz | 10 | W3 | W3 Fri | 12 questions, 20 min, closed book (weeks 1–3) |
| `A2` | Assignment | 20 | W3 | W3 Sun | `SETUP.md` — a runbook that rebuilds your machine |
| `L1` | Lab | 5 | W4 | W4 Wed | Timed 45-min command-line scavenger hunt |
| `L2` | Lab | 5 | W5 | W5 Wed | Timed 30-min git drill |
| `A3` | Assignment | 15 | W5 | W5 Sun | Your personal 122-week calendar with real dates |
| `P1` | Project | 20 | W6 | W6 Sun | The public page, live |
| `E1` | Exam | 10 | W6 | W6 Fri | 40 min, closed notes, mixed |
| | | **100** | | | |

Full briefs and rubrics: [`assignments.md`](assignments.md) · questions: [`quiz.md`](quiz.md) · answers: [`quiz-key.md`](quiz-key.md)

## 6. Passing criteria

- ≥70/100 overall, **and**
- `P1` deployed and reachable (an unpublished page scores zero regardless of quality), **and**
- `A2` contains the exact commands you ran, not a list of tool names.

## 7. Portfolio artefact

`P1` becomes portfolio piece **#0 — "I ship things"**, at a public URL. It is deliberately small; its purpose is to exist. In FDE-140 you will rewrite the copy with a reader in mind, and in FDE-495 you will reuse the domain.

## 8. If you fall behind

The only load-bearing items are `A2`, `L1` and `P1`. Cut `A1`'s length and `A3`'s detail; never skip the labs, because weeks 7–8 (FDE-101) assume you can move around a filesystem without help.

## 9. Next

`FDE-101 Foundations of Computing & the Web` — week 7.
