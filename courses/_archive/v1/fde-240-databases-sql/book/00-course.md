# Databases & SQL

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2 (48 hours) |
| **Weeks** | 46–49 depth block (intro module in 39–40) · 27 Sep – 24 Oct 2027 |
| **Prerequisites** | FDE-120 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

Almost every FDE engagement starts with the customer's data already in a database you didn't design, and someone asking "can we get a number out of this by Friday?" SQL is the highest-leverage single skill in the role: it turns a five-day Python job into an afternoon, and it is the language customers' teams already speak.

The 2-week intro module (weeks 39–40, inside FDE-230's slots) covers just enough to use SQLModel. This block is the real course.

## Learning outcomes

1. Write `SELECT` with joins, aggregates, `GROUP BY`/`HAVING`, subqueries and CTEs from scratch.
2. Design a normalised schema and justify each table, key and constraint.
3. Recognise and fix the four classic slow-query causes (N+1, missing index, function on column, SELECT *).
4. Read an `EXPLAIN` plan and explain what it says about a query.
5. Handle migrations and data integrity (foreign keys, unique constraints, transactions).
6. Answer a customer question with one query and a one-sentence caveat about data quality.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **39–40** *(intro, in FDE-230)* | Tables, `SELECT`, `WHERE`, `ORDER BY`, inserts | SQLBolt lessons 1–6 (sqlbolt.com) | — |
| **46** | Joins, aggregates, `GROUP BY`, `HAVING` | SQLBolt 7–12 · pgexercises.com "Basic" + "Joins" | `A1` |
| **47** | Subqueries, CTEs, window functions | pgexercises "Aggregates", "Modifying data" · PostgreSQL tutorial ch. 2–3 | `Q1` |
| **48** | Schema design, keys, indexes, transactions | CS50 **SQL** lecture (cs50.harvard.edu/x) · Use The Index, Luke (use-the-index-luke.com) | `A2` |
| **49** | Performance, `EXPLAIN`, data quality, exam | Postgres docs "Using EXPLAIN" · pgexercises "Window" | `Q2`, `P1`, `E1` |

## Method

- **Write queries by hand, not with an ORM.** The ORM comes back in FDE-410; the SQL is the skill.
- **Run every query twice:** once for the answer, once for `EXPLAIN`. Ten seconds extra teaches more than a tutorial.
- **Set up a local Postgres** (Docker or the installer) in week 46 and use it for everything after.
- **Name your CTEs like sentences.** If a query needs a comment to be readable, the shape is wrong.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W46 | W46 Sun | 15 queries against a provided messy dataset (joins, aggregates), each with a one-line explanation |
| `Q1` | Quiz | 10 | W47 | W47 Fri | 10 questions: join types, `NULL` semantics, aggregate traps |
| `A2` | Assignment | 20 | W48 | W48 Sun | Design + build a schema for a support-ticket domain: DDL, constraints, seed data, 5 integrity tests |
| `Q2` | Quiz | 10 | W49 | W49 Fri | 8 questions: indexes, `EXPLAIN`, transactions |
| `P1` | Project | 20 | W47 | W49 Sun | **`support-analytics`** — a `.sql` pack answering 10 business questions + a data-quality report |
| `E1` | Exam | 20 | W49 | W49 Sun | 60 min, closed book: 8 queries + 1 schema critique |
| | | **100** | | | |

## Auto-graded tests

`tests/` runs your queries against a seeded SQLite/Postgres fixture and compares result sets:

```bash
python -m pytest tests/ -v
```

If your query returns the right rows in the right order, it passes. No partial credit for "nearly".

## Passing criteria

- ≥70/100, **and**
- `A2` schema has foreign keys and at least 3 constraints that actually reject bad data (the tests prove it), **and**
- you can explain every query in `P1` out loud without re-reading it.

## Portfolio artefact

**`support-analytics`** — a query pack + data-quality report. This is the artefact that reads most like real customer work, because it is: "here are your numbers, and here is what's wrong with your data".

## Next

`FDE-250 Engineering Practice` — week 50.
