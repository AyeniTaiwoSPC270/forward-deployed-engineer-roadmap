# Databases, sessions, and transactions

> The database is the only component whose state survives a restart, so it is the only one whose correctness you cannot paper over with a retry.

## One session per request

```python
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

`pool_pre_ping=True` costs one round trip and turns "the connection died while idle" from a random `500` into a reconnect. In any deployment with a proxy or a cloud database that closes idle connections, it is not optional.

`expire_on_commit=False` keeps attributes readable after commit. Without it, touching an attribute after `commit()` triggers a fresh `SELECT` — which fails if the session is already closed, and is a classic source of `DetachedInstanceError` in response serialisation.

## Async, and when not to bother

```python
async_engine = create_async_engine(settings.database_url)
AsyncSessionLocal = async_sessionmaker(async_engine, expire_on_commit=False)

async def get_db():
    async with AsyncSessionLocal() as db:
        yield db
```

Use the async driver when the handler is `async def` and you expect many concurrent requests waiting on I/O. Do not mix: an `async` session inside a `def` handler is a bug, and a sync session inside `async def` blocks the event loop for every query.

The honest trade-off: async SQLAlchemy is more machinery, and every library in the path (driver, pool) must be async too. If your service does one query per request and the query is 2 ms, sync handlers in a thread pool are simpler and fast enough. Measure before you convert.

:::box warn "N+1, the default failure"
```python
for ticket in db.scalars(select(Ticket)).all():
    print(ticket.assignee.name)      # one query per ticket
```
101 queries where one would do. Fix with `selectinload(Ticket.assignee)` (a second query, joined in Python) or `joinedload` (one query, duplicated rows). The symptom is a page that is fast with 10 rows and unusable with 500.
:::

## Transactions: the boundary is the request

```python
@app.post("/tickets")
def create(body: TicketIn, db: DBSession):
    ticket = Ticket(**body.model_dump())
    db.add(ticket)
    db.flush()                 # assigns id, still inside the transaction
    db.add(AuditEvent(kind="ticket.created", subject_id=ticket.id))
    db.commit()                # one atomic unit
    return ticket
```

`flush` sends the `INSERT` so you get the id; `commit` makes it durable. Everything between them is atomic — either the ticket and the audit row exist, or neither does.

Rules that prevent most data bugs:

1. **One transaction per request**, committed once, at the end of the handler. Multiple commits in one handler are multiple partial states a client can observe.
2. **Never commit in a dependency teardown** unless you intend "commit even if the response failed". That is occasionally right (an audit log) and usually wrong.
3. **Catch `IntegrityError`, then roll back**, then translate. A session that raised must be rolled back before any further use, or every subsequent statement fails with `PendingRollbackError`.

```python
try:
    db.commit()
except IntegrityError:
    db.rollback()
    raise HTTPException(409, "email already registered")
```

## Constraints are the real validation

Application validation is advisory: two concurrent requests can both pass `if not exists(email)` and both insert. A `UNIQUE` constraint is the only thing that is true under concurrency.

So: validate for a good error message, constrain for correctness, and handle the constraint violation as a `409`. Both, always.

## Isolation, briefly and honestly

Default isolation (read committed in PostgreSQL) means a `SELECT` inside a transaction can see a different snapshot on the second read. Consequences you will meet:

- a list endpoint that returns 21 rows for `limit=20` because a row was inserted mid-scan;
- a balance check that passes, then the write overlaps with a transfer going the other way.

The fixes are, in order of preference: make the operation a single atomic SQL statement (`UPDATE ... WHERE balance >= amount`), use a unique constraint or a `SELECT ... FOR UPDATE` for read-modify-write, and only then raise the isolation level, which costs throughput.

## Migrations are not optional

A schema change without a migration is a change that exists on your laptop only. Alembic, one revision per change, reviewed like code:

```bash
alembic revision --autogenerate -m "add ticket.assignee_id"
alembic upgrade head
```

The rules that keep migrations deployable: additive first (add nullable column, backfill, then make it `NOT NULL` in a later deploy), never rename in place without a compatibility window, and always know how to roll back — including for data, not just schema.

:::practice "Make the N+1 visible"
Create two tables, insert 200 parent rows and 200 children, then write a loop that touches a child per parent. Time it. Add `selectinload` and time it again. Put both numbers in your notes: the second number is what you should recognise in a slow endpoint without a profiler.
:::

:::resources
WATCH | Databases, sessions, and transactions — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+databases+sessions+transactions | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- One session per request, closed in `finally`.
- One commit per request, at the end.
- `IntegrityError` → rollback → `409`.
- Every read-modify-write either uses a constraint or a row lock.
:::

:::newpage
:::
