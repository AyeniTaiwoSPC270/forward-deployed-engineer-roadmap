# FDE-350 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-350/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **one question you would have asked the customer if you could** — and what you did instead when you couldn't.

This course is a simulated engagement. The brief is fixed and released in week 72; read `syllabus.md` §4 before starting anything.

---

## `A1` · Assignment — Engagement brief · 15 pts · set W72 · due W72 Sun

**Do this:** turn the customer brief into a plan you could defend.

1. **Requirements table:** every stated need → what it means technically → in scope / out of scope / unknown.
2. **Assumptions:** at least 6, each with "if wrong, then…".
3. **Unknowns:** at least 4, each with how you'll find out cheaply.
4. **Risk register:** 8 risks, likelihood × impact, mitigation, owner (you).
5. **Plan:** 4 weeks of work with a shippable slice every week, and a named cut list.
6. **Definition of done** for the engagement.

**Submit:** `A1/BRIEF.md`, `A1/NOTES.md`.

**Rubric (15):** 6 requirements are unambiguous and complete · 4 assumptions and unknowns are the real ones · 3 risks have mitigations that would actually help · 2 notes.

**The trap:** a plan with no cut list. If everything is in scope, nothing is prioritised.

---

## `A2` · Assignment — Data profile and import report · 15 pts · set W72 · due W73 Sun

**Do this:** work with the provided customer dataset (deliberately messy):

1. **Profile:** row counts, null rates per column, distinct values for categorical fields, date ranges, duplicates, orphaned foreign keys.
2. **Quality findings:** 10, each with a query that proves it.
3. **Cleaning decisions:** for each finding, what you did — cleaned, quarantined, or **refused to clean** and why.
4. **Import:** a script that loads the data idempotently into your working store, with a row-count reconciliation before/after.
5. **Open questions for the customer:** 5, phrased as questions not accusations.

**Submit:** `A2/PROFILE.md`, `A2/clean.py` (or `.sql`), `A2/RECONCILIATION.md` (source count → imported count → explanation of every difference), `A2/NOTES.md`.

**Rubric (15):** 6 findings are real and evidenced · 4 cleaning decisions are defensible (especially the refusals) · 3 reconciliation accounts for every row · 2 notes.

**Marked down:** silently dropping rows. Any row that disappears must be explained.

---

## `Q1` · Quiz — 10 pts · due W74 Fri

8 questions: scoping under constraints, what belongs in a handover, how to handle a brief that contradicts itself, when to say no.

---

## `P1` · Project — The deployment · 60 pts · set W72 · due W75 Sun

**Goal:** deliver inside the constraints in `syllabus.md` §4 — no outbound internet on the app host, read-only customer database, 8 GB / 2 vCPU, live demo.

**Deliverables:**

| # | Item |
|---|---|
| 1 | Running OpsBoard in the constrained environment |
| 2 | Customer data imported and visible in the UI |
| 3 | The "what needs attention today" screen the customer asked for |
| 4 | `HANDOVER.md` — runbook, access, known issues, next slice |
| 5 | `DEMO.md` — the 10-minute script, plus a fallback recording |
| 6 | `RETRO.md` — what you cut, what you'd do with two more weeks |
| 7 | `DECISIONS.md` — every judgement call where the brief was silent |

### Rubric (60)

| Criterion | Pts |
|---|---|
| Runs in the constrained environment, with no internet, per spec | 15 |
| Works correctly on the customer's messy data (spot-checked against the source) | 10 |
| Handover pack is sufficient for a stranger to operate it | 12 |
| Demo: 10 min, live, with a working fallback | 10 |
| Retrospective names real cuts and real trade-offs | 8 |
| Data cleaning documented and defensible | 5 |

---

## Passing requirements

- ≥70/100, **and**
- someone else follows `HANDOVER.md` and reaches a working state without asking you anything, **and**
- the demo runs live, and the fallback recording exists and plays, **and**
- `DECISIONS.md` has at least 5 entries (silence in a brief is not permission to guess silently).

## What is being assessed

Not the features. The judgement: what you noticed, what you asked, what you cut, and whether you left behind something that works without you.
