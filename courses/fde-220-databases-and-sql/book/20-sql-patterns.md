# The patterns you will write every week

> A small set of SQL shapes covers most production work. Learn them exactly, because the near-miss versions are where the bugs live.

## Upsert

Insert or update, atomically.

```sql
INSERT INTO settings (user_id, key, value)
VALUES ($1, $2, $3)
ON CONFLICT (user_id, key)
DO UPDATE SET value = EXCLUDED.value, updated_at = now();
```

`EXCLUDED` is the row that would have been inserted. The conflict target must be a unique index; without it, Postgres raises an error rather than guessing.

For "insert only if absent", use `ON CONFLICT DO NOTHING` and check the affected row count to learn whether it inserted.

The subtle bug: concurrent upserts can deadlock when two transactions insert overlapping keys in different orders. Sort the batch by key before inserting, or use a single statement with `UNNEST`.

```sql
INSERT INTO settings (user_id, key, value)
SELECT * FROM UNNEST($1::int[], $2::text[], $3::text[])
ON CONFLICT (user_id, key) DO UPDATE SET value = EXCLUDED.value;
```

## Pagination

**Offset** is simple and wrong at scale: the database scans and discards `OFFSET` rows, so page 10,000 reads 100,000 rows.

```sql
-- fine for the first few pages
SELECT * FROM orders ORDER BY created_at DESC LIMIT 20 OFFSET 40;
```

**Keyset** (cursor) pagination uses the last row as the starting point:

```sql
SELECT * FROM orders
WHERE (created_at, id) < ($1, $2)
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

It is stable under inserts, constant cost, and requires an index on `(created_at, id)`. The cost: no jumping to page 57, which almost no user does.

The extra `id` in the comparison breaks ties: two orders with the same timestamp would otherwise cause a row to be skipped or repeated.

## Top N per group

The most-asked interview question and a real one: latest order per customer, highest score per team.

```sql
SELECT * FROM (
  SELECT o.*, ROW_NUMBER() OVER (
    PARTITION BY customer_id ORDER BY created_at DESC
  ) AS rn
  FROM orders o
) t WHERE rn = 1;
```

`ROW_NUMBER` gives exactly one per group. `RANK` gives ties the same rank and then skips; `DENSE_RANK` does not skip. Choose deliberately: for "latest per customer", `ROW_NUMBER` with a tiebreaker is usually right.

In Postgres, `DISTINCT ON` is shorter and often faster:

```sql
SELECT DISTINCT ON (customer_id) *
FROM orders ORDER BY customer_id, created_at DESC;
```

## Running totals and deltas

```sql
SELECT day, revenue,
       SUM(revenue) OVER (ORDER BY day) AS running,
       revenue - LAG(revenue) OVER (ORDER BY day) AS change,
       AVG(revenue) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS ma7
FROM daily_revenue;
```

The frame clause matters: the default `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` includes peers with the same ordering value, which surprises people on ties. Be explicit.

## Gaps and islands

Finding consecutive runs — a user active five days in a row, a service up for an hour.

```sql
SELECT user_id, MIN(day) AS start_day, MAX(day) AS end_day, COUNT(*) AS len
FROM (
  SELECT user_id, day,
         day - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day))::int AS grp
  FROM activity
) t
GROUP BY user_id, grp
HAVING COUNT(*) >= 5;
```

The trick: subtracting a row number from a date makes consecutive dates share a constant. It is worth memorising, because the alternative is a loop.

## Existence and anti-joins

```sql
-- customers with no orders
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);

-- or
SELECT c.* FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;
```

`NOT IN` with a nullable subquery returns no rows at all when the subquery contains a `NULL`, because `x <> NULL` is unknown. Use `NOT EXISTS`. This is the single most common silent SQL bug.

## Conditional aggregation

One query, several counts:

```sql
SELECT
  COUNT(*) FILTER (WHERE status = 'paid') AS paid,
  COUNT(*) FILTER (WHERE status = 'refunded') AS refunded,
  SUM(amount) FILTER (WHERE status = 'paid') AS revenue
FROM orders
WHERE created_at >= $1;
```

The portable form is `SUM(CASE WHEN ... THEN 1 ELSE 0 END)`. Both are far better than three round trips or a `GROUP BY status` that requires reshaping in the application.

## Cohort retention

```sql
WITH first_seen AS (
  SELECT user_id, DATE_TRUNC('month', MIN(created_at)) AS cohort
  FROM events GROUP BY user_id
)
SELECT f.cohort,
       DATE_TRUNC('month', e.created_at) AS month,
       COUNT(DISTINCT e.user_id) AS users
FROM events e JOIN first_seen f USING (user_id)
GROUP BY 1, 2 ORDER BY 1, 2;
```

The pattern — compute a per-entity anchor, join back, group by the difference — covers retention, churn, time-to-second-purchase and most lifecycle questions.

## Soft delete, and the queries it breaks

`deleted_at IS NOT NULL` must appear in every query, and someone will forget. Two defences.

**A view** that filters deleted rows, used by default, with the base table for admin queries.

**A partial index** to keep the common case fast:

```sql
CREATE INDEX idx_orders_active ON orders (customer_id)
WHERE deleted_at IS NULL;
```

The rule: soft deletes are a schema decision with a query-wide cost. If you adopt them, adopt the view too.

## Idempotent writes for jobs

A nightly job must be safe to re-run.

```sql
BEGIN;
DELETE FROM daily_summary WHERE day = $1;
INSERT INTO daily_summary SELECT ... WHERE day = $1;
COMMIT;
```

Delete-then-insert inside a transaction is the simplest correct form, and it is far more reliable than an upsert over a complex aggregate.

## A short list of silent bugs

- `NOT IN` with a nullable column.
- `COUNT(column)` versus `COUNT(*)` when the column is nullable.
- Integer division: `5/2 = 2` in Postgres integer arithmetic; cast to numeric.
- `BETWEEN` with timestamps excludes the last day's later times; use `>= start AND < end`.
- `GROUP BY` with a column not in the group, in databases that permit it.
- Comparing a timestamp without time zone to one with, across a DST boundary.
- `NULL` in a unique constraint: multiple nulls are allowed, which may not be what you wanted.

Each of these is a one-line fix and a multi-hour investigation. Reading the list once is cheaper than finding them one at a time.

:::practice "Write the seven shapes"
1. Implement an upsert with `ON CONFLICT` and verify concurrent safety with two sessions.
2. Convert an offset-paginated endpoint to keyset and compare page-1000 timing.
3. Write top-N-per-group with both `ROW_NUMBER` and `DISTINCT ON`; compare plans.
4. Compute a 7-day moving average and a running total.
5. Find users active five consecutive days.
6. Write a cohort retention query and a conditional-aggregation summary.
:::

:::resources
WATCH | The patterns you will write every week — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+patterns+will+write+every+week | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I use `NOT EXISTS` rather than `NOT IN` against nullable columns.
- Pagination is keyset for anything deep, with a tiebreaker column.
- Every batch job is idempotent: rerunning it changes nothing.
:::
