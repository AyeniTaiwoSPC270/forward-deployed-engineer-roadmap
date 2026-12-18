# Lab 6 — Three indexes, and one you must not build

**4 hours · 17 hidden tests · pass 70**

## Goal

Write `indexes.sql`: exactly three indexes for three known queries, on a table with 2,000 rows. Then leave the fourth query alone — the tests check that it still scans, because a `status` index would cost writes and buy nothing.

This is the lab where "add an index" stops being a reflex.

## Required interface

```
submission/indexes.sql
```

Three statements, no markers, executed after the schema and data are loaded:

```sql
create index ix_a on tickets(customer_id, status, created_at);
```

The index names must be `ix_a`, `ix_b` and `ix_c`. Each index must contain the columns of the query it serves, in an order that makes the query a search rather than a sort.

## The schema

```sql
tickets(id integer primary key,
        customer_id integer not null,
        assignee_id integer,
        status text not null,          -- 'open' | 'waiting' | 'closed'
        priority integer not null,
        title text not null,
        created_at text not null)      -- ISO-8601 UTC
```

2,000 rows. 40 customers, 1/3 of rows per status, about 1 in 7 rows unassigned.

## The three queries

```sql
-- Q_A: open tickets for a customer, newest first
select id, title from tickets
where customer_id = 7 and status = 'open'
order by created_at desc;

-- Q_B: waiting tickets for an assignee
select id from tickets
where assignee_id = 3 and status = 'waiting';

-- Q_C: a time window, newest first
select id from tickets
where created_at >= '2026-03-01T00:00:00Z'
order by created_at desc;
```

## The fourth, which must keep scanning

```sql
-- Q_D: one third of the table
select count(*) from tickets where status = 'open';
```

An index on `status` alone would be ignored by the planner here, because reading a third of the rows through an index is slower than reading the table — and it would still be maintained on every write. Do not create one.

## Acceptance criteria

1. `indexes.sql` applies cleanly to the loaded database and creates exactly three indexes.
2. Q_A's plan searches an index and does not sort. The column order must be `(customer_id, status, created_at)`.
3. Q_B's plan searches an index on `(assignee_id, status)`.
4. Q_C's plan searches an index on `(created_at)`.
5. Q_D's plan still scans `tickets` — no index has `status` as its first column.
6. All four queries return the same rows they returned before indexing.

## Marking

Q_A index 4 · Q_B index 3 · Q_C index 3 · Q_D left alone 3 · applies cleanly and no extra indexes 2.

## Hint ladder

1. Equality columns first, then the range or sort column: `(customer_id, status, created_at)`.
2. A composite index serves a query only if the query's equality columns are a prefix of it.
3. `(created_at)` is enough for Q_C; the planner reads it in order, so the `order by` needs no sort.
4. If you index `(status)` you fail criterion 5 — the point is to leave it out.
5. `explain query plan <query>` shows `SEARCH ... USING INDEX` or `SCAN`. Use it before you submit.
6. Do not create four indexes "just in case". The test counts them.

## Professional detail

The three indexes here are not three times the write cost of one — each insert now writes four places. On a table that takes 200 writes a second that is measurable, and on a table that takes 200 reads a second it is the reason the list endpoint is fast. Being able to say which of those two numbers matters, and to show the plan before and after, is what distinguishes tuning from guessing.
