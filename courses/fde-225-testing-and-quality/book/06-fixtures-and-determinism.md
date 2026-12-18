# Fixtures, time, and randomness

> A test that depends on the clock is a test that will fail at 23:59 on the last day of the month, in a timezone you have never visited.

The most common cause of a suite that "sometimes fails" is not a race condition in production code. It is a test that reads the real world: the clock, a random number, an auto-increment id, a network call, a file in `/tmp` left by another test, or the current locale. Determinism is not a nice property; it is the precondition for a test meaning anything, because a test that can change its mind for reasons outside the code under test cannot distinguish a bug from a Tuesday.

## Fixtures are setup with a name

pytest fixtures replace `setUp` methods and, unlike them, compose:

```python
import pytest

@pytest.fixture
def order():
    return Order(id="o-1", items=[Item("A-1", 2, 500)], currency="USD")

def test_total(order):
    assert order.total_cents == 1000
```

A test names what it needs; pytest builds it. Three properties matter:

**Scope.** Default is function: a new instance per test. `scope="module"` or `scope="session"` shares one instance and is faster, but only safe if the fixture is immutable. A mutable session fixture shared across tests is how order-dependent failures are born.

**Teardown.** Use `yield` and clean up after it. A fixture that leaves a temp file or a started server behind contaminates the next test:

```python
@pytest.fixture
def db(tmp_path):
    conn = sqlite3.connect(tmp_path / "test.db")
    yield conn
    conn.close()
```

**Explicitness.** Never put state in a global that fixtures mutate; a test that depends on a previous test having run is not a test, it is a sequence.

:::box warning "Autouse fixtures"

`@pytest.fixture(autouse=True)` runs for every test in the file whether or not it asked. It is occasionally right (resetting a global, seeding a random generator). Usually it hides setup, and when it breaks, every test in the file fails with a message about something none of them mention.

:::

## Factories beat fixtures for data

A fixture gives you one example. A factory gives you any example, with overrides, and keeps the defaults valid:

```python
def make_order(**overrides):
    data = {"id": "o-1", "items": [{"sku": "A-1", "qty": 1, "unit_cents": 500}],
            "currency": "USD", "status": "draft"}
    data.update(overrides)
    return Order(**data)

def test_rejects_zero_quantity():
    order = make_order(items=[{"sku": "A-1", "qty": 0, "unit_cents": 500}])
    ...
```

The test now states exactly the one thing that differs from a valid order. Compare with a fixture per variation — `zero_qty_order`, `bad_currency_order`, `empty_order` — which multiplies setup and drifts.

## Time

Never call `datetime.now()` inside logic you intend to test. Take the time as a parameter, or inject a clock:

```python
def is_expired(token, now: datetime) -> bool:
    return now > token.expires_at
```

If the signature cannot change, freeze time in the test. `freezegun` is the common tool; the standard library alternative is to inject a `clock` callable defaulting to `datetime.now`.

Three time traps worth naming:

- **Timezone.** `datetime.now()` is naive local time. On a CI box in UTC and a laptop in UTC+2, tests that pass locally fail in CI. Use timezone-aware UTC everywhere and convert only at the edge.
- **Date arithmetic.** `now + timedelta(days=30)` is not "one month". A billing period across February is 28 days. If the product says "a month", the test must say which month.
- **Midnight and DST.** A daily job at 02:30 does not run on the spring-forward day in some zones. If you test scheduling, test that day.

## Randomness

A test that uses random data must control the seed, or it is testing a different input every run:

```python
import random
rng = random.Random(1234)
```

Better: do not use random data in assertions at all. Use random data for *inputs* in property tests, where the framework shrinks a failure to a minimal example — that is the subject of Chapter 8's cousin, Hypothesis. For ordinary example tests, literal inputs are clearer.

## Filesystem, network, and environment

- **Filesystem.** Always `tmp_path`, never a relative path, never `/tmp/fixed-name`. Two test runs in parallel will collide.
- **Network.** No test in the fast layer may touch it. The integration layer may, against a local server or a recorded fixture, never against a live third party.
- **Environment.** `monkeypatch.setenv` and restore. A test that depends on `TZ`, `LANG`, or `HOME` being set a particular way fails on the next machine.
- **Ids.** Do not assert `id == 1`. Auto-increment counters depend on what ran before. Assert that an id is present, or that two ids differ.

:::practice "Find the non-determinism"

Take a suite that has ever failed "randomly". Grep for `now(`, `today(`, `random`, `uuid`, `time.time`, `os.environ`, and `open(`. Each hit is a candidate. Rank them by how often the code path runs. Fix the top one by injecting the value, and run the suite a hundred times in a loop to see whether the flake disappears.

:::

## Order independence

pytest-randomly reorders tests each run for a reason: a suite that only passes in file order has hidden coupling. Run your suite with `-p randomly` once a week. The first failure will show you a global that a previous test left behind.

:::checklist
- Does any test call `datetime.now()`, `time.time()`, `random`, or `uuid4` directly?
- Is every temporary file under `tmp_path`, and every fixture cleaned up with `yield`?
- Does the suite pass when run in reverse order (`-p no:randomly --reverse` via a plugin, or by running files individually)?
- Do any assertions depend on an auto-increment id being a specific number?
:::

:::resources
WATCH | "Flaky tests" — how to find and fix them | https://www.youtube.com/results?search_query=flaky+tests+how+to+fix | 30 minutes; the case studies are the value
READ | pytest docs, "Fixtures" | https://docs.pytest.org/en/stable/how-to/fixtures.html | read scope and `yield` carefully
READ | freezegun README | https://github.com/spulec/freezegun | five-minute read; note the limits with C extensions
:::
