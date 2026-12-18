# Migrations without downtime

> A schema change is the only deploy that can destroy data. It also runs while old and new code are both live, which is the fact that makes most naive migrations wrong.

## The compatibility rule

During a rolling deploy, the old code runs against the new schema for minutes or hours. So:

**Every migration must be compatible with the code before it and the code after it.**

That single rule explains the expand/contract pattern. You never rename a column in one step; you add, dual-write, migrate readers, then remove — four deploys, each safe.

## Expand and contract

Renaming `total` to `total_cents`.

**Deploy 1 — expand.** Add `total_cents`. Keep `total`. Code writes both, reads `total`.

```sql
ALTER TABLE orders ADD COLUMN total_cents bigint;
```

**Deploy 2 — backfill.** In batches, outside a long transaction.

```sql
UPDATE orders SET total_cents = total * 100
WHERE total_cents IS NULL AND id BETWEEN $1 AND $2;
```

**Deploy 3 — switch reads.** Code reads `total_cents`, still writes both.

**Deploy 4 — contract.** Drop `total` after no code references it.

Each step is reversible by redeploying the previous version. That property is the whole point.

## The operations that lock

Postgres examples, and they are the ones that cause incidents.

**`ALTER TABLE ... ADD COLUMN ... DEFAULT`** rewrites the table before version 11; safe after 11 for non-volatile defaults. Check your version rather than assuming.

**`ALTER TABLE ... ALTER COLUMN TYPE`** rewrites the table and takes an exclusive lock. On 50 million rows that is minutes of downtime. Use a new column plus a backfill instead.

**`CREATE INDEX`** blocks writes; `CREATE INDEX CONCURRENTLY` does not, but it takes longer and can fail, leaving an invalid index. Always concurrent on a live table, and check for invalid indexes after.

**`ADD CONSTRAINT ... FOREIGN KEY`** takes a lock while validating; `NOT VALID` then `VALIDATE CONSTRAINT` validates without blocking writes.

**`DROP COLUMN`** is fast in Postgres (it marks the attribute dropped) but the space is not reclaimed until a rewrite.

```sql
-- the safe form
ALTER TABLE orders ADD CONSTRAINT fk_customer
  FOREIGN KEY (customer_id) REFERENCES customers(id) NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT fk_customer;
```

## Backfilling without hurting

A single `UPDATE` over 50 million rows holds locks, bloats the table, and can exhaust the WAL.

The batch pattern:

```sql
UPDATE orders SET total_cents = total * 100
WHERE id IN (
  SELECT id FROM orders
  WHERE total_cents IS NULL
  ORDER BY id
  LIMIT 1000
);
```

Loop until zero rows, sleep briefly between batches, and log progress. Then add the `NOT NULL` constraint as `NOT VALID`, validate it, and only then set it.

Rules: batch size small enough that each transaction is short (500–5,000 rows), idempotent condition (`IS NULL`), and a resumable loop. A backfill that crashes at 60% must be restartable without special handling.

## Zero-downtime checklist

For any change, answer these before writing the migration.

- Does the old code still work after this migration? 
- Does the new code work before this migration? (For the deploy order.)
- Does it lock the table, and for how long at production row counts?
- Can it be rolled back by redeploying, without losing data?
- Is the backfill batched and resumable?
- Does the index build concurrently?
- Is there a data check to run after?

Seven questions, five minutes, and they prevent the class of incident that gets its own postmortem.

## Migration tooling

Use one, and make it boring.

**Alembic** (SQLAlchemy), **Django migrations**, **Flyway**, **golang-migrate**, **Rails migrations**. Each gives you an ordered, versioned list, a record of what ran, and a down migration.

The properties that matter: ordered and immutable once applied, checksummed so a modified file is detected, applied by the deploy rather than by a person, and run in a transaction where the database supports transactional DDL (Postgres does; MySQL does not for most DDL).

If your tool cannot run a migration transactionally, every migration must be written so partial application is harmless — usually by making each statement idempotent (`IF NOT EXISTS`).

## Rolling back

Two kinds of rollback, and teams conflate them.

**Code rollback**: redeploy the previous version. Works if the schema is backward compatible. This is why expand/contract matters.

**Data rollback**: undo the schema and the data change. Only possible if you kept the old data, which usually means you did not drop the column yet.

The practical rule: within a deploy window, you can always roll back the code; you can rarely roll back the data. So make the schema change backward compatible and leave the destructive step for a later deploy, after the new code has proven itself.

## Testing a migration

Three tests, all cheap.

**Up/down/up** on an empty database in CI. Catches syntax, ordering, and missing down migrations.

**Against production-like volume** in staging: seed 1% of production rows (or 10 million synthetic) and time the migration. A 40-minute lock is a finding, not a surprise.

**Against the previous release's queries.** Run the previous version's test suite against the migrated schema. That is the compatibility check, and it is the one nobody does.

## The failure that repeats

A migration that is correct on an empty database, correct in staging with 1,000 rows, and takes the site down on 80 million rows. The mechanism is always the same: a lock held for the duration of a rewrite.

The defence is also always the same: know the row count, know which operations rewrite, and use the concurrent/`NOT VALID` forms. That knowledge fits on one page, and this chapter is that page.

:::practice "Migrate a table safely"
1. Create a table with 1 million rows.
2. Time a naive `ALTER COLUMN TYPE` on it; note the lock.
3. Redo it as add-column, batched backfill, and swap.
4. Add a foreign key with `NOT VALID`, then validate it, and time both.
5. Build an index concurrently and check for an invalid index after a forced failure.
6. Run the previous release's tests against the migrated schema.
:::

:::resources
WATCH | Migrations without downtime — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+migrations+without+downtime | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every migration is compatible with both the old and new code.
- Locks are known and bounded; backfills are batched, idempotent and resumable.
- I leave the destructive step for a separate, later deploy.
:::
