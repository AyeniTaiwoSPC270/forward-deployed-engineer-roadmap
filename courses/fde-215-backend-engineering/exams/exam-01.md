# FDE-215 Examination

**Two hours · closed book · 100 marks · pass 70**

Answer all four sections. Section A is on paper. Sections B–D may be answered in the answer book; code must be written by hand, and syntax that would not run scores zero for that line, not for the question.

No interpreter, no documentation, no notes. A one-page summary of status codes is printed at the back of the answer book and is the only aid permitted.

| Section | Topic | Marks | Suggested time |
|---|---|---|---|
| A | Concepts | 25 | 25 min |
| B | Trace | 25 | 30 min |
| C | Diagnose | 25 | 30 min |
| D | Build | 25 | 35 min |

:::box note "How code is marked"
Correct behaviour first, then error handling, then shape. A handler that works but leaks an internal message loses the error-handling marks for that question. A `200` where the contract says `201` loses the status mark even if everything else is right.
:::

## Section A — Concepts (25 marks)

**A1 (3).** A request `GET /tickets/7` reaches an application that declares `GET /tickets/{ticket_id}` and `GET /tickets/{ticket_id:int}`. Which handler runs, and what changes if the two declarations are swapped? One sentence each.

**A2 (3).** Why does FastAPI return `422` rather than `400` for a body that fails validation, and what does the client receive that a `400` with a string message would not give it?

**A3 (3).** `Depends` caches a dependency "per request". State precisely what is cached, what is not, and what a module-level global would change.

**A4 (3).** A service raises `HTTPException(status_code=404)` and also defines a handler for `Exception`. Explain which handler runs and why the order of registration is irrelevant.

**A5 (3).** Name the three response headers this course requires on `401`, `405` and `429` respectively, and say why each is required rather than optional.

**A6 (3).** Explain why `?page=4&per_page=20` can return a row the client has already seen, and why a keyset cursor cannot.

**A7 (3).** What is the difference between `response_model` and the actual object an endpoint returns, and which one can leak a password hash?

**A8 (4).** An endpoint writes a row and then calls a third-party API that takes two seconds. Name the two failure modes of doing both inside the request, and state the smallest change that removes each.

## Section B — Trace (25 marks)

**B1 (7).** An application registers these routes, in this order:

```
1  GET     /tickets
2  POST    /tickets
3  GET     /tickets/{ticket_id:int}
4  GET     /tickets/me
5  DELETE  /tickets/{ticket_id:int}
6  GET     /tickets/{ticket_id:int}/comments
```

For each request give the status code, the route number that handles it (or `—`), and any header the response must carry:

| | Request | Status | Route | Header |
|---|---|---|---|---|
| a | `GET /tickets/me` | | | |
| b | `DELETE /tickets/abc` | | | |
| c | `PUT /tickets/7` | | | |
| d | `GET /tickets/7/comments` | | | |
| e | `GET /tickets/` | | | |
| f | `POST /tickets/7` | | | |

**B2 (6).** Given:

```python
class TicketIn(BaseModel):
    title: str = Field(min_length=3, max_length=40)
    priority: int = Field(ge=1, le=3)
    labels: list[str] = []
    assignee: str | None = None
```

and the body

```json
{"title": "ab", "priority": 4, "lables": ["ops"], "assignee": null}
```

list every validation error: its `loc` path, its `type`, and one line on what the client should do about it. State the response status.

**B3 (7).** Given:

```python
def get_settings() -> Settings: ...
def get_pool(settings: Settings = Depends(get_settings)) -> Pool: ...
def get_repo(pool: Pool = Depends(get_pool),
             settings: Settings = Depends(get_settings)) -> Repo: ...
def get_current_user(repo: Repo = Depends(get_repo)) -> User: ...

@app.get("/me")
def me(repo: Repo = Depends(get_repo),
       user: User = Depends(get_current_user)) -> UserOut: ...
```

For one request to `GET /me`, give the order in which the dependency functions execute and how many times each executes. Then state what `get_settings` would return for the two call sites if it were *not* cached, and one consequence.

**B4 (5).** Rows, newest first, are `(id, created_at)`: `(9, 10:00)`, `(8, 10:00)`, `(7, 09:00)`, `(6, 08:00)`. `limit=2`. The cursor is the base64url of `{"i": <id>, "t": <created_at>}` for the last row returned.

Give page 1's ids, page 2's ids, page 3's ids, and the `next` value of page 3.

## Section C — Diagnose (25 marks)

For each snippet: name the defect, state the observable symptom, and write the corrected version. Do not rewrite the parts that are already right.

**C1 (6).**

```python
@app.get("/tickets/{ticket_id}")
def read_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ...

@app.get("/tickets/me")
def my_tickets(db: Session = Depends(get_db)):
    ...
```

**C2 (6).**

```python
def get_repo(db: Session = Depends(get_db)) -> Repo:
    engine = create_engine(settings.database_url, pool_size=5)
    return Repo(SessionLocal(bind=engine))

@app.get("/tickets")
def list_tickets(repo: Repo = Depends(get_repo), user: User = Depends(current_user)):
    ...
```

**C3 (7).**

```python
@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    return JSONResponse(
        status_code=200,
        content={"error": str(exc), "trace": traceback.format_exc()},
    )
```

**C4 (6).**

```python
class UserIn(BaseModel):
    email: EmailStr
    password: str

@app.post("/users")
def create_user(payload: UserIn, db: Session = Depends(get_db)):
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    return user
```

## Section D — Build (25 marks)

**D1 (10).** Write the `GET /tickets` endpoint and the schemas it needs. Requirements:

- query `limit: int`, default `20`, constrained to `1..100`;
- query `cursor: str | None`, default `None`;
- a `repo` dependency that provides `list_page(limit: int, cursor: str | None) -> tuple[list[Ticket], str | None]`;
- response `200` with `items`, `next`, `has_more` — `next` is `null` on the last page;
- one decorator line that makes the response documented and typed.

You do not need to write `list_page` or the ORM model. Marks are for the signature, the wiring, and the response model.

**D2 (9).** A service defines `AppError` (base), `NotFound(AppError)`, `RateLimited(AppError)` and `Conflict(AppError)`, each carrying a `message`. Write the exception handlers so that:

- `NotFound` → `404`, `Conflict` → `409`, `RateLimited` → `429` with `Retry-After: 1`;
- each returns `{"detail": <the exception's message>}`;
- anything else → `500` with `{"detail": "Internal Server Error"}` and no exception text.

Register them. State what you would log, and where.

**D3 (6).** Using `TestClient`, write a test that proves `POST /tickets` returns `201` with the created id, and that `GET /tickets/9999` returns `404` with a `detail` string. Use `pytest` fixtures suitable for a database that must be reset between tests, or explain in two lines why you used a dependency override instead.
