# 16 · Tests that stay fast, and stay trusted

> A test suite nobody trusts is worse than no suite, because it teaches the team to ignore red.

## The pyramid, without the drawing

Three layers, each with a job:

| Layer | Runs against | Speed | Job |
|---|---|---|---|
| unit | in memory, no IO | milliseconds | logic, edge cases, arithmetic |
| integration | real database, real container | seconds | the wiring, the queries, the migrations |
| end-to-end | the deployed service | tens of seconds | the promise the user was given |

The proportions matter less than the roles. A suite of 900 unit tests and no integration test is a suite that never touches a SQL query. A suite of 40 end-to-end tests is a suite that fails for reasons unrelated to the code.

## Containerised tests, done cheaply

Run the database in a container for the test run, throw it away afterwards, and give each test run its own instance on a random port — so two runs in parallel do not collide.

```yaml
services:
  postgres:
    image: postgres:16
    env:
      POSTGRES_PASSWORD: test
    ports: ["5432:5432"]
    options: >-
      --health-cmd pg_isready --health-interval 2s --health-timeout 2s --health-retries 15
```

For Python, `testcontainers` does the same in code and is less error-prone when a developer runs the suite locally:

```python
from testcontainers.postgres import PostgresContainer

def test_summary_counts(app):
    with PostgresContainer("postgres:16") as db:
        app.configure(db.get_connection_url())
        assert app.summary()["rows"] == 0
```

Cost: about three seconds per container start. Benefit: the tests exercise the real engine, not a mock of it.

## What to mock, and what never to

**Mock:** third-party HTTP APIs, time, randomness, email and SMS senders, payment providers.

**Never mock:** your own database (use a real one), your own HTTP layer (use the real client against a test server), or the thing you are trying to test.

A test that mocks the query it is verifying proves that the mock works. This is the most common reason a green suite ships a broken feature.

## Flakiness, and the only treatment

A flaky test is a test that fails sometimes without a code change. The treatment is not a retry, it is a diagnosis:

1. **Find the shared resource.** A port, a database, a temp directory, a clock, a global.
2. **Make it exclusive or random.** Random ports, per-test schemas, `tmp_path`, injected clocks.
3. **Quarantine what you cannot fix today**, with a ticket, and keep the count visible on a dashboard.

Retries hide the bug and teach the team that red is negotiable. One retry on an end-to-end test in a network-dependent environment is defensible; retries everywhere is a decision not to know.

The metric: **flaky tests as a fraction of the suite.** Under 1% is healthy; over 5% means people rerun instead of reading.

## The tests that pay for themselves first

If you can only write five tests, write these:

1. **The main path works**: a real request creates the expected state.
2. **The money path is correct**: totals, tax, rounding, currency. An off-by-one here is a bug a client remembers.
3. **A deleted record cannot be served**: the 404 you promised.
4. **Unauthorised access is refused**: the check that a stranger cannot read someone's row.
5. **A migration runs from an empty database and from the previous release's schema.**

The fifth is the one nobody writes and everybody needs. Migrations are where "works in staging" breaks in production, because staging was already migrated.

## Test data you can reason about

- **Factories, not fixtures**, for unit and integration tests: one call creates what the test needs, with only the relevant fields specified.
- **A seed script** for a demo environment that is realistic but not real: no client data ever.
- **No shared fixtures across test files.** A shared fixture is a coupling waiting to become a flake.

## Coverage, used honestly

Coverage tells you what code was executed, not whether the assertions are any good. Use it for two things:

- **A floor** so it cannot drop silently: fail under, say, 70%, not at 95%.
- **A map of gaps**: the uncovered branch in the error handler is worth reading.

Do not put a coverage badge in the README and call it quality. A client engineer reading a 97% badge and then a broken edge case learns to distrust both.

## The pipeline shape

```yaml
  unit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker run --rm -v "$PWD:/app" -w /app python:3.12-slim \
               sh -c "pip install -q -r requirements-dev.txt && pytest -q -m unit"
  integration:
    runs-on: ubuntu-latest
    services:
      postgres: { image: postgres:16, ports: ["5432:5432"], env: { POSTGRES_PASSWORD: test } }
    steps:
      - uses: actions/checkout@v4
      - run: pytest -q -m integration
```

Marks (`-m unit`, `-m integration`) let the same suite run in two shapes: fast feedback on a PR, complete run before a release. That is how you keep both speed and coverage without duplicating tests.

:::resources
WATCH | Unit vs integration vs end to end tests | https://www.youtube.com/results?search_query=unit+vs+integration+vs+e2e+tests+explained | 20 min; the roles, and where teams go wrong
WATCH | Testcontainers tutorial | https://www.youtube.com/results?search_query=testcontainers+docker+integration+testing+tutorial | 25 min; real dependencies in tests
READ | Integration tests with services | https://docs.github.com/en/actions/using-containerized-services | the service container pattern
:::

:::practice "Five tests and a flake"
1. Write the five tests above for a small service you own.
2. Introduce a shared port in two tests, run them in parallel, and observe the flake.
3. Fix it with a random port, then record the suite's duration before and after adding the integration layer.
:::

:::checklist
- My integration tests use a real database in a container.
- I never mock the thing under test.
- I know my flaky-test fraction, and it is small.
- A migration test runs from both an empty database and the previous schema.
:::
