# FDE-240 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-240/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item, and must explain **one query you wrote that was wrong at first** and what your mistake was. SQL errors are almost always a wrong mental model of the data, and naming it is the learning.

🧪 Queries are graded by execution against a seeded database:

```bash
python -m pytest tests/ -v
```

---

## `A1` · Assignment — 15 queries on messy data · 20 pts · set W46 · due W46 Sun

**Do this:** the provided `tickets.db` contains 3 tables and no documentation. Answer 15 questions in `answers.sql`, each preceded by a comment with the question number:

Sample question types:
- How many tickets per team per month, for the last 6 months?
- Which agents have the highest average resolution time, with ≥20 tickets?
- Which tickets have no comments? (careful: "no rows" vs "NULL")
- What fraction of tickets are reopened within 7 days?
- Which customers have tickets across more than one team?
- Top 3 tags by median resolution time.

**Requirements:** every query returns exactly the requested columns, in the requested order; no `SELECT *`; each query has a one-line comment explaining the approach; date boundaries are explicit.

**Submit:** `A1/answers.sql`, `A1/NOTES.md`.

**Rubric (20):** 12 correctness (result-set comparison) · 4 readability (CTEs, aliases, formatting) · 2 no `SELECT *` or accidental cross joins · 2 `NOTES.md`.

---

## `Q1` · Quiz — 10 pts · due W47

10 questions: join types, `NULL` in `WHERE` vs `HAVING`, `COUNT(*)` vs `COUNT(col)`, `LEFT JOIN` + `WHERE` trap, aggregate semantics.

---

## `A2` · Assignment — Schema design and constraints · 20 pts · set W47 · due W48 Sun

**Do this:** design and build a schema for a support domain:
- `customers`, `teams`, `agents`, `tickets`, `comments`, `tags`, `ticket_tags`, `status_history`.
- Proper foreign keys with deliberate `ON DELETE` behaviour (justify each).
- Constraints that reject bad data: `CHECK` on status enum, priority range, `closed_at >= created_at`, unique email, unique (ticket, tag).
- A `UNIQUE` partial index or constraint where a ticket may only have one open assignment.
- Seed script with 200+ rows of realistic data.
- 5 integrity tests: each must attempt an invalid insert and expect rejection.

**Submit:** `A2/schema.sql`, `A2/seed.py`, `A2/INTEGRITY.md` (each constraint → what it prevents), `A2/NOTES.md`.

**Rubric (20):** 8 schema correctness and normalisation · 6 constraints are real and tested (not just declared) · 4 integrity test quality · 2 notes.

**Common failure:** declaring a foreign key but never testing that it rejects. The tests are the marks.

---

## `Q2` · Quiz — 10 pts · due W49

8 questions: index types and selectivity, when an index is ignored (function on column, leading wildcard), transaction isolation basics, deadlock causes.

---

## `P1` · Project — `support-analytics` · 20 pts · set W46 · due W49 Sun

**Goal:** portfolio artefact **#7** — the artefact that reads most like real customer work.

**Do this:** a `.sql` pack answering 10 business questions for the support org, plus a data-quality report.

**Deliverables:**
1. `queries/q01..q10.sql` — each with a header comment: the business question, the definition you assumed, the caveats.
2. `queries/views.sql` — 2–3 views that the queries build on (so the definitions live in one place).
3. `DATA-QUALITY.md` — 8 findings with the query that proves each: duplicates, orphaned FKs, impossible timestamps, status/`closed_at` inconsistencies, missing team assignment, etc.
4. `EXPLAIN.md` — for the 3 heaviest queries: the plan, the index used (or not), and one change you made.
5. `README.md` — how to load, run, and what the numbers mean.

**Requirements:** no query should take >2 s on the provided dataset; every business definition is stated once and reused.

**Submit:** the pack, `P1/NOTES.md`.

**Rubric (20):** 8 query correctness and business sense · 5 data-quality findings are real and evidenced · 4 views/definitions reused rather than copy-pasted · 3 `EXPLAIN.md` reasoning.

---

## `E1` · Exam — 20 pts · due W49 Sun

60 min, closed book, on paper + a scratch database: 8 queries written from scratch against a printed schema, plus one critique: "here is a schema and its 3 slowest queries — what is wrong and what would you change?"

**Rubric (20):** 14 queries · 6 critique (must name the index or the modelling problem, not just "optimise it").
