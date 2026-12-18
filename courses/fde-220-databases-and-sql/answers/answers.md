# FDE-220 Model Answers

**Marker's copy · 100 marks · pass 70**

## Section A — Concepts (25)

**A1 (3).** `count(*)` counts rows; `count(col)` counts rows where `col` is not NULL; `count(distinct col)` counts distinct non-NULL values (1). Asking for "how many tickets have an assignee" with `count(*)` overstates it by every unassigned ticket (2). Example: `select count(*) as total, count(assignee_id) as assigned from tickets` — the two differ by exactly the unassigned rows.

**A2 (3).** The left join keeps every customer, but `WHERE` is applied after the join, so rows where `t.status` is NULL fail the test and are removed — which is an inner join in effect (2). Move the condition into the `ON` clause: `on t.customer_id = c.id and t.status = 'open'` (1). A test on `t.status is null or t.status = 'open'` also works but is a patch, not the fix.

**A3 (3).** Fan-out: each of the 3 comments is paired with each of the 2 attachments, giving 6 rows (1). Fixes: pre-aggregate each child table in its own subquery and left join the counts; or `count(distinct c.id)` and `count(distinct a.id)`; or two scalar subqueries (2 for any two).

**A4 (3).** Logical order: `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT` (2). An alias is created by `SELECT`, so it does not exist when `WHERE` runs; by `ORDER BY` it does (1).

**A5 (3).** (i) yes — `customer_id` is the leading column (1). (ii) no — `status` is not a prefix, so the index cannot be searched by it alone (1). (iii) yes — both equality columns are present and `opened_at` is the remaining suffix, so the range is served from the index (1).

**A6 (3).** `date(opened_at)` computes a new value per row, so the stored index entries — which hold timestamps — cannot be compared to the result (2). Rewrite as a half-open range:

```sql
select * from tickets
where opened_at >= '2026-05-01T00:00:00Z'
  and opened_at <  '2026-05-02T00:00:00Z';
```

(1). Drop the `select *` unless you genuinely need every column.

**A7 (4).** A lost update: two transactions read the same row, both compute a new value from the old one, and the second write overwrites the first (1). Read committed gives each statement a fresh snapshot but does not lock the row between a `select` and a later `update`, so both reads see the old value (1). Prevention: do the arithmetic in SQL (`set balance = balance - ?`), or `select ... for update` / `begin immediate` to lock, or a version column checked in the `where` clause (2 for any two).

**A8 (3).** N+1 (1). 51 queries for 50 tickets (1). Fix: join customers in the original query, or fetch the tickets and then one `where id in (...)` batch and group in Python (1).

## Section B — Trace (25)

**B1 (6).** Open tickets: 1 and 2 (customer 1), 4 (customer 2), 6 (customer 3).

| customer_id | n |
|---|---|
| 1 | 2 |
| 2 | 1 |
| 3 | 1 |

Order is `n desc, customer_id` (4 for the table, 2 for the ordering).

**B2 (6).**

| name | n |
|---|---|
| Acme | 2 |
| Beta | 2 |
| Delta | 0 |
| Gamma | 2 |

`count(t.id)` counts non-NULL ids, so Delta's single all-NULL row counts as 0 (4 for rows, 2 for explaining why Delta is 0 rather than 1).

**B3 (6).**

(a) `Acme 1`, `Acme 2`, `Beta 4`, `Delta NULL`, `Gamma 6` (2).
(b) `Acme 1`, `Acme 2`, `Beta 4`, `Gamma 6` (2).
Difference: in (a) the condition is part of the join, so Delta survives with a NULL ticket; in (b) the `WHERE` runs after the join and discards Delta's NULL row (2).

**B4 (7).** (a) Yes — `customer_id` and `status` are equality predicates on the first two index columns (3). (b) No — after those equalities the index is ordered by `opened_at`, so a descending scan of that range returns the rows already sorted (2). (c) `2`, then `1` (2).

## Section C — Diagnose (25)

**C1 (6).** Defect: `NOT IN` against a subquery that can return NULL. `x not in (1, 2, null)` is `x <> 1 and x <> 2 and x <> null`, and the last term is unknown, so the predicate is never true (3). User observes an empty list even though unassigned tickets exist (1). Fix (2):

```sql
select c.* from customers c
where not exists (select 1 from tickets t where t.assignee_id = c.id);
```

Or `left join ... where t.id is null`. Do not "fix" it by adding `where assignee_id is not null` to the subquery unless you can state why that is semantically right.

**C2 (6).** Defect: fan-out between two one-to-many joins — every payment is repeated once per invoice line, so `sum` multiplies (3). User observes totals that are sometimes exactly 2× or 3× (1). Fix (2):

```sql
select i.id, coalesce(p.paid_cents, 0) as paid_cents
from invoices i
left join (
    select invoice_id, sum(amount_cents) as paid_cents
    from payments group by invoice_id
) p on p.invoice_id = i.id;
```

