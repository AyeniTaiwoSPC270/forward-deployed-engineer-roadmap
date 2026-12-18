# Routing, parameters, and precedence

> The router is the first thing that can be wrong, and its mistakes are quiet: a request lands on the wrong handler and the answer looks plausible.

## A route is a pattern, in order

FastAPI matches routes in **registration order**, and the first pattern that matches wins. Not the most specific — the first.

```python
@app.get("/tickets/me")          # registered first
def my_tickets(): ...

@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str): ...
```

Swap those two and `GET /tickets/me` hits `get_ticket` with `ticket_id="me"`. With `ticket_id: int` you would get a `422` on a path that exists — a confusing error that costs an hour to diagnose, every time.

:::box warn "Static before dynamic"
Register literal paths before parameterised ones. If you cannot control order (routers from plugins), make the parameter type strict so a literal can never be coerced into it.
:::

## 404 and 405 are different promises

| Situation | Status | Meaning |
|---|---|---|
| no pattern matches the path | `404` | this resource does not exist |
| pattern matches, method is not allowed | `405` | it exists; you used the wrong verb |
| matched, but the id is unknown | `404` | this *specific* resource does not exist |
| matched, but it belongs to someone else | `404` | deliberately indistinguishable from the previous row |

`405` must include an `Allow` header listing the methods that do work. It is the one place where telling the client more is strictly better.

The last row is a security decision. If `GET /invoices/91` returns `403` for someone else's invoice and `404` for a nonexistent one, an attacker now has an enumeration oracle. Return `404` for both. (Return `403` only when the resource's existence is not a secret — a shared team workspace, say.)

## Path converters and constraints

```python
from typing import Annotated
from fastapi import Path

@app.get("/releases/{version}")
def release(version: Annotated[str, Path(pattern=r"^v\d+\.\d+\.\d+$")]):
    ...
```

A pattern on a path parameter turns "malformed input" into `422` at the edge instead of a parsing branch in the handler. Prefer it to string surgery.

Ordering rule of thumb: type first (`int`, `UUID`, `date`), then constraint (`ge`, `pattern`), then handler logic. Anything the router can reject, it should.

## Query parameters are a mini-language

```python
@app.get("/tickets")
def list_tickets(
    status: Annotated[list[str], Query()] = [],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: str | None = None,
):
    ...
```

`?status=open&status=blocked` becomes `["open", "blocked"]` because the annotation is a list. A single `?status=open` becomes `["open"]` too — the coercion is uniform, which is what you want, but it surprises people writing tests.

Repeated-key handling, empty values, and `+` versus space are all HTTP facts, not framework facts. Chapter 9 covers the ones that break pagination.

## Trailing slashes

`/tickets` and `/tickets/` are different paths. FastAPI redirects `307` from the non-slash form to the slash form by default (or the reverse, depending on how the route was declared). A `307` preserves the method and body, so a `POST` survives it. A `301` would not, and that bug lives in proxies and CDNs long after you fixed the app.

Pick one convention, apply it everywhere, and let the redirect be an implementation detail clients never see twice.

## Tags, routers, and a tree you can read

```python
from fastapi import APIRouter

tickets = APIRouter(prefix="/tickets", tags=["tickets"])

@tickets.get("")
def list_tickets(): ...

app.include_router(tickets)
```

One module per resource, one `APIRouter` per module, included once. The `prefix` is written in one place, so renaming `/tickets` to `/issues` is one edit and not a search across forty decorators.

`tags` groups the endpoints in `/docs`. It costs nothing and makes the generated documentation navigable, which matters the first time someone else has to use your API.

## Versioning without regret

```python
app.include_router(tickets, prefix="/v1")
```

Version in the path (`/v1/tickets`) is the boring, debuggable choice: visible in logs, cacheable, greppable in client code. Version in a header is elegant and invisible — when a client breaks you cannot tell which version they sent without reading headers.

Whichever you pick: a version is a promise. Adding an optional field is not a new version. Removing a field, changing a type, or changing the meaning of an existing status **is**. Chapter 11 covers deprecation that does not break people.

:::practice "Break the router on purpose"
Write three routes: `/tickets/me`, `/tickets/{id:int}` and `/tickets`. Request each of these and write down the status *before* running them: `/tickets/me`, `/tickets/7`, `/tickets/seven`, `/tickets/7/`, `POST /tickets/7`. Then run them and reconcile the surprises.
:::

:::resources
WATCH | Routing, parameters, and precedence — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+routing+parameters+precedence | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Literal paths are registered before parameterised ones.
- I return `405` with an `Allow` header, not `404`, when the method is wrong.
- Foreign resources return `404`, not `403`, when existence is a secret.
- Every path parameter has a type, and a constraint where one exists.
:::

:::newpage
:::
