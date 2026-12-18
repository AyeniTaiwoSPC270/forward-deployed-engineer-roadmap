# Chapter 9 — Transactions, isolation, and lost updates

:::figure
Two hands reaching for the same ledger line at once; a dotted line splitting into two possible futures, only one of which is written down.
:::

A transaction is a unit of work that either fully happens or does not. That is atomicity, and it is the easy half. The hard half is isolation: what two transactions running at the same time are allowed to see of each other, and what happens when they want the same row.

## The four anomalies

These are the failure modes, in increasing subtlety:

| Anomaly | What happens |
|---|---|
| **Dirty read** | You read a value another transaction wrote and has not committed; it may roll back |
| **Non-repeatable read** | You read a row twice in one transaction and get different values |
| **Phantom read** | You run the same `WHERE` twice and get different *rows* |
| **Lost update** | Two transactions read-modify-write the same row; one overwrites the other |

Dirty reads are prevented by every isolation level above "read uncommitted" in practice; PostgreSQL does not even allow them. Lost updates are the one that costs money, and they are preventable with the right level *or* the right SQL.

```sql
-- balance = 100
-- transaction A                        -- transaction B
begin;                                   begin;
select balance from acct where id = 1;   select balance from acct where id = 1;  -- both read 100
update acct set balance = 100 - 30 ...;  update acct set balance = 100 - 50 ...;
commit;                                  commit;   -- balance is 50, not 20
```

Two withdrawals, one result, and the second one erased the first. Nothing errored.

## The isolation levels

| Level | Dirty | Non-repeatable | Phantom | Lost update |
|---|---|---|---|---|
| Read uncommitted | possible | possible | possible | possible |
| Read committed *(Postgres default)* | no | possible | possible | **possible** |
| Repeatable read | no | no | possible* | no (Postgres aborts) |
| Serializable | no | no | no | no |

\* PostgreSQL's repeatable read also prevents phantoms; the SQL standard allows them.

Read committed means each *statement* sees a fresh snapshot. Repeatable read means the whole transaction sees one snapshot. Serializable means the database will abort one of two conflicting transactions with a serialization error, and your application must be prepared to **retry**.

The default level is not a bug: most reads are single-statement, and stronger isolation costs concurrency. The bug is doing a read-modify-write and assuming the default protects you.

## Three ways to fix a lost update

**1. Do the arithmetic in SQL** — the update is atomic by itself:

```sql
update accounts set balance = balance - 30 where id = 1;
```

No read in the application, no window between read and write. This is the correct answer most of the time, and it is two characters longer than the wrong one.

**2. Lock the row** — when the new value depends on the old one in a way SQL cannot express:

```sql
begin;
select balance from accounts where id = 1 for update;   -- blocks other writers
update accounts set balance = $1 where id = 1;
commit;
```

`for update` in Postgres, `begin immediate` in SQLite (which locks the database for writing). Lock ordering matters: two transactions locking rows in opposite orders deadlock, and one will be killed.

**3. Optimistic concurrency** — a version column, checked on write:

```sql
update tickets
set title = $1, version = version + 1
where id = $2 and version = $3;
-- 0 rows affected means someone else won; re-read and retry
```

This is what you use when the gap between read and write includes a human or a network call. It turns a silent overwrite into a detectable conflict, and the application can then show "this ticket changed while you were editing".

:::box warn "Idempotency is not isolation"
Isolation stops two transactions corrupting each other. It does not stop the *same* request arriving twice — a retried payment, a double-clicked button, a webhook delivered again. For that you need an idempotency key with a unique constraint: the second insert fails, and the handler returns the first result. Chapter 10 shows the table.
:::

## Deadlocks

Two transactions each hold a lock the other wants. The database detects the cycle and kills one (Postgres: `deadlock detected`, SQLSTATE `40P01`).

Prevention is mostly ordering: always lock rows in a consistent order (by primary key, ascending), and keep transactions short — never hold a transaction open across an HTTP call to a third party. That last rule is why the outbox pattern from FDE-215 exists.

## SQLite is different, and simpler

SQLite has one writer at a time. Its modes:

```sql
begin;                 -- deferred: lock when needed
begin immediate;       -- take the write lock now
begin exclusive;       -- block readers too (WAL mode makes this rare)
```

In WAL mode readers do not block the writer and the writer does not block readers, but writes are serialised. `database is locked` is SQLite's deadlock message, and the fix is a busy timeout plus short transactions:

```python
conn = sqlite3.connect("app.db", timeout=5.0)   # wait up to 5s for the lock
conn.execute("pragma journal_mode = wal")
```

:::practice "Break it on purpose"
In two terminals against a scratch SQLite file in WAL mode:

1. `begin immediate` in terminal A, insert a row, do not commit.
2. `begin immediate` in terminal B, insert, and watch it block or fail.
3. Commit A, then let B proceed.

Then reproduce the lost update with two Python processes doing read-then-write with a `sleep` in between, and fix it with `begin immediate`. The reproduction is the exercise; the fix is the easy part.
:::

## What goes in one transaction

Everything that must be consistent together, and nothing that involves waiting on a human or a network. A typical order:

```
begin
  insert order
  insert order_lines        -- same unit: a half order is meaningless
  update inventory          -- must not oversell
commit
  -- then, outside: enqueue email, call the payment provider
```

The moment you put a 2-second HTTP call inside that block, you hold locks for 2 seconds and a timeout leaves you unsure whether you charged the card. That uncertainty is what the outbox pattern removes.

:::resources
WATCH | Chapter 9 — Transactions, isolation, and lost updates — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+9+transactions+isolation+lost+updates | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You can name the four anomalies and which one costs money.
- [ ] You know your database's default isolation level and what it does not protect.
- [ ] You write `update x = x - 1` rather than read-modify-write.
- [ ] You can explain `for update` and one reason it deadlocks.
- [ ] You have a version column or an idempotency key on at least one write path.
- [ ] No transaction you own spans a network call.
:::
