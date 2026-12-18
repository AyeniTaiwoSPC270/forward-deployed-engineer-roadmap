# FDE-215 Model Answers

**Marker's copy · 100 marks · pass 70**

Marks are shown per part. Where a candidate gives a correct answer in different words, award the marks; where a candidate gives the right conclusion with a wrong reason, award half and note it.

## Section A — Concepts (25)

**A1 (3).** `GET /tickets/{ticket_id}` — the untyped parameter — handles it (1). It is registered first, and `{ticket_id}` accepts any non-empty segment, so `me` is captured as the string `"me"` (1). Swapping the declarations gives `my_tickets` the request; the typed route never sees it (1).

*Common wrong answer:* "the more specific route wins". FastAPI matches in registration order; specificity is a convention you impose by ordering, not a rule the router applies.

**A2 (3).** `422 Unprocessable Content` means the request was understood and well-formed but semantically invalid — the right category for schema failures (1). The client receives a list of errors with `loc`, `type` and `msg`, so a form can mark individual fields and a test can assert on a stable code rather than on prose (2).

**A3 (3).** Cached: the *result* of each dependency callable for the duration of one request, keyed by the callable and its parameters, and shared by every dependent that asks for it (1). Not cached: across requests, and not across different parameterisations of the same callable (1). A module-level global would be built once at import and shared by every request — one connection for all traffic, no isolation, awkward to override in tests (1).

**A4 (3).** The `HTTPException` handler runs (1). Starlette's `ExceptionMiddleware` resolves `HTTPException` before the `ServerErrorMiddleware` that owns the `Exception` handler, so the catch-all never sees it (2). Registration order is irrelevant because dispatch is by exception type, not by declaration order.

**A5 (3).** `401` → `WWW-Authenticate`; `405` → `Allow`; `429` → `Retry-After` (1 each). The first two are protocol requirements: without them the response is not a valid `401`/`405`. `Retry-After` is not mandated by the HTTP specification, but without it a client has no basis for backing off and will hammer you; this course requires it.

**A6 (3).** Offset selects by *position*; an insert or delete before the current page shifts every later row, so page 4 re-serves a row from page 3 or skips one (2). A keyset cursor selects by *value* (`created_at`, `id`), which does not move when unrelated rows are added (1).

**A7 (3).** `response_model` is the declared output contract: it filters, validates, serialises and documents the response (2). Returning an ORM object without one serialises every column, so a `password_hash` or an internal note ships to the client (1).

**A8 (4).** Failure modes: the write has committed but the API call fails, leaving state that disagrees with the third party (1); and the request holds a worker and a database connection for two seconds, so latency and connection use scale with a dependency you do not control (1). Smallest fixes: commit an outbox row and let a worker make the call, retrying on failure (1); move the call off the request path into that same worker or a background task (1).

## Section B — Trace (25)

**B1 (7).** One mark per row, plus one for `Allow` being sorted:

| | Request | Status | Route | Header |
|---|---|---|---|---|
| a | `GET /tickets/me` | 200 | 4 | — |
| b | `DELETE /tickets/abc` | 404 | — | — |
| c | `PUT /tickets/7` | 405 | — | `Allow: DELETE, GET` |
| d | `GET /tickets/7/comments` | 200 | 6 | — |
| e | `GET /tickets/` | 307 | 1 (after redirect) | `Location: /tickets` |
| f | `POST /tickets/7` | 405 | — | `Allow: DELETE, GET` |

Row (a) is the trap: route 3 is registered before route 4 but its `int` converter rejects `"me"`, so the request falls through to route 4. Row (b) is a `404`, not a `422`: no route's path matches, so validation is never reached. Row (e) relies on Starlette's `redirect_slashes`, which answers the missing-slash form with a `307` before routing.

**B2 (6).** Status `422` (1).

| `loc` | `type` | What the client does |
|---|---|---|
| `["body", "title"]` | `string_too_short` | make the title at least 3 characters |
| `["body", "priority"]` | `less_than_equal` | choose 1, 2 or 3 |
| `["body", "lables"]` | `extra_forbidden` | rename the field to `labels` |

Two marks for the paths and types, one for the action column. `labels` is not reported as missing: it has a default. `assignee: null` is valid because the annotation is optional.

**B3 (7).** Execution order: `get_settings` → `get_pool` → `get_repo` → `get_current_user` → `me` (3). The second `Depends(get_repo)` and the `Depends(get_settings)` inside `get_repo` are cache hits and do not execute (2). Counts: `get_settings` once, `get_pool` once, `get_repo` once, `get_current_user` once (1). Without caching, `get_settings` would run twice and produce two `Settings` objects — two sources of truth for the same configuration, and any secret or connection string read twice (1).

**B4 (5).** Page 1: `[9, 8]` (1). Page 2: `[7, 6]` (1). Page 3: `[]` with `has_more: false` (1). `next` on page 3 is `null` (1). One mark for the tie: ids 9 and 8 share `10:00`, so descending `id` decides, and the cursor carries both fields (1).

## Section C — Diagnose (25)

**C1 (6).** Defect: `{ticket_id}` is declared before `/tickets/me`, so `GET /tickets/me` is captured as a ticket id and fails `int` conversion (2). Symptom: `422` with `int_parsing` on `ticket_id`; `/tickets/me` is unreachable (1).

