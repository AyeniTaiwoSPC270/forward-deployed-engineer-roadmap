# Data Engineering Essentials

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 3 (72 hours) |
| **Weeks** | 79–84 · 22 May – 2 Jul 2028 |
| **Prerequisites** | FDE-240 · FDE-110 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

Nearly every customer AI or analytics project dies in the same place: the data. Not the model, not the prompt — the data. It arrives in spreadsheets, has three definitions of "active customer", and the pipeline that moves it was written by someone who left. An FDE who can build a small, reliable, scheduled pipeline is the person who unblocks the whole engagement.

## Learning outcomes

1. Build an ELT pipeline that extracts from an API/spreadsheet, loads to a warehouse, and transforms with SQL.
2. Profile a dataset and state its quality problems in writing before building on it.
3. Schedule a pipeline, make it idempotent, and re-run it safely.
4. Model data for analytics (fact/dimension) and explain why the model helps.
5. Use pandas and DuckDB for files, SQL for structure, and know when to use which.
6. Ship a pipeline someone else can operate: logs, failure alerts, runbook.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **79** | Data modelling, warehouse concepts, ELT vs ETL | DataTalks.Club **Data Engineering Zoomcamp** modules 1–2 (free) | — |
| **80** | pandas + DuckDB: extract, clean, profile | pandas "10 minutes" + "Comparison with SQL" · DuckDB docs "Python API" | `A1` |
| **81** | Orchestration: DAGs, idempotency, retries, backfills | Zoomcamp module 2 (workflow orchestration) · Airflow "Core Concepts" | `L1` |
| **82** | Transformations with dbt-style SQL, tests on data | dbt docs "Building a dbt project" (free) · Great Expectations concepts | `A2`, `Q1` |
| **83** | Incremental loads, data quality checks, exam | Zoomcamp module 3 (warehousing) · "Designing Data-Intensive Applications" ch. 3 (skim) | `E1` |
| **84** | Build week — productionise the pipeline | Your FDE-330 observability work | `P1` |

**Deload week:** week 83 (6 hours).

## Method

- **Profile before you build.** One hour of row counts, nulls, duplicates and weird categories saves a week.
- **Idempotent or it doesn't count.** Re-running a pipeline must not double your data. The test suite proves this.
- **Files with pandas, structure with SQL.** Do not write 400 lines of pandas to do a join.
- **Push the logic into the transform layer**, not the extract layer — so it is testable.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W80 | W80 Sun | Profile + clean a provided messy ticket dataset; deliver a data-quality report and a cleaned table |
| `L1` | Lab | 10 | W81 | W81 Fri | Timed 75-min: turn a script into an idempotent, scheduled task with retry and logging |
| `A2` | Assignment | 20 | W82 | W82 Sun | Transformation layer: 6 modelled tables with data tests (uniqueness, not-null, referential, accepted values) |
| `Q1` | Quiz | 10 | W82 | W82 Fri | 10 questions: idempotency, incremental loads, data modelling, quality tests |
| `E1` | Exam | 15 | W83 | W83 Fri | 60 min: given a broken pipeline and its logs, find the double-load bug and the silent data loss |
| `P1` | Project | 25 | W79 | W84 Sun | **`ticket-pipeline`** — scheduled ELT from API → warehouse → modelled tables + quality dashboard + runbook |
| | | **100** | | | |

## Auto-graded tests

```bash
python -m pytest tests/ -v
```

The suite runs your pipeline twice against a fixture dataset and asserts (a) identical output — idempotency, (b) expected row counts, (c) all data tests pass, (d) the quality report flags the three seeded defects.

## Passing criteria

- ≥70/100, **and**
- running the pipeline twice produces identical tables (proven by the test suite, not by assertion), **and**
- the `P1` runbook lets someone else re-run a failed day without asking you.

## Portfolio artefact

**`ticket-pipeline`** — a real pipeline with quality tests and a runbook. This is the artefact that makes AI work in `FDE-420`/`FDE-430` possible: the capstone's retrieval layer is fed by this pipeline.

## Next

`FDE-420 Applied ML & LLM Foundations` — week 85.
