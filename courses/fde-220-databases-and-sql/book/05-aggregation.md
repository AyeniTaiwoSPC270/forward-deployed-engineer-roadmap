# Chapter 5 — Aggregation, grouping, and HAVING

:::figure
Thirty sticky notes on a wall, being gathered into five clusters, each cluster with a number written on top.
:::

`GROUP BY` collapses rows. Every output row is a summary of one group, so every column you select must either be part of the grouping key or be wrapped in an aggregate. That rule is not a stylistic preference — it is what makes the answer well-defined, and PostgreSQL enforces it. SQLite will happily return an arbitrary row's value instead, which is exactly the sort of help you do not want.

## The vocabulary

```sql
select status,
       count(*)                    as rows,
       count(assignee_id)          as assigned,
       count(distinct customer_id) as customers,
       min(opened_at)              as first_opened,
       max(opened_at)              as last_opened
from tickets
group by status;
```

| Expression | Counts |
|---|---|
| `count(*)` | rows in the group, NULLs included |
| `count(col)` | rows where `col` is not NULL |
| `count(distinct col)` | distinct non-NULL values |
| `sum(col)` | sum of non-NULL values; `NULL` if the group is all NULL |
| `avg(col)` | mean of non-NULL values, **ignoring NULL rows entirely** |

That `avg` detail matters. If 8 of 10 tickets have a resolution time and 2 are still open, `avg(resolved_minutes)` averages 8 numbers, not 10 with zeros. Usually right; occasionally a silent inflation of your SLA metric. When in doubt, write the denominator yourself:

```sql
select sum(resolved_minutes) * 1.0 / count(*) as avg_over_all_tickets
from tickets
where opened_at >= '2026-05-01';
```

`sum(...) * 1.0` forces floating-point division. In Postgres, `integer / integer` is integer division and `7/2` is `3`; the `* 1.0` or a `::numeric` cast is not optional.

## HAVING is WHERE for groups

```sql
select customer_id, count(*) as open_tickets, sum(amount_cents) as exposure
from tickets
where status = 'open'            -- filters rows, before grouping
group by customer_id
having count(*) >= 5             -- filters groups, after aggregation
order by open_tickets desc, customer_id
limit 20;
```

Order matters for performance as well as meaning: filter rows in `WHERE` first so you group less. A `HAVING` that could have been a `WHERE` is a missed optimisation and, worse, a reward for a badly shaped query.

You can also filter an aggregate directly, which reads better than a `CASE` ladder:

```sql
-- postgres and sqlite 3.30+
select customer_id,
       count(*) filter (where status = 'open')  as open,
       count(*) filter (where status = 'closed') as closed
from tickets
group by customer_id;
```

The portable equivalent, which works everywhere:

```sql
select customer_id,
       sum(case when status = 'open'   then 1 else 0 end) as open,
       sum(case when status = 'closed' then 1 else 0 end) as closed
from tickets
group by customer_id;
```

## Grouping by more than one thing

```sql
select date(opened_at) as day, status, count(*)
from tickets
group by date(opened_at), status
order by day desc, status;
```

The grouping key is the *tuple* `(day, status)`. If you `group by date(opened_at)` but select `opened_at`, Postgres rejects the query and SQLite returns a random timestamp from each group — the same trap as before, one level up.

Grouping by an expression means the expression, not the alias: `group by date(opened_at)` works, `group by day` does not (in most engines). PostgreSQL allows positional `group by 1`, which is compact and unreadable; avoid it in code that someone else will maintain.

## NULL is its own group

`group by assignee_id` puts every unassigned ticket into one group with a NULL key. That is usually what you want, but it means a report can have a blank row at the top that nobody expected. Be explicit:

```sql
select coalesce(assignee_id, 0) as assignee_id, count(*)
from tickets
group by coalesce(assignee_id, 0)
order by count(*) desc;
```

## Windows vs groups, in one sentence

`GROUP BY` returns one row per group; a **window function** (chapter 7) returns one row per input row with a summary attached. "Total tickets per customer" is a group. "Each ticket, plus how many that customer has" is a window. Choosing the wrong one produces either a collapsed report you cannot join back, or a query that recomputes a total for every row.

## Two aggregates that pay for themselves

**Percent of total**, without a second query:

```sql
select status,
       count(*) as n,
       round(100.0 * count(*) / sum(count(*)) over (), 1) as pct
from tickets
group by status
order by n desc;
```

**First and last event per entity**, without a correlated subquery:

```sql
select ticket_id,
       min(changed_at) as first_change,
       max(changed_at) as last_change,
       count(*)        as changes
from ticket_events
group by ticket_id
having count(*) > 1;
```

:::practice "The average that lies"
Build a table of 10 tickets where 8 have `resolved_minutes` values and 2 are NULL. Compute `avg(resolved_minutes)`, then `sum(resolved_minutes) / count(*)`. Explain which one your SLA dashboard should use and why the other one flatters you. Then compute the per-status average with `filter` and confirm the NULL group is absent, not zero.
:::

:::box warn "Aggregating money"
`sum(amount_cents)` over integers is exact in Postgres (`bigint`) and can overflow `integer` at 2.1 billion cents — about $21 million, which a mid-size client reaches. Declare money columns `bigint`, and watch `sum()` results: Postgres widens `sum(integer)` to `bigint`, SQLite does not care, and both will surprise you at different thresholds.
:::

:::resources
WATCH | Chapter 5 — Aggregation, grouping, and HAVING — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+5+aggregation+grouping+having | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] Every non-aggregated column in your `SELECT` is in the `GROUP BY`.
- [ ] You know the difference between `count(*)` and `count(col)` and have used both on purpose.
- [ ] You put row filters in `WHERE` and group filters in `HAVING`.
- [ ] You can write conditional aggregation both with `filter` and with `sum(case ...)`.
- [ ] You know that `avg` ignores NULLs, and you have decided whether that is what you meant.
:::
