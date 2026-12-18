# FDE-240 · Answer Key

## `Q1` (10 × 1)

1. Inner returns only matched rows; left keeps every row from the left table and fills `NULL` where there is no match.
2. The `WHERE` on the right table runs after the join and discards the `NULL` rows a `LEFT JOIN` produced — turning it into an inner join. Move the condition into the `ON` clause.
3. `WHERE` filters rows before grouping; `HAVING` filters groups after aggregation.
4. `COUNT(*)` counts rows; `COUNT(col)` counts non-`NULL` values in that column.
5. `NULL != 100` is `UNKNOWN`, not `TRUE`, so the row is filtered out. Use `amount IS DISTINCT FROM 100` (or `(amount != 100 OR amount IS NULL)`).
6. Rows from both sides with no match.
7. `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `LIMIT`.
8. They must be in `GROUP BY` (or aggregated) — otherwise the result is undefined (and Postgres errors).
9. It transfers columns you don't need, breaks when the schema changes, prevents index-only plans, and leaks data to the API layer.
10. Joining a table to itself — e.g. find tickets closed by the same agent within an hour of each other, or the parent of a sub-ticket (`tickets.parent_id = tickets.id`).

## `Q2` (8 × 1.25)

1. Write cost: every insert/update/delete must maintain it, and it slows them down.
2. A function on the column makes the index unusable (it indexes the original value). Fix: an expression index on `lower(name)`, or normalise on write with a stored column.
3. It reads every row; correct when the table is small or when the query returns most rows (an index scan of many rows is often slower).
4. A covering index includes every column the query needs, so the plan never touches the table (index-only scan).
5. Missing index; function on an indexed column; N+1 queries from the application; returning far more rows or columns than needed.
6. Atomicity — all statements commit or none do — plus isolation from concurrent changes.
7. Under `READ COMMITTED`, each statement sees the latest committed data and can see a row change between statements; `SERIALIZABLE` makes the transaction behave as if it ran alone, at the cost of retries on conflict.
8. A deadlock — the database aborts one transaction. Avoid it by updating rows in a consistent order, keeping transactions short, and retrying the aborted one.

---

## `E1` (20)

**Queries (14):** 1.75 each. Full marks require correct result shape (columns, order, no duplicates from a bad join), and for the CTE and window function the structure must be genuinely right.

**Critique (6, 2 each):** must name the mechanism — e.g. "no index on `tickets.status` and the filter is on `status`, so it scans 2M rows", or "the `LEFT JOIN` is turned into an inner join by the `WHERE`, so the report silently drops customers with no tickets".

**Total 20.** Below 14 → redo `A1` queries 1–8 before `P1`.
