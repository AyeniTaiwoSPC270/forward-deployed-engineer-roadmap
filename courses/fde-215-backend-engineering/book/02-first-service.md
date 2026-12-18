# A first FastAPI service

> Nine lines that respond to a request. The rest of the book is about the nine hundred that make it a service.

## Install and run

```bash
python -m venv .venv
source .venv/Scripts/activate     # Windows Git Bash
pip install "fastapi[standard]"
```

```python
# app/main.py
from fastapi import FastAPI

app = FastAPI(title="Dispatch API", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}
```

```bash
fastapi dev app/main.py        # reload on save, port 8000
curl -s localhost:8000/health
# {"status":"ok"}
```

`fastapi dev` is a development server with reload. `fastapi run` is the production entry point. Both wrap uvicorn; neither is a process manager.

## What just happened

FastAPI read the return annotation, saw a dict, and serialised it as JSON with `200`. It also generated OpenAPI at `/openapi.json` and a docs page at `/docs`. That is not decoration — the schema is derived from the same declarations that validate the request, so it cannot drift the way a hand-written document does.

```python
from pydantic import BaseModel

class Ticket(BaseModel):
    title: str
    priority: int = 3

@app.post("/tickets", status_code=201)
def create_ticket(ticket: Ticket) -> Ticket:
    return ticket
```

```bash
curl -s -X POST localhost:8000/tickets \
  -H 'content-type: application/json' \
  -d '{"title":"Printer on fire","priority":"high"}'
```

```json
{"detail":[{"type":"int_parsing","loc":["body","priority"],
  "msg":"Input should be a valid integer, unable to parse string as an integer",
  "input":"high"}]}
```

Status `422`. You wrote no validation code. Two things are doing the work: the Pydantic model (types, required fields, constraints) and the signature (which parameters come from the path, the query, the body).

:::box note "The annotation is the contract"
`ticket: Ticket` means "the JSON body must satisfy `Ticket`". `ticket: Ticket = Ticket(...)` would be wrong — a default of a model instance is evaluated once and shared. Put defaults on the *fields*, inside the model.
:::

## The four parameter sources

| Source | Declaration | Example |
|---|---|---|
| path | part of the route string | `/tickets/{ticket_id}` |
| query | a scalar not in the path | `?status=open&limit=20` |
| body | a Pydantic model | `{"title": "..."}` |
| header / cookie | `Header(...)`, `Cookie(...)` | `Authorization`, `session` |

```python
from typing import Annotated
from fastapi import Path, Query, Header

@app.get("/tickets/{ticket_id}")
def get_ticket(
    ticket_id: Annotated[int, Path(ge=1)],
    verbose: Annotated[bool, Query()] = False,
    user_agent: Annotated[str | None, Header()] = None,
):
    ...
```

`Annotated` is how FastAPI 0.100+ expects metadata. The old `ticket_id: int = Path(ge=1)` form still works and appears in most tutorials you will watch — recognise it, write the new one.

:::box warn "Never take an id as a string and convert it"
`ticket_id: int` means a non-numeric id is a `422` before your handler runs. `ticket_id: str` then `int(ticket_id)` means a `500` on the same input, with a stack trace, and a page for whoever is on call.
:::

## Response models are a filter, not a formality

```python
class User(BaseModel):
    id: int
    email: str
    password_hash: str
    internal_notes: str

class PublicUser(BaseModel):
    id: int
    email: str

@app.get("/users/{user_id}", response_model=PublicUser)
def get_user(user_id: int):
    return load_user(user_id)      # a full User
```

Returning the ORM object or the full model and relying on `response_model` is the difference between leaking `password_hash` and not. The filter is applied on the way out; extra fields are dropped. This is a **security control**, and it is one line.

Two modes matter:

- `response_model=PublicUser` — validate and filter. Slight cost, real protection.
- `response_model=None` — send whatever the handler returned. Use only when you have already built the exact shape.

## Configuration is not code

```python
# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str
    jwt_secret: str
    debug: bool = False

settings = Settings()
```

Import `settings`; never `os.environ["DATABASE_URL"]` scattered through handlers. One module means one place to see every secret the service needs, one place to fail loudly at startup when one is missing, and one place to redact in logs.

:::practice "Build it once, by hand"
Install FastAPI in a fresh virtualenv. Write a three-route service from memory: health, list, create. Do not copy from this chapter. Then break it deliberately — send a string where an int belongs, omit a required field, POST to a GET route — and record the exact status and body you get. You will meet all three again in the exam.
:::

:::resources
WATCH | A first FastAPI service — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+first+fastapi+service | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- `fastapi dev` runs my service and reloads on save.
- I can explain where `422` came from without having written a validator.
- I know why `response_model` is a security control.
- Every secret my service needs is declared in one settings object.
:::

:::newpage
:::
