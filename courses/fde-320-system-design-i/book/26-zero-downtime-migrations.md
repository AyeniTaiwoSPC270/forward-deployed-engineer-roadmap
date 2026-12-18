# Migrations at scale, with zero downtime

> A migration is a deploy that changes the shape of the data. Done naively, it locks a table and takes the product down; done carefully, nobody notices.

## Why migrations hurt

- A schema change takes a lock, and a lock waits for every open transaction.
- A backfill writes millions of rows, bloating the table and the WAL.
- Old code and new code run at the same time during a rolling deploy.
- A rollback must be possible without a data restore.

The goal: every migration is compatible with both the old and the new code, so a deploy can roll back at any moment.

## The expand-contract pattern

1. **Expand**: add the new column or table, nullable, with no default that rewrites the table.
2. **Dual write**: the application writes both old and new.
3. **Backfill**: in batches, with a throttle, in the background.
4. **Switch reads**: to the new column, with a fallback.
5. **Stop writing** the old column.
6. **Contract**: drop the old column in a later release.

Each step is a separate deploy, and each is reversible. A rename is never one step.

## Adding a column

- Nullable, or with a constant default that Postgres can apply without a rewrite (recent versions handle this).
- Never `not null` without a default on a large table: it rewrites or fails.
- Add the column, backfill, then add the constraint as `not valid`, then validate.

```sql
alter table orders add column channel text;
-- backfill in batches
alter table orders add constraint orders_channel_nn check (channel is not null) not valid;
alter table orders validate constraint orders_channel_nn;
```

## Backfills

- In batches of 1,000–10,000 rows, with a sleep between.
- Ordered by primary key, with a resumable cursor.
- Throttled by the replica lag or the write latency, so the app stays fast.
- Idempotent, so a restart is safe.
- Run as a job, not in a migration file, so it can be paused.

A backfill that runs inside the deploy blocks the deploy and the database.

## Indexes

- Create concurrently where the database supports it (`create index concurrently`), so writes continue.
- A failed concurrent index build leaves an invalid index; check and drop it.
- Drop indexes concurrently too.
- Build the index before the query needs it, not during an incident.

## Large deletes

- Deleting millions of rows in one transaction holds locks and bloats.
- Delete in batches, with a pause.
- Or drop a partition, which is instant for time-partitioned tables.

Retention by partition drop is one of the strongest arguments for partitioning by time.

## Renames and type changes

- Rename: add new, dual-write, backfill, switch reads, drop old, then rename the new if the name matters.
- Type change: add a new column of the new type, backfill with conversion, switch, drop.
- Never `alter type` on a large table in one step.

## Constraints

- Add foreign keys as `not valid`, then validate.
- Validation scans the table; do it while traffic is low.
- Keep the constraint name explicit, so a later drop is unambiguous.

## The deploy sequence

```text
Deploy 1: add column, dual write        (old code still works)
Job:      backfill in batches
Deploy 2: read new, still write both    (rollback safe)
Deploy 3: write new only
Deploy 4: drop old column
```

Four deploys, days apart, and a rollback available at each step. Faster than an outage, and much less stressful.

## Testing migrations

- Run against a production-sized copy, and time it.
- Run against the previous version's data, including the awkward rows.
- Test the application's old code against the new schema (during a rolling deploy).
- Test the rollback path.

A migration tested only on an empty database proves nothing.

## The migration log

- Every migration has an id, a date, an author, and a rollback note.
- Applied migrations are recorded in the database.
- Irreversible migrations are marked and reviewed twice.
- The runbook says what to do if a migration fails halfway.

## The review questions

- Does this migration lock a large table?
- Can the old code run against the new schema?
- Can the new code run against the old schema?
- How long does the backfill take, and can it pause?
- What is the rollback?

:::practice "Plan an expand-contract"
1. Take a column rename and write the four deploys.
2. Add a column concurrently and backfill in batches.
3. Create an index concurrently and check for an invalid index.
4. Run the migration on a production-sized copy and time it.
5. Write the rollback and the failure runbook section.
:::

:::resources
WATCH | Zero-downtime migrations — expand, contract, and backfills (search: zero downtime database migration expand contract backfill) | https://www.youtube.com/results?search_query=zero+downtime+database+migration+expand+contract+backfill | draw the four deploys
READ | your database's documentation on concurrent index builds | — | check the caveats
:::

:::checklist
- Every migration is compatible with the old and the new code.
- Schema changes follow expand, dual-write, backfill, switch, contract.
- Backfills are batched, throttled, resumable, and idempotent.
- Indexes and constraints are created concurrently or validated separately.
- The migration is tested on production-sized data, with a rollback.
