# Testing the database, not around it

> Half the bugs that reach production live in the layer your unit tests mock away: the query, the transaction, the constraint, the migration. Test it against a real database or accept that you have not tested it.

## Why the mock lies

A mocked repository returns what the test author believed the database would return. That belief is exactly what needs checking.

What the mock cannot tell you:

- whether the SQL is valid
- whether the index makes it fast enough
- whether the transaction isolation level gives you the consistency you assume
- whether the unique constraint fires before or after the insert
- whether the migration works on a table with a million rows
- whether the ORM's lazy loading issues N+1 queries

The rule: mock the *network*, not the *database*. Run a real database, locally or in a container, and point the tests at it.

## A test database that behaves like production

Three properties matter.

**Same engine and version.** SQLite in tests and Postgres in production tests a different system. Differences in type coercion, `NULL` ordering, locking and `RETURNING` are precisely the bugs you would otherwise ship.

**Same schema, applied by migrations.** Build the test schema by running your real migrations from empty. That tests the migrations on every run, which is the cheapest way to catch a broken one.

**Isolated per test.** A transaction rolled back after each test is fast and clean. When the code under test commits (it often does), use a truncate between tests or a template database.

```python
import pytest

@pytest.fixture
def db(conn):
    conn.execute("BEGIN")
    yield conn
    conn.execute("ROLLBACK")
```

For committed transactions, a schema-per-worker template is the practical alternative: create the schema once, clone it per test, drop it after.

## What to test

**Queries return the right rows.** Seed a small, explicit dataset and assert the result set. Include the empty case, the one-row case and the duplicate case.

**Constraints hold.** Insert a duplicate into a unique column and assert the error. Insert a null into a not-null column. Violate a foreign key. These are the guarantees the application relies on, and they are cheap to test.

**Transactions do what you think.** Two connections: one begins, updates, does not commit; the other reads. Assert what it sees at the isolation level you configured. This test is how teams discover they are relying on a level they do not have.

**Migrations are reversible and safe.** Run up, run down, run up again. Then run against a seeded copy with production-like row counts and check the duration and lock behaviour.

**The query plan uses the index.** `EXPLAIN` the hot query and assert no sequential scan on a large table. A plan test is a regression test for performance.

```python
def test_hot_query_uses_index(db):
    plan = db.execute("EXPLAIN SELECT * FROM orders WHERE customer_id = 1").fetchall()
    text = " ".join(str(r) for r in plan)
    assert "Seq Scan" not in text
```

That test is crude and it catches the real failure: an index dropped in a migration, or a query changed so the index no longer applies.

## Seeding data without drift

A shared fixture dataset becomes load-bearing: tests start depending on row 3 existing, and nobody dares change it.

Two disciplines.

**Each test creates what it needs**, through a factory, with explicit values. `make_order(total=1999, status="paid")` — readable in the test, no hidden coupling.

**Factories default to valid** and allow overrides. The default values are documented in one place; the test states only what matters for its assertion.

```python
def make_order(conn, **kw):
    row = {"total": 1000, "status": "pending", "currency": "GBP"}
    row.update(kw)
    cur = conn.execute(
        "INSERT INTO orders (total, status, currency) VALUES (%s, %s, %s) RETURNING id",
        (row["total"], row["status"], row["currency"]),
    )
    return cur.fetchone()[0]
```

The alternative — a 5,000-row SQL seed file — is faster to write once and slower every day after.

## Migrations as the highest-risk change

A migration is the only code change that can destroy data and cannot be rolled back by redeploying. Test it accordingly.

**Forward and back.** Apply, revert, apply. If the down migration is missing, that is a finding, not a detail.

**On realistic volume.** A migration that takes 2 seconds on 100 rows can take 40 minutes on 10 million and hold a lock for the duration. Seed a copy with production-like counts in a staging database and measure.

**Under concurrent writes.** An `ALTER TABLE` that rewrites the table blocks writes; a backfill in the same transaction as the schema change locks for the whole duration. The safe pattern: add nullable column, backfill in batches, add constraint, drop old column — four deploys, no long lock.

**Compatibility with the previous release.** During a rolling deploy, old code runs against the new schema. Test that the old queries still work after the migration.

## Performance tests belong here too

The database is where performance dies, and it dies silently in tests that use 100 rows.

Seed a realistic volume — 100k rows is enough to make plans differ from 100 — and assert a query count or a duration budget.

```python
def test_no_n_plus_one(db, client):
    with count_queries() as q:
        client.get("/orders?limit=50")
    assert q.count <= 2
```

A query-count assertion is stable across machines, unlike a duration assertion, and it catches the N+1 that makes a page slow at scale.

## When SQLite is acceptable

For pure logic that happens to be stored — a small local tool, a CLI with a cache — SQLite is fine and fast. The moment you use Postgres-specific features (JSONB, arrays, `ON CONFLICT`, window functions, `RETURNING`), the test database must match. Decide per repository and write the decision down, because "we use SQLite in tests" silently becomes "we do not test the SQL".

:::practice "Test the layer you usually mock"
1. Add a containerised Postgres to a project and point the tests at it.
2. Replace one mocked repository with the real one.
3. Write a constraint test for a unique index and one foreign key.
4. Write a two-connection test that demonstrates your isolation level.
5. Run the migration up/down/up against a seeded table with 100k rows; record the time.
6. Add a query-count test to an endpoint and see whether it reveals an N+1.
:::

:::resources
WATCH | Testing the database, not around it — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+testing+database+around | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- At least the repository layer is tested against the real engine and version.
- The test schema is built by running real migrations.
- Migrations are tested for reversibility, compatibility, and duration at volume.
:::