```python
@app.get("/tickets/me")
def my_tickets(db: Session = Depends(get_db)):
    ...

@app.get("/tickets/{ticket_id}")
def read_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ...
```

Static paths before parameterised ones (3). A converter (`{ticket_id:int}`) would not fix this on its own — it would only turn the `422` into a `404` by falling through to no route.

**C2 (6).** Defect: `create_engine` runs inside the dependency, so every request builds a new engine and a new pool, and none is disposed (3). Symptom: connection count climbs with traffic; the database refuses connections after a few hundred requests; latency rises as pools are built and discarded (1). Fix (2):

```python
engine = create_engine(settings.database_url, pool_size=5, pool_pre_ping=True)

def get_db():
    with Session(engine) as session:
        yield session

def get_repo(db: Session = Depends(get_db)) -> Repo:
    return Repo(db)
```

One engine at import or, better, in a `lifespan` handler with `engine.dispose()` on shutdown; the session is per request and closed by `yield`. Since `get_db` is cached, both dependencies share the session.

**C3 (7).** Three defects: `status_code=200` (2), `str(exc)` in the body (2), `traceback.format_exc()` in the body (2). Symptom: clients and monitors see success for failures, and internals — SQL, hostnames, file paths, sometimes credentials — are returned to anyone who can provoke an error. Fix (1):

```python
@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    error_id = uuid4().hex
    logger.exception("unhandled error id=%s path=%s", error_id, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error", "error_id": error_id},
    )
```

The traceback goes to the log with the id; the client gets the id and nothing else. Note that this handler does not intercept `HTTPException` — a `404` still returns `404`, which is one reason the question is not about "all errors".

**C4 (6).** Three defects, two marks each: no `response_model`, so the ORM object is serialised whole and `password_hash` ships (2); `200` instead of `201` (2); no `db.refresh(user)`, so server-generated fields (`id`, `created_at`) may be missing or stale in the response (2).

```python
class UserOut(BaseModel):
    id: int
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)

@app.post("/users", response_model=UserOut, status_code=201)
def create_user(payload: UserIn, db: Session = Depends(get_db)):
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
```

## Section D — Build (25)

**D1 (10).** Signature and constraints 4, wiring 3, response model 3.

```python
class TicketOut(BaseModel):
    id: int
    title: str
    status: str
    model_config = ConfigDict(from_attributes=True)

class TicketPage(BaseModel):
    items: list[TicketOut]
    next: str | None
    has_more: bool

@app.get("/tickets", response_model=TicketPage)
def list_tickets(
    limit: int = Query(20, ge=1, le=100),
    cursor: str | None = None,
    repo: Repo = Depends(get_repo),
) -> TicketPage:
    items, nxt = repo.list_page(limit=limit, cursor=cursor)
    return TicketPage(items=items, next=nxt, has_more=nxt is not None)
```

Deductions: `limit` unconstrained or defaulting outside `1..100` (−2); `cursor: str = None` with no default of `None` on a non-optional type (−1); response model missing, so the page shape is undocumented and unfiltered (−2); `has_more` computed as `len(items) == limit` (−1); returning a bare dict with no `response_model` while claiming the model is applied (−1).

**D2 (9).** One mark per correct handler body, two for the `Retry-After`, two for the generic `500` not leaking, one for registration.

```python
@app.exception_handler(NotFound)
async def not_found(request: Request, exc: NotFound):
    return JSONResponse(status_code=404, content={"detail": exc.message})

@app.exception_handler(Conflict)
async def conflict(request: Request, exc: Conflict):
    return JSONResponse(status_code=409, content={"detail": exc.message})

@app.exception_handler(RateLimited)
async def rate_limited(request: Request, exc: RateLimited):
    return JSONResponse(
        status_code=429,
        content={"detail": exc.message},
        headers={"Retry-After": "1"},
    )

@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    logger.exception("unhandled error on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
```

Registration via `@app.exception_handler(...)` is sufficient; no explicit ordering is needed because dispatch is by type. Log the traceback with `logger.exception` inside the catch-all, at `ERROR`, including method and path — never in the response. A candidate who returns `{"detail": str(exc)}` from the generic handler loses the two leak marks even if the status is right.

**D3 (6).** Two assertions 2, fixture 2, isolation explanation 2.

```python
def test_create_and_miss(client):
    created = client.post("/tickets", json={"title": "Printer on fire", "priority": 3})
    assert created.status_code == 201
    assert isinstance(created.json()["id"], int)

    missing = client.get("/tickets/9999")
    assert missing.status_code == 404
    assert isinstance(missing.json()["detail"], str)
```

```python
@pytest.fixture
def client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

The `db_session` fixture opens a transaction per test and rolls it back, so tests do not depend on each other's rows. A dependency override is the right tool here: it replaces the real session with a test session without touching production wiring, and `clear()` in teardown prevents leakage into the next test. Accept a file-based SQLite database recreated per test as an equivalent answer, provided isolation is stated.

## Mark bands

| Band | Marks | What it means |
|---|---|---|
| Distinction | 85–100 | Correct traces, all error paths, no leaked internals, code you would merge |
| Merit | 70–84 | Correct behaviour with one weak area — usually headers or the response model |
| Refer | 55–69 | Works on the happy path; error handling thin or leaking |
| Fail | 0–54 | Routing or dependency model misunderstood; code would not run |
