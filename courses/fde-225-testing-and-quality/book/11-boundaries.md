# Testing across boundaries

> Every boundary you test for real is a boundary that cannot lie to you.

The fast layer is where logic lives. The boundaries are where logic meets the world: a database, an HTTP API, a browser, a queue, a filesystem. Bugs concentrate at boundaries because each side has its own idea of the contract — types, nullability, encoding, time, error shape. Unit tests with doubles cannot see a disagreement between two real systems, because the doubles encode your belief about both.

This chapter is about testing each boundary with just enough reality.

## Databases

Three levels, each earning its place:

**Repository tests against a real database, same engine as production.** SQLite is not Postgres: different types, different locking, different `NULL` ordering. If production is Postgres, test against Postgres, in a container, per test session. If you must use SQLite for speed, keep a smaller Postgres suite for the queries that use engine-specific behaviour.

**Migrations tested forward.** A migration that works on an empty database often fails on a database with data. Test: create schema at version N-1, insert representative rows, migrate to N, assert the rows survived and the new constraint holds. This is the single highest-value database test and almost nobody writes it.

**Transaction rollback per test.** Wrap each test in a transaction and roll it back, so tests do not depend on order and the database is clean without truncating tables. Faster and safer than `DELETE FROM` between tests.

```python
@pytest.fixture
def db(engine):
    conn = engine.connect()
    tx = conn.begin()
    yield conn
    tx.rollback()
    conn.close()
```

Test the unhappy path too: unique violation, foreign key violation, and a concurrent update. Those are the constraints that protect the data, and a suite that never violates them has not tested them.

## HTTP and third parties

Never call a live third party in a test. Never mock the vendor SDK either — Chapter 5. Wrap the vendor, and test at the HTTP boundary with recorded exchanges:

**Record once, replay always.** `vcrpy` (Python) or `polly.js` records a real interaction into a cassette and replays it. The test is fast, deterministic, and exercises your real HTTP client, serialisation, and error handling. Refresh cassettes deliberately, in a commit, so the diff shows what changed upstream.

**Assert on the request, not just the response.** Half of integration bugs are malformed requests: a missing header, a body that is a string instead of an object, the wrong content type. A cassette matches on method and URI by default; add body matching when the body is the contract.

**Test the failure modes by hand.** Timeout, 429 with `Retry-After`, 500, a truncated JSON body, a TLS error. These are the paths that page someone at 3 a.m., and they are the ones your happy-path cassette never covers.

:::box warning "Cassettes rot"

A recorded cassette encodes what the vendor said in March. By September the vendor has added a required field, and your tests still pass against the old recording. Treat cassettes like fixtures with a date: refresh them on a schedule, and keep one nightly job that hits the real sandbox to detect drift.

:::

## Browsers

Browser tests are the most expensive and the least specific. Use them for what only a browser can prove: the page renders, the form submits, the redirect lands, the download starts.

- **Smoke, not regression.** Five to fifteen tests over the journeys that matter. Not every button.
- **Selectors by role and label**, as in the accessibility course: `get_by_role("button", name="Pay")`. They survive restyling and they double as an accessibility check.
- **Deterministic waits.** `expect(locator).to_be_visible()` retries until timeout; `sleep(1)` does not. Never assert on a spinner disappearing by waiting a fixed time.
- **Traces on failure.** Playwright's trace viewer gives a timeline, DOM snapshots, and network log. Turn it on for the first retry and attach it as an artifact.

## Queues and background jobs

A job that runs "eventually" is untestable unless you can run it now. Two patterns:

**Synchronous mode.** The queue interface has an in-process implementation that executes the handler immediately. Tests use it; production uses the real broker. Same handler code, different transport.

**Drain in the test.** Publish, then call `queue.drain()` which processes until empty with a bounded timeout. Assert on the resulting database state, not on "the job was enqueued".

Test idempotency explicitly: deliver the same message twice, assert one effect. That is the failure mode every queue has and every test suite forgets.

:::practice "One boundary, three tests"

Pick one boundary in your project. Write: (1) a happy-path test against the real thing or a faithful fake, (2) a constraint-violation test — duplicate key, 429, missing field, (3) an idempotency or retry test. Those three catch most boundary bugs and take an hour.

:::

:::checklist
- Does the database test suite use the same engine as production for engine-specific queries?
- Is there a migration test that runs against data, not an empty schema?
- Do HTTP tests assert the request body as well as the response?
- Is there a test that delivers the same queue message twice?
:::

:::resources
WATCH | "Testing with real dependencies" — containers and test isolation | https://www.youtube.com/results?search_query=testcontainers+python+pytest+integration+tests | 30 minutes; note the startup cost discussion
READ | Playwright Python docs, "Best practices" | https://playwright.dev/python/docs/best-practices | the locator section is the part that matters
READ | vcrpy documentation | https://vcrpy.readthedocs.io/ | `record_mode` and `match_on` are the two settings to understand
:::
