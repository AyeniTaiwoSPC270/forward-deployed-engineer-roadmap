# Testing a service that has state

> Unit tests prove functions. A backend needs proof about the pipeline: the status code, the body, the side effect, in that order.

## The test client

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_ticket():
    r = client.post("/tickets", json={"title": "Printer on fire"})
    assert r.status_code == 201
    assert r.json()["title"] == "Printer on fire"
```

`TestClient` runs the real ASGI app in-process: routing, validation, dependencies, serialisation, exception handlers. No network, no port, millisecond speed. A test that skips it and calls the handler function directly tests almost nothing.

## A database per test

```python
@pytest.fixture
def db(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path/'t.db'}")
    Base.metadata.create_all(engine)
    Session = sessionmaker(engine)
    yield Session

@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: (s := db()) and s
    yield TestClient(app)
    app.dependency_overrides.clear()
```

Two rules: **fresh schema per test** (or a transaction rolled back after each), and **overrides cleared in teardown**. Shared state between tests produces order-dependent failures, and order-dependent failures get skipped, and skipped tests are how regressions ship.

:::box warn "`sqlite` is not your production database"
SQLite has no real `NUMERIC`, weak typing, no concurrent writers, and different `NULL` ordering. It is excellent for speed and for testing your *code*; it cannot prove your *queries*. Run the migration and the integration tests against the real engine in CI.
:::

## What to assert

Order matters, because it tells you where the bug is:

1. **status** — the contract's most important line.
2. **body shape** — keys, and absence of keys (that `password_hash` is not there is a test).
3. **values** — the actual data, including types (`1` vs `"1"`).
4. **headers** — `Location` on `201`, `Allow` on `405`, `Retry-After` on `429`, `WWW-Authenticate` on `401`.
5. **side effects** — the row exists, the audit event was written, the email was queued (with a fake sender).

```python
def test_duplicate_email_is_409(client):
    client.post("/users", json={"email": "a@b.c"})
    r = client.post("/users", json={"email": "a@b.c"})
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "email_taken"
```

Note that the test asserts the `code`, not the message. Messages are for humans; codes are the contract.

## The cases people skip

- **Empty list** returns `200` with `[]`, not `404`.
- **Wrong method** returns `405` with `Allow`.
- **Unknown id** returns `404`, and *someone else's id* returns the same `404`.
- **Malformed JSON** returns `400`, not `500`.
- **Missing header** returns `401` with `WWW-Authenticate`.
- **A body 1 byte over the limit** returns `413`, not a timeout.
- **The second page** of a cursor returns different rows than the first — the test that catches an off-by-one in the keyset.

## Property and contract tests

Two cheap techniques with high yield:

**Round-trip:** for every endpoint that writes, write then read and assert equality on the fields you sent. Catches serialisation bugs, `None` coercion, timezone loss.

**Schema lock:** snapshot `/openapi.json` in the repo and fail the build when it changes. Any change to your contract then requires a deliberate commit — which is exactly the review you want before breaking a client.

```python
def test_openapi_is_stable(client, snapshot):
    assert client.get("/openapi.json").json() == snapshot
```

## Load, once, before you ship

You do not need a load-testing programme. You need one number: requests per second at p95 under your expected concurrency, and the first endpoint that degrades. `hey`, `k6` or `locust`, ten minutes, recorded in the README.

The failure people discover too late is not throughput, it is **connection pool exhaustion**: 40 workers × default pool of 5 = 200 connections against a database that allows 100. The symptom is timeouts under load with an idle CPU.

:::practice "Write the tests you would want at 3 a.m."
Take your service and write five tests, in this order: duplicate create → `409`; another user's resource → `404`; expired token → `401` with the header; second cursor page → no overlap; malformed JSON → `400`. Run them. Every failure is a bug you would have shipped.
:::

:::resources
WATCH | Testing a service that has state — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+testing+service+has+state | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Tests go through `TestClient`, not the handler function.
- Every test gets a clean database; overrides are cleared.
- At least one test asserts a field is **absent** (no secret leak).
- `/openapi.json` is snapshotted so contract changes are deliberate.
:::

:::newpage
:::
