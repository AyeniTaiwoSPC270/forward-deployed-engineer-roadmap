# Chapter 7 — Window functions

:::figure
A column of numbers with a second, narrow column alongside it, each row carrying the running total up to and including itself.
:::

A window function computes something over a set of rows **without collapsing them**. That single property replaces a whole family of self-joins and correlated subqueries: running totals, ranks, "the latest row per customer", percent of total, and the difference from the previous row.

The syntax has three parts:

```
function(...) OVER (
    PARTITION BY <group it into buckets>
    ORDER BY     <order inside each bucket>
    <frame: which rows of the bucket are visible>
)
```

`PARTITION BY` is like `GROUP BY` but it does not merge rows. `ORDER BY` inside `OVER` defines the sequence the function walks. The frame defines how much of that sequence each row can see. Default frame with an `ORDER BY`: everything from the start of the partition up to the current row — which is why `sum(x) over (order by d)` is a running total.

## Rank, and the three ways to rank

```sql
select name, score,
       row_number() over (order by score desc) as row_number,
       rank()       over (order by score desc) as rank,
       dense_rank() over (order by score desc) as dense_rank
from players;
```

With scores `100, 90, 90, 80`:

| score | row_number | rank | dense_rank |
|---|---|---|---|
| 100 | 1 | 1 | 1 |
| 90 | 2 | 2 | 2 |
| 90 | 3 | 2 | 2 |
| 80 | 4 | 4 | 3 |

`row_number` is a strict sequence and needs a deterministic order or it is a coin flip. `rank` leaves a gap after a tie. `dense_rank` does not. "Top 3 players" is a `rank() <= 3` (or `dense_rank() <= 3`) question, and whether ties should both appear is a product decision, not a SQL one.

## The latest row per group

The most useful query in this book:

```sql
with ranked as (
    select e.*,
           row_number() over (
               partition by ticket_id
               order by changed_at desc, id desc
           ) as rn
    from ticket_events e
)
select * from ranked where rn = 1;
```

Read it as: number the events within each ticket, newest first; keep number one. This is the portable, index-friendly alternative to `distinct on` (Postgres-only) and to a correlated `max()` join that breaks on ties. Note the tie-breaker `id desc`: without it, two events with the same timestamp give a nondeterministic pick, and your "current status" flickers between requests.

Postgres has a shorter form:

```sql
select distinct on (ticket_id) *
from ticket_events
order by ticket_id, changed_at desc, id desc;
```

`distinct on` keeps the first row of each `(ticket_id)` group according to the `ORDER BY`, so the `ORDER BY` must start with the `DISTINCT ON` expression. It is faster and it is not portable; SQLite has neither.

## Running totals and moving averages

```sql
select day, amount_cents,
       sum(amount_cents) over (order by day) as running_total,
       avg(amount_cents) over (
           order by day
           rows between 6 preceding and current row
       ) as seven_day_avg
from daily_revenue
order by day;
```

`rows between 6 preceding and current row` is a **frame** of seven rows. `range between ...` works on values rather than row counts, which matters when days are missing: `range between interval '6 days' preceding and current row` gives a true calendar week even with gaps. Getting this wrong produces a "7-day average" that is actually seven observations spread over a month.

## Lag, lead, and deltas

```sql
select day, amount_cents,
       amount_cents - lag(amount_cents) over (order by day) as change,
       lead(amount_cents) over (order by day)             as next_day
from daily_revenue
order by day;
```

`lag`/`lead` take an optional offset and default: `lag(x, 7, 0)`. The first row of a partition has no predecessor, so the result is NULL unless you give a default — and a NULL in a `sum` is skipped, which is how a "total change" quietly understates.

## Percent of total, and of partition

```sql
select assignee_id, status, count(*) as n,
       round(100.0 * count(*) / sum(count(*)) over (partition by assignee_id), 1) as pct_of_assignee,
       round(100.0 * count(*) / sum(count(*)) over (), 1) as pct_of_all
from tickets
group by assignee_id, status;
```

Window functions run **after** `GROUP BY`, so they can see aggregate results. That is why `sum(count(*)) over ()` is legal: the inner `count(*)` has already produced one row per group, and the window sums those.

## Where they are not allowed

`WHERE` runs before windows exist (chapter 3's logical order), so you cannot filter on `row_number()`. You need a CTE or subquery to name the result, then filter outside:

```sql
-- invalid
select *, row_number() over (order by id) as rn from tickets where rn <= 10;

-- valid
select * from (
    select *, row_number() over (order by id) as rn from tickets
) t where rn <= 10;
```

This is why `rn = 1` queries are always wrapped. It is the same alias-visibility rule as chapter 3, one layer deeper.

:::box warn "Windows are not free"
A window with an `ORDER BY` on an unindexed column sorts every partition. On a million-row table that is a real cost, and it appears at the top of `EXPLAIN` as a `Sort` node. If the window is only used to pick one row per group and you have an index on `(ticket_id, changed_at desc)`, the planner can sometimes avoid the sort entirely — chapter 8 explains when.
:::

:::practice "Current state, three ways"
Given `ticket_events(id, ticket_id, status, changed_at)`, write the current status per ticket using (a) `row_number`, (b) a correlated `max(changed_at)` join, (c) `distinct on` if you are on Postgres. Create a fixture where a ticket has two events at the same timestamp and observe which methods give a stable answer. That fixture is the test you should have written the first time.
:::

:::resources
WATCH | Chapter 7 — Window functions — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+7+window+functions | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You can explain `row_number`, `rank` and `dense_rank` with a tie example.
- [ ] You can write "latest row per group" from memory, with a tie-breaker.
- [ ] You know the default frame and how to write an explicit one.
- [ ] You know windows run after `GROUP BY` and before `ORDER BY`/`LIMIT`.
- [ ] You always wrap a window you need to filter on.
:::
