# Chapter 12 — Reference

## Dialect gaps you will hit

| Topic | SQLite (practice) | PostgreSQL (ship) |
|---|---|---|
| Types | affinity, accepts anything | strict, rejects wrong types |
| Auto id | `integer primary key` | `bigint generated always as identity` |
| Timestamps | `text` ISO-8601 | `timestamptz`, `now()` |
| Booleans | 0/1 | `boolean` |
| Case-insensitive match | `like` (ASCII) | `ilike` |
| String concat | `\|\|` | `\|\|` |
| Null-safe equality | `is` / `is not` | `is distinct from` |
| `returning` | 3.35+ | always |
| `right`/`full join` | 3.39+ | always |
| `distinct on` | no | yes |
| `filter (where ...)` | 3.30+ | yes |
| Native JSON | `json_extract` | `jsonb`, `->`, `->>` |
| `explain` | `explain query plan` | `explain (analyze, buffers)` |
| Isolation default | single writer, serialised | read committed |
| `update ... from` | 3.33+ | yes |
| Date arithmetic | `date(x, '+7 days')` | `x + interval '7 days'` |

Rule: write for Postgres, run on SQLite, and keep the differences in one file — this one.

## The fifty words

**Relation** — a set of rows with the same columns. No order, no duplicates by definition.
**Primary key** — the column(s) that identify a row; unique, not null.
**Foreign key** — a value that must exist in another table's key.
**Constraint** — an invariant the database enforces on every write.
**Index** — a sorted structure for finding rows by value; costs on write.
**Selectivity** — how many rows a predicate keeps; low selectivity means an index rarely helps.
**Cardinality** — how many rows on each side of a relationship.
**Join** — match rows between tables; can multiply (fan-out).
**Aggregate** — collapses many rows into one.
**Window** — computes over related rows without collapsing them.
**CTE** — a named subquery, readable and reusable.
**Transaction** — an all-or-nothing unit of work.
**Isolation level** — what concurrent transactions may see.
**Lost update** — two read-modify-writes, one outcome.
**Deadlock** — two transactions waiting on each other's locks.
**N+1** — one query per row in a loop.
**Pool** — a fixed set of reusable connections.
**Migration** — a versioned, repeatable schema change.

## Query review checklist

Read every query in a pull request against this list. It catches most of what goes wrong.

- [ ] **Does it say what it needs?** No `select *` in code that ships.
- [ ] **Is the row count bounded?** A `limit`, or a documented reason it cannot grow.
- [ ] **Is the order total?** Every `order by` that feeds a `limit` has a tie-breaker.
- [ ] **Are the joins the right kind?** Left join with right-side filters in `on`, not `where`.
- [ ] **Is anything multiplied?** No `sum`/`count` across two one-to-many joins.
- [ ] **Are NULLs handled?** `not in` with a nullable subquery is a bug.
- [ ] **Is the filter sargable?** No function or cast wrapped around an indexed column.
- [ ] **Is there an index for the predicates?** In column order of the query.
- [ ] **Is the query inside a loop?** That is an N+1.
- [ ] **Is it inside a transaction that waits on the network?** Move the call out.
- [ ] **Are values bound, not formatted?** No f-string SQL, ever.
- [ ] **Was it run with real data volumes, with `explain`?** On 200 rows nothing is slow.

## Schema review checklist

- [ ] A primary key on every table, and you can name it.
- [ ] `on delete` chosen per foreign key, and foreign keys actually enforced (`pragma foreign_keys = on`).
- [ ] `not null` by default; nullability is a decision, not an accident.
- [ ] `unique` on every natural identifier (email, invoice number, external id).
- [ ] `check` constraints for every enum and every numeric range.
- [ ] Money as `bigint` cents or `numeric`, never a float.
- [ ] Timestamps `not null`, UTC, and `created_at` on everything.
- [ ] Indexes on foreign keys and on the columns the list endpoints filter by.
- [ ] No comma-separated lists, no `thing1..thing3`.
- [ ] JSONB only for payloads, with queried fields promoted to columns.
- [ ] A migration that can run against a copy of production, and a rollback plan.

## Diagnostics, in order

When a database problem is reported, work from cheapest to most expensive:

1. **Reproduce the query with `explain (analyze)`** on realistic data. Get the actual plan, not a guess.
2. **Look for `Seq Scan` on a big table, a `Sort`, or a nested loop with a high row estimate.** That node is the cost.
3. **Check the predicate is sargable.** `date(col) = x` → range. `col::text = 'x'` → no cast. `like '%x'` → trigram.
4. **Check the index column order** against the query's equality columns first, then range.
5. **Check statistics** (`analyze`), and whether the table has grown 100× since the plan was last good.
6. **Only then add an index**, and re-run `explain` to confirm the plan changed. If it did not, remove it.
7. If it is still slow, the problem is the shape: N+1, missing pagination, or a query doing work the application should do once.

## The three sentences to say in a review

1. "This query returns the right rows but the count is inflated by a second one-to-many join."
2. "This index will not be used, because the predicate wraps the column in `date()`."
3. "This endpoint runs one query per ticket; it needs a join or a batched `in`."

If you can say those three with evidence, you can review a data layer.

:::box note "What to read next"
*SQL Performance Explained* (Winand) for indexes, chapter by chapter, with diagrams.
*Designing Data-Intensive Applications* (Kleppmann), chapters 2–3 and 7, for storage and transactions at a level above any one engine.
PostgreSQL documentation: "Using EXPLAIN", "Transaction Isolation", "Index Types". Read them against a real query, not abstractly.
:::

:::resources
WATCH | Chapter 12 — Reference — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+12+reference | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You have this reference open while you review the next PR.
- [ ] You can name the dialect gap that broke the last query you ported.
- [ ] You know which checklist item you skip most often — and you have written it down.
:::