If lines are also needed, aggregate them in a second subquery — never join two one-to-many tables and then `sum`.

**C3 (7).** Defect: N+1 — one query for the tickets plus one per ticket for the customer (3). User observes latency that grows linearly with the number of open tickets; 2,000 tickets is 2,001 round trips (1). Fix (3):

```python
rows = db.execute(
    "select t.id, t.title, c.name as customer_name"
    " from tickets t join customers c on c.id = t.customer_id"
    " where t.status = 'open'"
).fetchall()
```

or, when the child side is to-many, fetch children with one `where ticket_id in (...)` batch. If the batch is parameterised, remember SQLite's 999-parameter limit and chunk.

**C4 (6).** Four defects are visible; award 2 marks each for any three: `number` is nullable and not unique — the human-facing identifier must be both; `customer_id` has no `not null` and no foreign key, so invoices can be orphaned; `amount` is `real`, a float, for money; `status` has no `check`, so any string is accepted. Any three of the four score full marks here; naming four and fixing three is worth 6 only if the fix is shown.

```sql
create table invoices (
  id          integer primary key,
  number      text    not null unique,
  customer_id integer not null references customers(id) on delete restrict,
  amount_cents integer not null check (amount_cents >= 0),
  status      text    not null default 'draft'
                      check (status in ('draft', 'sent', 'paid', 'void'))
);
```

## Section D — Build (25)

**D1 (9).** Rows 4, `left join` 2, `count(case ...)` 2, `max(case ...)` 1.

```sql
select c.name,
       count(t.id) as total,
       count(case when t.status = 'open' then 1 end) as open_count,
       max(case when t.status = 'open' then t.opened_at end) as latest_open
from customers c
left join tickets t on t.customer_id = c.id
group by c.id, c.name
order by total desc, c.name;
```

`count(t.id)` gives 0 for a customer with no tickets, because the left join produces one row with a NULL id. Using `count(*)` there returns 1 and is a two-mark error. `max(case ...)` is correct because `max` ignores NULLs; `coalesce` is unnecessary and would turn "never opened" into an epoch.

**D2 (9).** Three marks per query: columns, justification, cost.

```sql
-- q1
create index ix_q1 on tickets(customer_id, status, opened_at);
```
Equality on the first two columns, then ordered by the third, so the `order by ... desc limit 20` reads 20 index entries and stops. Cost: every insert and every update to those columns maintains it; it is the largest of the three.

```sql
-- q2
create index ix_q2 on tickets(assignee_id, status);
```
Both predicates are equality; the order between them does not matter for this query, but keep the more selective first if you also serve other queries.

```sql
-- q3
-- no index, or a partial index if 'open' is a small minority:
create index ix_q3 on tickets(status) where status = 'open';
```
A plain `(status)` index is not worth it: "open" is a large fraction of the table, so the planner reads the table anyway, and you pay the write cost for nothing. A partial index is small and only covers the rows the query counts — but it is only a win when open tickets are a small slice.

A candidate who adds all three indexes without discussing q3's selectivity loses the q3 marks.

**D3 (7).**

Defects (2): the read-check-write is not atomic, so two concurrent payments both pass the overpayment check and both write (a lost update on `paid_cents`); and `stripe.charge` runs after `commit` but the handler has no way to retry or reconcile if the charge fails — the database says paid, the customer was never charged. (Also: the network call is *after* the commit here, so it does not hold a lock, but it still leaves the two systems inconsistent; a candidate who says it holds the transaction open should be corrected, not penalised twice.)

```python
def pay(invoice_id: int, amount_cents: int, request_id: str) -> None:
    with db:  # transaction: commit on success, rollback on exception
        cur = db.execute(
            "update invoices set paid_cents = paid_cents + ?"
            " where id = ? and paid_cents + ? <= amount_cents",
            (amount_cents, invoice_id, amount_cents),
        )
        if cur.rowcount == 0:
            raise ValueError("invoice missing or overpayment")
        db.execute(
            "insert into payment_requests (request_id, invoice_id, amount_cents)"
            " values (?, ?, ?)",
            (request_id, invoice_id, amount_cents),
        )
    stripe.charge(invoice_id, amount_cents, idempotency_key=request_id)
```

(4 for the conditional update / transaction, 1 for the idempotency key.) Required for correctness: a unique constraint on `payment_requests.request_id` so a retry is rejected or returns the original result, and an outbox or reconciliation job, because the charge happens outside the transaction and can fail after the commit (1).

## Mark bands

| Band | Marks | What it means |
|---|---|---|
| Distinction | 85–100 | Correct traces, plans reasoned about, no fan-out, a transaction you would merge |
| Merit | 70–84 | Right answers with one weak area — usually `ON` vs `WHERE` or selectivity |
| Refer | 55–69 | Works on the happy path; aggregates and concurrency are guesses |
| Fail | 0–54 | Believes `count(*)` counts non-null values, or that an index is always used |
