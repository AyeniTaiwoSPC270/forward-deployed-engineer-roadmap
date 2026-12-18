# Indexes and query shape

> Most "the database is slow" problems are one query missing one index, or one query fetching a thousand rows it does not use.

## Queries before schemas

Design the data model from the queries, in this order:

1. List the five to ten reads and writes the product needs, with their volume.
2. Write the queries as SQL.
3. Look at the access patterns: by id, by tenant and date, by status, by search term.
4. Choose keys and indexes to serve them.
5. Only then write the table definitions.

A schema designed from an entity diagram produces tables, then a decade of indexes added in a panic.

## The B-tree, in one paragraph

Almost every index is a B-tree: sorted keys with pointers to rows. It serves equality (`= id`), range (`between`, `<`), prefix (`like 'abc%'`), and sorted output without a sort step. It does not serve substring search, and it does not help when the query fetches most of the table — a sequential scan is then cheaper.

That is the knowledge needed for 90% of index decisions.

## Composite index order

For `(tenant_id, created_at desc)`, the first column must be the equality filter, the second the range or sort:

```sql
-- served by (tenant_id, created_at desc)
select * from orders
 where tenant_id = $1
 order by created_at desc
 limit 50;
```

Rules:

- Equality columns first, then range or sort.
- An index on `(a, b)` also serves `a` alone, not `b` alone.
- Adding a column to the end is cheap; changing the order is a new index.
- Include the selected columns (`include`) to allow an index-only scan.

## Read the plan

```sql
explain (analyze, buffers)
select ...;
```

Look for:

- **Seq Scan** on a large table: missing index or intentionally low selectivity.
- **Rows estimate far off actual**: stale statistics; run `analyze`.
- **Nested Loop** over many rows: the join order is wrong.
- **Sort** on a large result: the index does not match the order.
- **Buffers read** in the thousands: the query touches too much.

The plan is the truth; the intuition is not.

## The N+1

```text
select * from orders where tenant = $1        -- 50 rows
for each order: select * from lines where order_id = $2   -- 50 queries
```

Fifty-one round trips where one join would do. Fix with a join, a batched `where id = any($1)`, or a dataloader. This is the most common performance bug in application code, and it is invisible until the row count grows.

## Pagination at depth

`offset 100000` makes the database read and discard 100,000 rows. Use keyset pagination:

```sql
select * from orders
 where tenant_id = $1 and (created_at, id) < ($2, $3)
 order by created_at desc, id desc
 limit 50;
```

with an index on `(tenant_id, created_at desc, id desc)`. Constant cost at any depth, and stable under inserts.

## Counts

- `count(*)` on a large table is a scan. It is not free.
- Cache an approximate count, or maintain a counter row.
- Use `count(*) over()` only when the row count is bounded.
- Never put a count of everything in a list response.

An endpoint that returns `total` with each page is a scan per request, and it is a common cause of a 200 ms list becoming 2 s at scale.

## Joins and cardinality

- Join on indexed columns, both sides.
- Prefer many-to-one joins that reduce the result, then expand.
- Watch for a join that multiplies rows (a one-to-many joined to a one-to-many).
- Denormalise only when the join is measured as the bottleneck.

## Statistics and bloat

- Run `analyze` after large data changes; stale statistics produce bad plans.
- Monitor table and index bloat; a bloated index is slower and larger.
- Partition very large tables by time or tenant, so vacuum and indexes stay manageable.

## Writes and indexes

Every index costs on write:

- Insert, update, and delete maintain every index.
- Ten indexes on a hot table can triple write latency.
- An unused index is pure cost; find and drop it.
- A partial index (`where status = 'open'`) is smaller and faster when the query matches it.

Measure write latency after adding indexes; a "read optimisation" can make the write path the bottleneck.

## Databases that are not Postgres

- MySQL: similar B-tree rules; `explain analyze` and watch for filesort.
- Document stores: indexes are explicit, and an unindexed query often scans everything.
- Search engines: relevant for text, not for transactional reads.
- Warehouses: columnar, so index rules differ; sort and partition keys matter more.

The principle holds: know the access pattern, measure the plan.

## The review questions

- What are the five hottest queries, with their volume?
- Which index serves each one, and is it a covering scan?
- Is there an N+1 in the request path?
- Is pagination keyset or offset?
- Is any count computed per request?
- What is the write cost of the indexes?

:::practice "Optimise one query"
1. Find your slowest endpoint and log its queries.
2. Run `explain analyze` on the top query.
3. Add a composite index in the right order, and compare.
4. Replace an offset page with keyset pagination.
5. Remove one unused index and measure the write latency.
:::

:::resources
WATCH | Indexes and query shape — composite order and plans (search: sql index design composite keyset pagination explain analyze) | https://www.youtube.com/results?search_query=sql+index+design+composite+keyset+pagination+explain+analyze | read one plan
READ | Use The Index, Luke, chapters 1–3 | — | check one composite index
:::

:::checklist
- The schema follows the five hottest queries, not an entity diagram.
- Composite indexes put equality first, then range or sort.
- Every critical query has a plan reviewed with actual rows.
- Pagination is keyset, and no list computes a full count per request.
- Unused indexes are found and dropped; write cost is measured.
