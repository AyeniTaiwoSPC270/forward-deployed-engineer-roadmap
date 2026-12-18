# Test data: the part nobody budgets for

> Most slow test suites are slow because of data, not code. Most flaky suites are flaky for the same reason. Test data is infrastructure, and it deserves the same design as the code.

## Three kinds of data, three jobs

**Fixtures**: small, explicit, hand-written. For unit and integration tests where the point is a specific case. A dozen rows, values chosen to make the assertion readable.

**Generators**: factories and property-based strategies. For volume and variety. The values are derived, and the test asserts invariants rather than exact rows.

**Anonymised production copies**: for performance tests and demos. Large, realistic, and legally dangerous if mishandled.

Confusing the three is the root of most data problems: people use a shared 5,000-row seed for unit tests, and production copies for demos, and neither is fit for purpose.

## Fixtures that do not drift

A shared fixture file becomes an implicit contract: tests start depending on row 7 existing, and the schema of the file is a second schema to maintain.

Three rules.

**Locality**: each test creates what it uses, in the test, through a factory. If a test needs an order, it calls `make_order()`; the reader sees the dependency.

**Explicitness**: only set the fields the test cares about; everything else gets a documented default.

**No ordering assumptions**: do not rely on insertion order without an explicit `ORDER BY`. Databases are free to return rows in any order, and the test that passes today fails after an index change.

```python
def make_user(session, **kw):
    defaults = dict(email=f"u{uuid.uuid4().hex[:8]}@example.test",
                    role="member", active=True)
    defaults.update(kw)
    user = User(**defaults)
    session.add(user)
    session.flush()
    return user
```

The random email is deliberate: parallel workers will not collide on a unique constraint.

## Factories versus fixtures

A fixture library (factory_boy, Fishery, factory_bot) gives you composable builders with traits. A raw helper function gives you less magic and more clarity.

Use a factory when the object graph is deep — an order with lines, a customer, an address, a payment. Use a helper when it is one table.

The trap with factories: sequences that increment globally make tests order-dependent when run in parallel, and `post_generation` hooks can perform expensive work you did not intend. Prefer explicit values over magic defaults for anything the test asserts on.

## Anonymising production data

If you copy production data, you have a compliance problem the moment it lands. Three approaches, in increasing safety.

**Synthetic generation** from a schema and a distribution. Safe by construction; realistic only if you model the distributions and correlations well.

**Masking in place**: replace names, emails, phone numbers and free text with generated values, keep the structure and the numeric distributions. Fast, and the structure is real.

**Sampling with deletion of personal fields**: keep 1% of rows, drop or hash every column that identifies a person. Good for performance work.

What not to do: "it is only staging". Staging with production PII is production data with weaker controls, and the breach report will say so.

```python
def mask_email(email):
    local, _, domain = email.partition("@")
    return f"user{hash(local) % 10**8}@example.test"
```

Masking must be irreversible and consistent: the same input maps to the same output, so joins still work.

## Volume: the number that changes everything

Tests on 100 rows prove logic; tests on 10 million prove performance. The difference is not incremental: query plans change, memory behaviour changes, and bugs that only exist at scale appear.

Three volume tiers, each with a purpose.

**Tiny (10–100 rows)**: correctness, edge cases, every test.

**Medium (10k–100k)**: integration and migration timing. Enough to make a sequential scan slower than an index lookup.

**Large (1M+)**: performance tests, run on a schedule, not on every commit.

The medium tier is the one teams skip and the one that catches the most: it is cheap enough to run in CI and large enough that the database behaves like a database.

## Determinism

Random data is a source of flakes. Seeded random data is reproducible and still varied.

```python
import random
rng = random.Random(1234)
rows = [{"amount": rng.randint(1, 10_000)} for _ in range(1000)]
```

Three determinism rules.

**Seed everything**, and print the seed on failure.

**Freeze time.** Inject a clock; do not call `now()` in code under test. A test that fails at midnight is a calendar bug in the test.

**Avoid depending on generated IDs.** Assert on business keys or on returned values, not on an auto-increment that depends on insertion order across parallel workers.

## Cleaning up

Tests that leak data fail later, in another test, on another machine.

**Transaction rollback** per test is the default and the fastest.

**Truncate** between tests when the code commits.

**Unique namespaces** per worker: a schema per worker, or a tenant id prefix, so parallel workers cannot see each other.

**Explicit teardown for external resources**: buckets, queues, temporary files. A leaked S3 bucket eventually fills a quota and breaks an unrelated pipeline.

## Data in CI

The practical setup for a small team:

- Migrations build the schema from empty on every run.
- Factories create per-test data.
- One medium-volume fixture (10k rows) generated by a seedable script, cached by hash.
- One large dataset in a dedicated performance environment, refreshed weekly.
- No production data anywhere near CI.

That is a day of setup and it removes the two most common causes of slow, flaky suites.

:::practice "Fix a data layer"
1. Find a shared seed file in a project you have. List the tests that depend on it.
2. Replace one of them with a factory call. Note what the test now says explicitly.
3. Add a seeded random generator for a test that needs variety.
4. Freeze the clock in a test that uses the current date and remove any sleep.
5. Generate a 10k-row dataset from a script with a fixed seed; time the migration against it.
6. Check for leaked rows after the suite: count rows before and after.
:::

:::resources
WATCH | Test data: the part nobody budgets for — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+test+data+part+nobody+budgets | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Tests create their own data through factories, with explicit values for assertions.
- Time and randomness are injected and seeded.
- Volume tiers are deliberate: tiny for logic, medium for CI, large for scheduled performance.
:::
