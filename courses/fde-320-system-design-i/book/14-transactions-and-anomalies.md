# Transactions, isolation, and anomalies

> A transaction is a promise that a set of changes happens together. The interesting question is what the database allows other people to see while it does.

## What ACID actually means

- **Atomicity**: all or nothing.
- **Consistency**: constraints hold at commit.
- **Isolation**: concurrent transactions do not corrupt each other.
- **Durability**: a committed change survives a crash.

Isolation is the one with dials, and the dial is where the bugs live.

## The isolation levels

- **Read uncommitted**: sees uncommitted data. Rare and usually not implemented as described.
- **Read committed**: each statement sees the latest committed data. Postgres and Oracle default.
- **Repeatable read**: a stable snapshot for the transaction. Postgres implements it with snapshot isolation, which prevents most anomalies but allows write skew.
- **Serialisable**: as if transactions ran one at a time, with abort and retry required.

Write the level next to each transaction that matters. The default is not a decision; it is a coincidence.

## The anomalies, with fixes

**Lost update.** Two transactions read 100, both write 90 and 80; one update is lost.

```sql
-- fix: conditional update
update accounts set balance = balance - 10
 where id = $1 and balance >= 10
returning balance;
```

**Write skew.** Two doctors each check that another is on call, each goes off call; the invariant breaks.

Fix: serialisable isolation, or materialise the conflict (for example, a row per shift that both must update, which creates a real conflict).

**Phantom read.** A query returns different rows on re-execution within a transaction. Fix: repeatable read or a predicate lock, depending on the database.

**Dirty read.** Seeing uncommitted data. Fix: never use read uncommitted.

**Non-repeatable read.** The same row changes between two reads in a transaction. Fix: repeatable read.

## The update pattern that scales

Read-modify-write in the application is the source of most lost updates:

```text
read balance 100 → compute 90 → write 90
```

Two of these interleave and one write is lost. Use one of:

- **Atomic update** in SQL, as above.
- **Optimistic concurrency** with a version column.
- **Row lock** (`select ... for update`) inside a short transaction.
- **Serialisable** isolation with retry.

Always choose one deliberately, and test it with two concurrent writers.

## Locking, and its cost

- Row locks are cheap until they are contended.
- Table locks are almost always a mistake in a live system.
- Lock ordering matters: two transactions taking locks in opposite orders deadlock.
- Deadlocks are normal; the application must retry them.

Set `lock_timeout` and `statement_timeout` so a stuck query fails instead of blocking a queue.

## Transaction scope

- Keep transactions short: no network calls, no user input, no file IO inside.
- Do not send an email or call a vendor inside a transaction; use the outbox.
- Do not hold a transaction while rendering a response.
- Batch work in chunks, committing per chunk.

A transaction that waits on a vendor holds locks for seconds and blocks everyone behind it.

## Distributed transactions

Across services, ACID does not hold. Options:

- **Saga**: local transactions with compensations.
- **Outbox**: one local transaction, then asynchronous steps.
- **Two-phase commit**: when the systems support it and the latency is acceptable; rare in client work.
- **Single writer**: one service owns the state, others ask.

Chapter 15 covers the patterns in detail.

## Isolation and reporting

A long analytical query on the primary holds a snapshot and can block vacuum or bloat. Move reporting to a replica or a warehouse, with a snapshot at a defined time.

For a report that must be internally consistent (a month-end total), take one snapshot and compute everything from it, rather than reading across several queries.

## Testing transactions

- Two concurrent withdrawals: one fails, balance never negative.
- A constraint violation mid-transaction: nothing persists.
- A deadlock: the application retries and succeeds.
- A crash between commit and response: the client retry is idempotent.
- Write skew under the chosen isolation: the invariant holds or the transaction aborts.

These are small tests with database access, and they catch the bugs that only appear under load.

## The review question

For every write path, ask:

- What is the unit of work, and what is inside the transaction?
- What isolation level, and why?
- What happens under two concurrent writers?
- What happens if the process dies mid-transaction?
- What happens on a retry?

Five questions, five answers in the design document, no surprises in production.

:::practice "Break a balance"
1. Write two concurrent withdrawals of the full balance and observe the result.
2. Fix it with a conditional update, and re-run.
3. Add a version column and an optimistic update for another entity.
4. Introduce a deadlock deliberately and add retry logic.
5. Write the five review answers for one write path.
:::

:::resources
WATCH | Transactions and isolation — anomalies and fixes (search: database isolation levels anomalies lost update write skew) | https://www.youtube.com/results?search_query=database+isolation+levels+anomalies+lost+update+write+skew | list the anomalies
READ | your database's isolation documentation, once, carefully | — | note the default
:::

:::checklist
- The isolation level is explicit for every important transaction.
- Updates use atomic SQL or a version, never read-modify-write.
- Transactions are short and contain no network calls.
- Deadlocks are expected and retried.
- Concurrent-writer tests exist for the critical paths.
