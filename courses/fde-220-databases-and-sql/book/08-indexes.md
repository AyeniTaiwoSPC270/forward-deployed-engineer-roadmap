# Chapter 8 — Indexes and the query planner

:::figure
A book with a ribbon marker in it, and beside it a very thick book with no marker and a hand flipping pages.
:::

An index is a second data structure, maintained on every write, that lets the engine find rows by value without reading the table. That sentence contains the whole trade: you pay on writes and storage to save on reads, and the only question worth asking is whether a particular read happens often enough to be worth it.

## What a B-tree actually is

A balanced tree of sorted keys, each entry pointing at the row. Two consequences:

- **Lookup is logarithmic.** Finding `id = 812345` in two million rows reads about 20 pages, not two million rows.
- **Sorted order is free.** Because the keys are sorted, an index on `(opened_at)` also gives you an ordered scan, which is how `order by opened_at` can avoid a sort.

An index on `(customer_id)` is a sorted list of customer ids with pointers to tickets. An index on `(customer_id, status)` sorts by customer first, then status within each customer. That order is not cosmetic — it decides which queries the index can serve.

## The left-prefix rule

Given `create index ix_tickets_customer_status on tickets(customer_id, status)`, the index can serve:

| Query | Uses the index? |
|---|---|
| `where customer_id = 7` | yes |
| `where customer_id = 7 and status = 'open'` | yes, both columns |
| `where status = 'open'` | **no** — status is not a prefix |
| `where customer_id = 7 and title like 'x%'` | partly: customer only |

Think of a phone book sorted by surname then first name: you can find "Smith, Ada" instantly, and you can find all Smiths, but you cannot find every Ada without reading the book. Column order in a composite index is a design decision that follows from the queries you actually run.

## When the planner ignores your index

Having an index and using it are different things.

- **Low selectivity.** If 60% of rows have `status = 'open'`, reading the index and then fetching 60% of the table is slower than reading the table. The planner knows this from statistics and correctly does a sequential scan. An index on a boolean is almost never useful on its own.
- **A function on the column.** `where date(opened_at) = '2026-05-01'` cannot use an index on `opened_at`, because the index stores timestamps, not dates. Rewrite as a range: `opened_at >= '2026-05-01' and opened_at < '2026-05-02'`. This is the single most common "why is my index not used" answer.
- **A type mismatch.** In Postgres, comparing a `text` column to an integer, or a `timestamptz` to a naive timestamp, can force a cast and lose the index.
- **Stale statistics.** After a bulk load, run `ANALYZE`. The planner decides from estimates, and estimates from last month are wrong.
- **Leading wildcard.** `like '%printer%'` cannot use a normal B-tree; that is what trigram or full-text indexes are for.

## Reading a plan

SQLite:

```sql
explain query plan
select * from tickets where customer_id = 7 and status = 'open';
```

```
SEARCH tickets USING INDEX ix_tickets_customer_status (customer_id=? AND status=?)
```

Postgres:

```sql
explain (analyze, buffers)
select * from tickets where customer_id = 7 and status = 'open';
```

```
Index Scan using ix_tickets_customer_status on tickets
  Index Cond: ((customer_id = 7) AND (status = 'open'::text))
  Buffers: shared hit=4
```

`SEARCH ... USING INDEX` and `Index Scan` are what you want. `SCAN tickets` and `Seq Scan` mean a full read; sometimes that is correct (small table, low selectivity) and sometimes it is the bug. **Always run `EXPLAIN` with real data volumes** — on 200 rows the planner does a table scan because it is cheaper, and you learn nothing.

:::box note "Covering indexes"
If an index contains every column a query needs, the engine never touches the table. Postgres calls this an index-only scan; SQLite shows `USING COVERING INDEX`. `create index ix_tickets_list on tickets(customer_id, status, opened_at)` can serve a list endpoint that selects exactly those three columns. It is a real speedup and it is also three columns of write cost — use it for one hot query, not everywhere.
:::

## What each index costs

Every `insert`, `update` of an indexed column, and `delete` must update every index on the table. A table with eight indexes writes nine places per insert. That is the honest reason a "just add an index" fix can make the system slower overall: you fixed a nightly report and slowed the write path that every user touches.

Rules of thumb that survive contact with production:

- Index the columns you join and filter on, in the order the queries use them.
- One composite index usually beats three single-column indexes for a multi-condition query.
- Foreign keys: index them, or every `on delete cascade` and every "children of this parent" query scans.
- Partial indexes are free wins for skewed data: `create index ix_open on tickets(customer_id) where status = 'open';` — smaller, and only covers the rows the query wants.
- Delete indexes nobody uses. Postgres tracks this in `pg_stat_user_indexes`; SQLite does not, so you have to reason about it.

## The hunt, in order

When an endpoint is slow:

1. Measure. `EXPLAIN (analyze)` the actual query, not a simplified version.
2. Find the node that dominates the time. Usually a `Seq Scan` on a large table or a `Sort`.
3. Check whether a predicate is unindexable because of a function, a cast, or a leading wildcard.
4. Check column order against the query's predicates.
5. Only then add an index, and re-measure. If the plan did not change, the index was not the problem.

:::practice "Prove it, don't assume"
Create a table with 100,000 generated rows. Run a filtered query and capture `explain query plan`. Add a matching index. Run again and diff the two plans, then time both with `python -m timeit` or a loop of 100 executions. Then run the function-wrapped version (`where date(x) = ...`) with the index present and confirm the plan ignores it. Write down all three plans; that page is your reference for the rest of the programme.
:::

:::resources
WATCH | Chapter 8 — Indexes and the query planner — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+8+indexes+query+planner | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You can explain what a B-tree buys and what it costs.
- [ ] You can say which queries a `(a, b)` index serves, and which it does not.
- [ ] You know the four common reasons an index is ignored.
- [ ] You have read a real `EXPLAIN` plan and found the expensive node.
- [ ] You rewrite `date(col) = x` as a range, every time.
- [ ] You have dropped an index that nothing used.
:::
