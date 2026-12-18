# Lab 4 — Numbers a client will believe

**5 hours · 17 hidden tests · pass 70**

## Goal

Write `queries.sql`: seven aggregate queries for a support dashboard. The data contains NULLs on purpose, so an average that ignores them and an average over all rows give different answers — and the dashboard has to say which one it means.

## Required interface

```
submission/queries.sql
```

One `-- name: key` marker per query, one `select` each.

| Key | Returns |
|---|---|
| `q1_status_counts` | `status`, `n` — every status, by `n` desc then `status` |
| `q2_customer_coverage` | `customer_id`, `total`, `resolved`, `pct` — by `customer_id` |
| `q3_having` | `name`, `n` — customers with 2 or more tickets, by `n` desc then `name` |
| `q4_priority_split` | `priority`, `open_count`, `closed_count` — by `priority` |
| `q5_averages` | one row: `avg_resolved`, `avg_all` |
| `q6_event_span` | `ticket_id`, `first_change`, `last_change`, `changes` — tickets with more than one event, by `ticket_id` |
| `q7_share` | `status`, `n`, `pct` — every status with its share of all tickets, by `n` desc then `status` |

## The schema

```sql
customers(id, name)
tickets(id, customer_id, status, priority, resolved_minutes)  -- resolved_minutes nullable
ticket_events(id, ticket_id, changed_at)
```

## Definitions

- `resolved` counts tickets with a non-null `resolved_minutes`.
- `pct` is a percentage rounded to one decimal: `round(100.0 * part / whole, 1)`.
- `avg_resolved` is `avg(resolved_minutes)`; `avg_all` is the total divided by **every** ticket, resolved or not.
- `open_count` / `closed_count` count only those two statuses; a `waiting` ticket contributes to neither.

## Acceptance criteria

1. Every ticket is counted exactly once in q1 and q7; the counts sum to the table size.
2. q2's percentages are rounded to one decimal and include zero for a customer with no resolved tickets.
3. q3 filters groups, not rows — a `WHERE` on the count will not parse.
4. q4 produces one row per priority, including a priority with no closed tickets.
5. q5's two averages differ, and the difference is explained by the NULL rows.
6. q6 only includes tickets with more than one event.
7. q7's percentages sum to 100.0 (rounding aside).

## Marking

q1 1 · q2 3 · q3 1 · q4 2 · q5 2 · q6 2 · q7 1.

## Hint ladder

1. `group by status order by count(*) desc, status`.
2. `count(*)` counts rows; `count(resolved_minutes)` counts non-null values. Use both in one row.
3. `sum(case when status = 'open' then 1 else 0 end)` — or `count(*) filter (where ...)` if your engine has it.
4. `having count(*) >= 2`.
5. `avg()` ignores NULLs, so the denominator is the number of non-null rows. Divide by `count(*)` for the other answer.
6. `min(changed_at)`, `max(changed_at)`, `count(*)` with `having count(*) > 1`.
7. A window (`sum(count(*)) over ()`) works inside a grouped query; so does a scalar subquery for the total.

## Professional detail

Every dashboard number is a definition, and most disagreements about a dashboard are disagreements about the denominator. Writing both averages in q5 forces the choice into the open — which is exactly the conversation to have with a client *before* the SLA report ships, not after someone notices the numbers improved when the open tickets grew.
