# Dependencies, caching, and overrides

> A dependency is a function that must run before the handler, and whose result is injected. It sounds like a convenience. It is actually where authentication, database sessions and feature flags live.

## The shape

```python
from typing import Annotated
from fastapi import Depends

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

DBSession = Annotated[Session, Depends(get_db)]

@app.get("/tickets")
def list_tickets(db: DBSession):
    return db.scalars(select(Ticket)).all()
```

Everything before `yield` runs before the handler. Everything after runs *after the response*, even when the handler raised — which is why cleanup goes in `finally`. That ordering is the whole value: a session that closes on exceptions cannot leak connections under load.

:::box warn "`yield` dependencies and background tasks"
Teardown runs after the response is sent. If a background task needs the session, it needs its own. A closed session in a background task produces `Session is closed` in a log nobody reads, hours later.
:::

## Caching is per-request, by default

```python
def current_user(token: str = Depends(oauth2_scheme)) -> User:
    return verify(token)          # one decode + one DB read

@app.get("/inbox")
def inbox(user: User = Depends(current_user), db: DBSession = ...): ...

@app.get("/inbox/unread")
def unread(user: User = Depends(current_user)):
    ...
```

`current_user` appears twice here, but each request only needs it once, and FastAPI caches the result **within a request**: same dependency, same request → the function runs once. Different request → runs again.

This is the behaviour you want, and it is also the behaviour that hides bugs:

- A dependency with a side effect (an audit row, a counter) runs once per request, not once per use. Good — but if you wrote two different dependency functions that both write an audit row, you now have two rows.
- `use_cache=False` exists for the rare case where you *want* a second execution. Reaching for it is usually a sign that the dependency is doing work, not loading data.

:::box note "A request-scoped cache is not a cache"
The cache lasts one request. Nothing survives to the next. If you need cross-request caching, that is Redis (or a key with a TTL) and it is a different problem with different failure modes — a stale cache is an outage that looks like a data bug.
:::

## Dependencies are a graph, and cycles are fatal

```python
def a(x: Annotated[str, Depends(b)]): ...
def b(y: Annotated[str, Depends(a)]): ...
```

FastAPI resolves the graph depth-first and records each node once. A cycle is not detected at import time in every case; you get a recursion error at startup or, worse, a stack overflow on the first request. Draw the graph when it exceeds three nodes. If you cannot draw it, the design is too clever.

Resolution order is: dependencies first, in declaration order, de-duplicated. A test can observe this — the labs do.

## Overrides are the testing seam

```python
def get_settings() -> Settings:
    return Settings()

app.dependency_overrides[get_settings] = lambda: Settings(database_url="sqlite://", jwt_secret="test")
```

`dependency_overrides` replaces the callable **by identity** for the whole app. That means:

- your test hits the real routes, real validation, real serialisation;
- only the seam you named is fake;
- and you must clear overrides afterwards, or the next test inherits the fake.

```python
@pytest.fixture(autouse=True)
def clean_overrides():
    yield
    app.dependency_overrides.clear()
```

An `autouse` fixture that clears overrides is not optional. A leaked override produces a test that passes alone and fails in the suite, which is the most expensive kind of flaky.

:::box warn "Override the seam, not the endpoint"
If your test overrides the handler, it tests nothing. Override the database, the clock, the payment client, the email sender. The rule: fake at the edge of your process, keep everything inside it real.
:::

## A clock you can control

```python
def now() -> datetime:
    return datetime.now(timezone.utc)

def expire_soon(clock: Annotated[Callable[[], datetime], Depends(lambda: now)]):
    ...
```

Every rule that says "within 24 hours" is untestable without a clock seam, and untested time logic is wrong. One `now` dependency, overridden in tests, removes the whole class of bug. Never call `datetime.now()` inside a handler that has a business rule about time.

## Auth as a dependency, not as middleware

```python
def require_scopes(*needed: str):
    def checker(user: User = Depends(current_user)) -> User:
        missing = set(needed) - set(user.scopes)
        if missing:
            raise HTTPException(403, f"missing scope: {sorted(missing)}")
        return user
    return checker

@app.delete("/tickets/{id}")
def delete(id: int, user: User = Depends(require_scopes("tickets:write"))): ...
```

This is a **dependency factory**: it closes over the scopes and returns a dependency. Endpoints declare what they need; the check cannot be forgotten because the parameter is what provides the user object. That is the design principle worth stealing — make the safe thing the only thing that type-checks.

:::practice "Trace one request"
Add three dependencies to a route: `get_db`, `current_user`, `require_scopes("x")`, with `current_user` also depending on `get_db`. Print a line from each. Send one request and one failing request. Draw the order and the teardown order, then verify against the output.
:::

:::resources
WATCH | Dependencies, caching, and overrides — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+dependencies+caching+overrides | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- My `yield` dependencies clean up in `finally`.
- I know the cache is per-request and can say what that breaks.
- Tests clear `dependency_overrides` automatically.
- No handler calls `datetime.now()` when a business rule depends on time.
:::

:::newpage
:::
