# Lab 2 — Seven questions, answered in SQL

**4 hours · 17 hidden tests · pass 70**

## Goal

Write `queries.sql`: seven named queries against a small ticketing database. The tests assert the exact rows, in the exact order, so an `ORDER BY` that is merely plausible fails.

This is the lab that turns "I can read SQL" into "I can write the query the report needs".

## Required interface

```
submission/queries.sql
```

One file, seven statements, each preceded by a marker line:

```sql
-- name: q1_open_titles
select ...
```

The harness splits the file on marker lines, executes each statement, and compares the rows. Rules:

- Every key below must be present exactly once.
- Each statement must be a single `select`; no `pragma`, no DDL, no writes.
- Column count and order are asserted. Where a name is given, alias to it.
- No `select *`.
- Trailing semicolons are fine.

## The schema

```sql
customers(id, name, email)
users(id, name, email)
tickets(id, customer_id, title, status, priority, assignee_id, opened_at)
```

`status` is `open`, `waiting` or `closed`. `priority` is 1–3, higher is more urgent. `assignee_id` is nullable. `opened_at` is a UTC ISO-8601 string.

## The queries

**q1_open_titles** — the `title` of every open ticket, most urgent first, then by `id` ascending.

**q2_unassigned** — `id` and `title` of every ticket with no assignee, by `id`.

**q3_may** — `id` of every ticket opened in May 2026, newest first, ties broken by `id` descending. It must use the index on `opened_at`; a `date()` wrapper will fail the plan check.

**q4_printer** — `id` and `title` of every ticket whose title contains `printer` in any case, by `id`.

**q5_bucket** — `id` and `bucket` for all tickets by `id`, where `bucket` is `'active'` for open, `'pending'` for waiting, and `'done'` for closed.

**q6_counts** — exactly one row with three columns: `total`, `assigned` (non-null assignee), `unassigned`.

**q7_top** — `id` of the three priority-3 tickets opened most recently, newest first.

## Acceptance criteria

1. All seven keys present, one statement each, no `select *`.
2. Rows and column order match exactly, including the tie-break in q1, q3 and q7.
3. q6 counts are three numbers in one row, not three rows.
4. q3's plan is a search on `opened_at`, not a scan.
5. Every statement runs without error on the fixture.

## Marking

q1 2 · q2 1 · q3 3 (rows 2, plan 1) · q4 2 · q5 2 · q6 2 · q7 1.

## Hint ladder

1. Write the `WHERE` first, then decide the `ORDER BY` — and always add the `id` tie-break when the order column can repeat.
2. `lower(title) like '%printer%'` is portable; `ilike` is Postgres-only and absent here.
3. For q3, compare the timestamp to a half-open range: `>= '2026-05-01T00:00:00Z' and < '2026-06-01T00:00:00Z'`.
4. `case when ... then ... end` is an expression; alias it.
5. `count(*) - count(assignee_id)` is the unassigned count; do not write a second query.
6. q7 is `order by opened_at desc, id desc limit 3` with `where priority = 3`.

## Professional detail

The tie-breaks are the point. Without them, q1 and q7 return a valid set in an undefined order, and the same query gives a different first page tomorrow — which is how a paginated report skips a row. A reviewer will ask "what makes this order total?" before they ask whether the numbers are right.
