# OpenAPI, config, and deployment

> A service is finished when someone else can call it without asking you a question, and it survives being restarted at the worst moment.

## The schema is generated, so it cannot lie

`/openapi.json` is derived from your routes, models and status codes. That means the schema is as correct as your declarations — and no more.

```python
@app.post("/tickets", status_code=201,
          responses={409: {"description": "Duplicate ticket"},
                     422: {"model": ErrorEnvelope}})
def create(body: TicketIn, response_model=TicketOut): ...
```

Without `responses`, the document claims only `201` and `422`; a client generator will not know `409` exists. Every error a client must handle belongs in `responses`, with the model, so the generated SDK has a type for it.

`summary`, `description`, `tags` and `deprecated=True` all cost one line and all appear in `/docs`. An endpoint marked `deprecated=True` still works — that is the point: announce, wait, remove.

:::box note "The docs page is a deliverable"
`/docs` is shipped in production by default. For an internal service that is a feature. For a public API it is often intended. If it is not intended, disable it explicitly (`docs_url=None`) rather than leaving an inventory of your endpoints on the open internet.
:::

## Configuration, twelve-factor style

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DISPATCH_", env_file=".env")
    database_url: PostgresDsn
    jwt_secret: SecretStr
    log_level: Literal["debug", "info", "warning"] = "info"
    cors_origins: list[str] = []
```

- Environment variables, not config files baked into the image.
- `SecretStr` prevents the value appearing in a `repr()` or a log line.
- Validation at import: a missing `DATABASE_URL` crashes the container at start, not on the first request. Fail fast, fail loudly, fail before serving traffic.
- One `.env.example` in the repo listing every key, with fake values. That file is the deployment documentation.

## The process

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
USER nobody
CMD ["fastapi", "run", "app/main.py", "--port", "8000", "--workers", "4"]
```

- **Non-root user.** A container running as root that gets an RCE is a container that can write to its own image layers and, depending on the runtime, the host.
- **Pinned requirements** (`pip-compile`, `uv lock`). `pip install fastapi` on build day is a different program next month.
- **Workers = 2 × cores + 1** is a starting point, not a rule. Each worker has its own pool; total connections = workers × pool size, and that must fit the database's limit.
- **No reload, no `--debug` in production.** Both leak and both are slow.

## Health, readiness, and the difference

```
GET /health   → 200 always while the process is alive (liveness)
GET /ready    → 200 only if the database is reachable (readiness)
```

Kubernetes restarts on liveness failure and stops routing on readiness failure. Wiring them to the same handler that checks the database means a brief database blip restarts every pod — the classic outage amplifier. Liveness checks the process; readiness checks the dependencies.

## Logs and request ids

```python
@app.middleware("http")
async def request_context(request: Request, call_next):
    rid = request.headers.get("x-request-id") or uuid4().hex
    request.state.request_id = rid
    response = await call_next(request)
    response.headers["x-request-id"] = rid
    logger.info("%s %s %s %d", rid, request.method, request.url.path,
                response.status_code)
    return response
```

One line per request, JSON-formatted, with the id echoed in the response header and in every error body. That trio — log, header, body — turns "it failed yesterday" into a single grep.

Do not log the query string when it can contain a token, and do not log bodies by default. Redaction is a policy, written in `logging` config, not a habit.

## Graceful shutdown

On `SIGTERM`: stop accepting new connections, finish in-flight requests (with a timeout), close the pool, exit 0. FastAPI/uvicorn do this if you let them — the failure is usually in a background task holding the event loop, or a handler that ignores the deadline.

Nothing on the deploy path should ever run a migration inside the app's start command in a multi-replica deployment: every replica races to apply the same migration. Migrations run as a separate job before the rollout.

:::practice "Deploy it badly, then fix it"
Run your service in a container as root, with `--reload`, one worker, and no readiness probe. Note three things you cannot do: rotate a secret without downtime, survive a restart without losing in-flight requests, and tell which replica logged an error. Then fix all three. That is the whole chapter, in practice.
:::

:::resources
WATCH | OpenAPI, config, and deployment — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+openapi+config+deployment | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every client-visible error status appears in `responses`.
- Secrets are `SecretStr` and validated at startup.
- Container runs as non-root, with pinned dependencies.
- `/health` does not touch the database; `/ready` does.
:::

:::newpage
:::
