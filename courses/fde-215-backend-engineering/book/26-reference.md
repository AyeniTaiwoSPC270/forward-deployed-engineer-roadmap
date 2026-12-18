# Reference: status codes, headers, and the review checklist

> The pages you keep open. Everything here has a reason, and the reason is the sentence after it.

## Status codes, by decision

| Code | When | Note |
|---|---|---|
| `200` | read succeeded, or write with no created resource | most common |
| `201` | a resource was created | include `Location` |
| `202` | accepted for async processing | include a status URL |
| `204` | success, no body | never send a body with it |
| `304` | conditional GET, unchanged | needs `ETag`/`Last-Modified` |
| `400` | malformed syntax (bad JSON, bad header) | not field validation |
| `401` | missing or invalid credentials | include `WWW-Authenticate` |
| `403` | authenticated, not permitted | only when existence is not secret |
| `404` | no such resource, or not yours | the default for foreign objects |
| `405` | path exists, method does not | include `Allow` |
| `409` | conflicts with current state | duplicate, stale version, illegal transition |
| `410` | permanently gone | clients may cache the removal |
| `412` | precondition failed | `If-Match` |
| `413` | body too large | enforce at the proxy too |
| `415` | unsupported media type | wrong `Content-Type` |
| `422` | well-formed, unacceptable content | field errors with `loc` |
| `429` | rate limited | include `Retry-After` |
| `500` | unhandled bug | never leak the traceback |
| `502` | bad upstream response | not your code, still your problem |
| `503` | dependency unavailable or overloaded | include `Retry-After` |
| `504` | upstream timeout | not your own slow query |

## Headers a backend owes a client

| Header | Where | Why |
|---|---|---|
| `Content-Type: application/json` | every JSON body | parsers are strict |
| `Location` | `201` | the client needs the new id |
| `Allow` | `405` | tells the client what does work |
| `WWW-Authenticate` | `401` | required by RFC 9110 |
| `Retry-After` | `429`, `503` | turns a retry storm into a queue |
| `ETag` + `If-None-Match` | `GET`, `PATCH` | cheap caching, safe concurrency |
| `X-Request-Id` | all | correlates a report with a log line |
| `Cache-Control` | all | `no-store` on anything private |
| `Vary` | cached responses | prevents one user's data reaching another through a shared cache |

## FastAPI specifics worth memorising

```python
# parameter sources
def h(a: Annotated[int, Path(ge=1)],
      b: Annotated[str, Query(max_length=20)] = "",
      c: Annotated[str, Header(alias="X-Token")] = "",
      d: Annotated[str, Cookie()] = ""): ...

# status + response model + errors
@app.post("/x", status_code=201, response_model=Out,
          responses={409: {"model": Err}})

# dependency with teardown
def dep():
    yield value

# override in tests
app.dependency_overrides[get_db] = fake
app.dependency_overrides.clear()

# validation handler
app.add_exception_handler(RequestValidationError, handler)
```

## The review checklist

Read it before you call an endpoint done. Every line is a bug found in real code.

**Contract**
- Every status the client can receive is in `responses`.
- `response_model` filters out internal fields.
- Errors use one envelope, with a stable `code`.
- `401` carries `WWW-Authenticate`; `405` carries `Allow`; `429`/`503` carry `Retry-After`.

**Validation**
- Path and query parameters are typed and constrained.
- Request models use `extra="forbid"` and no field a client may not set (`owner_id`, `role`).
- No secret can appear in a `422` body.
- Money is an integer or `Decimal`, never `float`.

**Authorization**
- Ownership is checked in the dependency that loads the object.
- Foreign resources return `404`, not `403`, when existence is secret.
- List endpoints filter by owner in SQL, not in Python after the fetch.

**Data**
- One session and one transaction per request.
- `IntegrityError` is rolled back and translated to `409`.
- No N+1 in a list endpoint (check with 200 rows).
- Every exposed filter has an index.

**Operations**
- `/health` is liveness only; `/ready` checks dependencies.
- One structured log line per request, with a request id in the response.
- Secrets come from the environment, validated at startup.
- Migrations run as a job, never in the app's start command.

:::box note "The two questions"
Before any endpoint ships, answer these out loud: *what does a client do differently after each failure status?* and *what happens if two of these arrive at the same instant?* If either answer is "nothing" or "I hope not", the endpoint is not done.
:::

:::resources
WATCH | Reference: status codes, headers, and the review checklist — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+reference+status+codes+headers+review+checklist | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the status for: bad JSON, bad field, duplicate, foreign object, method mismatch, expired token.
- I know which three headers are required by clients in specific cases.
- I have run the review checklist against my own service.
:::

:::newpage
:::
