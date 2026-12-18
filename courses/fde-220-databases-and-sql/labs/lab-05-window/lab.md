# Lab 5 — Windows: the latest row, the running total

**5 hours · 15 hidden tests · pass 70**

## Goal

Write `queries.sql`: six window queries. Each one replaces a self join or a correlated subquery with something a planner can run in one pass — and each one fails in a specific, instructive way if the frame or the tie-break is missing.

## Required interface

```
submission/queries.sql
```

| Key | Returns |
|---|---|
| `q1_latest_event` | `ticket_id`, `status`, `changed_at` — the newest event per ticket, ties broken by `id` desc, by `ticket_id` |
| `q2_running_total` | `day`, `amount_cents`, `running_total` — by `day` |
| `q3_ranks` | `name`, `score`, `rn`, `rnk`, `dense` — by `score` desc |
| `q4_delta` | `day`, `amount_cents`, `change` — `change` is NULL on the first row, by `day` |
| `q5_priority_share` | `priority`, `n`, `pct` — share of all tickets, by `priority` |
| `q6_top_two` | `customer_id`, `id`, `priority` — the two highest-priority tickets per customer (ties by `id` asc), by `customer_id` then rank |

## The schema

```sql
ticket_events(id, ticket_id, status, changed_at)
daily_revenue(day, amount_cents)
players(name, score)
tickets(id, customer_id, priority)
```

`pct` is rounded to one decimal, as a percentage of the whole table.

## Acceptance criteria

1. q1 returns exactly one row per ticket, and with two events at the same timestamp it picks the higher `id`. Deterministic, every run.
2. q2's first row equals its own amount; each later row is the previous total plus its amount.
3. q3 shows the three ranking functions agreeing on the first row and diverging after a tie — `rank` leaves a gap, `dense_rank` does not.
4. q4's first `change` is NULL, not zero.
5. q5's percentages sum to 100.0.
6. q6 returns at most two rows per customer and never filters in `WHERE` on the window result.
7. No `select *`.

## Marking

q1 3 · q2 2 · q3 3 · q4 2 · q5 2 · q6 2.

## Hint ladder

1. `row_number() over (partition by ticket_id order by changed_at desc, id desc)` then keep `rn = 1` in an outer query.
2. `sum(amount_cents) over (order by day)` — the default frame is "start of partition to current row".
3. `row_number()`, `rank()`, `dense_rank()` in the same `select`.
4. `lag(amount_cents) over (order by day)`; subtract from the current value. Do not `coalesce` it to zero.
5. `100.0 * count(*) / sum(count(*)) over ()`, inside a grouped query.
6. `row_number() over (partition by customer_id order by priority desc, id)` in a CTE, filter `<= 2` outside.
7. Windows run after `GROUP BY` and before `ORDER BY`; they cannot be referenced in `WHERE`.

## Professional detail

"Latest row per group" is the query behind almost every status column in every product you will work on. The tie-break is not pedantry: two events written in the same second are common (a status change and its audit row), and without `id desc` the badge on the ticket flips between two values on alternating page loads. That is a bug report nobody can reproduce, and this lab is where you stop writing it.
