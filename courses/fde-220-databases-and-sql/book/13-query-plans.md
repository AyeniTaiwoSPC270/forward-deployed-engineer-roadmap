# Reading a query plan

> The database will tell you exactly why a query is slow. It is in the plan, and most engineers never look.

## EXPLAIN, and EXPLAIN ANALYZE

`EXPLAIN` shows the plan the planner chose. `EXPLAIN ANALYZE` runs the query and shows the plan with actual times and row counts.

```sql
EXPLAIN ANALYZE
SELECT o.id, o.total, c.email
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.created_at >= now() - interval '7 days'
ORDER BY o.created_at DESC
LIMIT 50;
```

Always use `ANALYZE` when tuning. The estimated plan can differ from reality, and the difference between estimated and actual rows is often the diagnosis itself.

The output is a tree, read from the innermost (most indented) node outward. Each node has:

- **cost**: startup..total, in arbitrary units
- **rows**: the planner's estimate
- **width**: average bytes per row
- **actual time**, **rows**, **loops**: only with `ANALYZE`

## The nodes that matter

**Seq Scan**: reads the whole table. Correct for small tables or when most rows match; a problem when it is on a large table with a selective filter.

**Index Scan**: walks the index, fetches rows from the heap. Good for selective filters.

**Index Only Scan**: answers from the index alone. The best case; it requires the columns to be in the index.

**Bitmap Heap Scan**: builds a bitmap from one or more indexes, then reads the heap in physical order. Good for medium selectivity and for combining indexes.

**Nested Loop**: for each row of the outer input, scan the inner. Good when the outer set is small and the inner has an index. Catastrophic when the outer is large and the inner has no index.

**Hash Join**: build a hash of the smaller input, probe with the larger. Good for large joins without useful ordering.

**Merge Join**: both inputs sorted on the join key, merged. Good when both sides are already indexed on the key or the sort is needed anyway.

**Sort**: an explicit sort. Watch for "Sort Method: external merge Disk" — that means it spilled to disk.

**Aggregate / GroupAggregate / HashAggregate**: grouping. HashAggregate is usually faster; GroupAggregate avoids a sort when input is ordered.

## The three numbers that diagnose

**Estimated rows versus actual rows.** If they differ by more than 10×, the planner is working with bad statistics, and every decision above that node is suspect. Fix with `ANALYZE`, or with extended statistics for correlated columns.

**Loops.** A node with `loops=10000` and `actual time=0.5` costs 5 seconds total. Beginners read the per-loop time and miss the multiplication.

**Rows removed by filter.** `Rows Removed by Filter: 998000` on an index scan means the index was used, but most rows it returned were discarded — the index is not selective for this query.

```
Index Scan using idx_orders_created on orders
  Index Cond: (created_at > ...)
  Filter: (status = 'paid')
  Rows Removed by Filter: 950000
```

That is the signature of a composite index opportunity: `(status, created_at)` would eliminate the filter.

## Selectivity and statistics

The planner estimates how many rows a condition returns, using statistics gathered by `ANALYZE` (automatic by default): a histogram of values, a distinct-count estimate, and a correlation factor.

Things that break the estimates:

**Stale statistics** after a bulk load. Run `ANALYZE` after big imports.

**Correlated columns.** City and postcode are correlated; the planner multiplies their selectivities and underestimates badly. Postgres 10+ supports `CREATE STATISTICS` for this.

**Functions on columns.** `WHERE lower(email) = 'x'` cannot use a plain index on `email`, and the planner may not estimate it well. Use a functional index.

**Parameterised queries with skew.** A prepared statement for `status = $1` may get a plan for the average value, which is terrible for the rare one. Postgres 12+ can replan; older versions need `plan_cache_mode` tuning or separate statements.

**Wildcards.** `LIKE '%foo'` cannot use a B-tree. Use a trigram index (`pg_trgm`) if you need it.

## The tuning loop

1. Run `EXPLAIN ANALYZE`. Find the node with the largest actual time × loops.
2. Ask why that node is expensive: too many rows, too many loops, or disk spill.
3. Fix the cause:
   - too many rows scanned → add or change an index
   - too many loops → the join order or the driving set is wrong, often because of a bad estimate
   - disk spill → raise `work_mem` for the session, or reduce the row width
4. Rerun and compare. Keep the plan if it improved; revert if not.
5. Record the before/after in the migration or the PR.

The loop is empirical. Guessing which index helps is slower than reading the plan.

## Indexes that match the query

A composite index is usable left to right. `(customer_id, created_at)` serves `WHERE customer_id = ?` and `WHERE customer_id = ? AND created_at > ?`, but not `WHERE created_at > ?` alone.

```sql
CREATE INDEX idx_orders_customer_created
  ON orders (customer_id, created_at DESC);
```

Rules of thumb:

- Equality columns first, then range, then ordering.
- An index that covers all selected columns avoids the heap fetch: `CREATE INDEX ... INCLUDE (total)`.
- A partial index is smaller and faster when the query filters a constant subset: `WHERE status = 'pending'`.
- Every index costs write throughput and disk. Four indexes on a write-heavy table is usually too many.

## When the plan will not change

Some queries cannot be fixed with an index.

**`OFFSET` pagination** on a large table scans and discards. Use keyset pagination.

**`COUNT(*)`** on a huge table is a full scan in Postgres by design. Use an approximate count from statistics, or maintain a counter.

**`ORDER BY random()`** sorts everything. Sample differently.

**`SELECT DISTINCT`** over a large join often means the join is wrong.

**N+1 patterns** are not a plan problem but they show as thousands of fast index scans. Fix in the application.

## A worked example

```sql
EXPLAIN ANALYZE
SELECT * FROM events
WHERE tenant_id = 42 AND type = 'signup'
  AND created_at > now() - interval '30 days';
```

Plan shows a Seq Scan over 20 million rows, 12 seconds. Estimated rows 4,500, actual 1.2 million — the estimate is off by 250× because `tenant_id` and `type` are correlated and statistics are stale.

Fixes, in order of value: run `ANALYZE`; add `(tenant_id, type, created_at)`; rerun. The new plan is an Index Scan returning 1.2M rows in 900 ms — still slow because the query selects everything, so add a covering index or limit the columns. Three changes, each justified by a number in the plan.

:::practice "Tune three queries"
1. Create a table with a million rows and a realistic distribution.
2. Write a query with a filter on two columns; read the plan and the estimate-versus-actual gap.
3. Add a composite index in the right column order; compare plans.
4. Write a join that produces a nested loop over a large outer set; fix it with an index or a rewrite.
5. Force a disk sort with a small `work_mem`; observe the spill and fix it.
6. Record before/after timings in a table.
:::

:::resources
WATCH | Reading a query plan — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+reading+query+plan | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I read `EXPLAIN ANALYZE`, not just `EXPLAIN`, before tuning.
- I compare estimated and actual rows to decide whether statistics are the problem.
- Every index I add has a query it serves, and I count the write cost.
:::
