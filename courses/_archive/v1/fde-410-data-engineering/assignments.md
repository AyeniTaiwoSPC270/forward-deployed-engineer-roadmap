# FDE-410 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-410/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must state **what happens if this pipeline runs twice, and if it runs on a day with no new data.** Both answers are graded elsewhere too — but writing them down is how you find out you're wrong.

🧪 Run before submitting:

```bash
python -m pytest tests/ -v
```

---

## `A1` · Assignment — Profile and clean · 20 pts · set W79 · due W80 Sun

**Do this:** with the provided messy ticket export (`tickets_raw.csv`, ~40k rows):

1. **Profile:** dtypes, nulls, distincts, ranges, duplicate keys, category inconsistencies ("Open"/"open"/"OPEN"), impossible timestamps, encoding issues.
2. **Decide** per column: keep, clean, coerce, or quarantine — with a one-line reason.
3. **Clean** into `tickets_clean.parquet` (or a table): canonical enums, parsed dates in UTC, trimmed strings, deduped by business key.
4. **`DATA-QUALITY.md`:** 12 findings, each with the code that proves it and the decision.
5. **Reconciliation:** raw row count → clean row count → explanation of every dropped row (counted by category).

**Submit:** `A1/profile.py`, `A1/tickets_clean.parquet`, `A1/DATA-QUALITY.md`, `A1/RECONCILIATION.md`, `A1/NOTES.md`.

**Rubric (20):** 8 findings are real and quantified · 5 cleaning is defensible and reversible · 4 reconciliation accounts for every row · 3 notes.

---

## `L1` · Lab — Make it schedulable, 75 min · 10 pts · set W80 · due W81 Fri

**Do this:** take a provided naive script (`fetch_and_load.py`, runs, but re-inserts everything) and make it production-shaped:

1. Idempotent: re-running inserts nothing new.
2. Logs structured JSON with a run id and counts.
3. Retries transient HTTP failures with backoff; fails loudly on permanent errors.
4. Exit code non-zero on failure, zero on success.
5. A lock or single-flight guard so two runs can't overlap.
6. A `--backfill YYYY-MM-DD` flag.

**Submit:** the script, `L1/RUNS.md` (three runs: first, repeat, backfill — with counts proving idempotency), `L1/NOTES.md`.

**Rubric (10):** 5 idempotency proven by counts · 3 logging/retry/exit codes · 2 notes.

---

## `A2` · Assignment — Transformation layer · 20 pts · set W81 · due W82 Sun

**Do this:** build modelled tables on top of `tickets_clean`:

| Table | Grain |
|---|---|
| `dim_agent` | one row per agent |
| `dim_customer` | one row per customer |
| `dim_date` | one row per day |
| `fct_tickets` | one row per ticket |
| `fct_ticket_events` | one row per status change |
| `mart_daily_ops` | one row per day: created, closed, backlog, median resolution |

Requirements: idempotent rebuild (`--full-refresh` and incremental); **data tests** — uniqueness on keys, not-null on criticals, referential integrity, accepted values, freshness; a `schema.yml`-style doc for each table and column.

**Submit:** the transform SQL/models, the data tests, `A2/LINEAGE.md` (a small diagram), `A2/NOTES.md`.

**Rubric (20):** 8 models are correct at the stated grain · 6 data tests are meaningful (not just not-null everywhere) · 4 lineage is accurate · 2 notes.

---

## `Q1` · Quiz — 10 pts · due W82 Fri

10 questions: idempotency, incremental load strategies, why grain matters, fact vs dimension, data test types.

---

## `E1` · Exam — 15 pts · due W83 Fri

60 min: a broken pipeline plus its logs. Find the double-load bug (a retry without a dedupe key) and the silent data loss (a `try/except: continue` around a parse), and write the fix for each.

**Rubric (15):** 6 double-load diagnosed and fixed · 6 data loss found (it is silent — this is the hard one) · 3 explanations name the mechanism.

---

## `P1` · Project — `ticket-pipeline` · 25 pts · set W79 · due W84 Sun

**Goal:** portfolio artefact **#14** — the pipeline that feeds everything AI in this programme.

**Deliverables:**
1. **Extract:** from the provided API (or a snapshot fixture) with pagination, retry, and a watermark for incremental runs.
2. **Load:** into a warehouse (DuckDB or Postgres — document the choice).
3. **Transform:** the six models from `A2`, with data tests.
4. **Orchestrate:** scheduled (cron, Airflow, or a documented `make` target), with a run log table recording each run's counts, duration and status.
5. **Quality dashboard or report:** freshness, row counts vs expected, test failures.
6. **`RUNBOOK.md`:** how to re-run a failed day, how to backfill a month, what to check when counts drop.
7. **Idempotency proof:** the test suite runs it twice and asserts identical tables.

**Submit:** the project, `P1/RUNBOOK.md`, `P1/NOTES.md`.

**Rubric (25):** 8 correctness and idempotency (proven by tests) · 6 data tests and quality reporting · 5 orchestration and run log · 4 runbook · 2 notes.

---

## Passing note

The one thing an interviewer will ask: "how do you know it's right?" Your answer is the data tests plus the reconciliation. Everything else is plumbing.
