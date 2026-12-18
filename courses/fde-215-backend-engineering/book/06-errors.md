# Errors, status codes, and envelopes

> An error response is documentation a client executes. If it is vague, the client will guess, and the guess will be a retry loop.

## The three ways to fail

```python
from fastapi import HTTPException

raise HTTPException(status_code=404, detail="ticket not found")        # expected
raise ValueError("BUG: total is negative")                             # unexpected
return JSONResponse(status_code=503, content={"detail": "..."},       # shaped by hand
                    headers={"Retry-After": "30"})
```

The first is a decision. The second is a defect — FastAPI turns it into a `500`, which is correct, provided the response does not contain the traceback (it does not by default; `debug=True` would). The third is for cases where you need headers or a body FastAPI's default will not produce.

:::box warn "Never `HTTPException(500)`"
It suppresses the traceback. The log then says "server error" with no location, and the one piece of information that would have fixed it is gone. Raise a real exception and let the error handler log it with a stack.
:::

## Handler precedence

```python
app.add_exception_handler(RequestValidationError, validation_handler)
app.add_exception_handler(StarletteHTTPException, http_handler)
app.add_exception_handler(Exception, catch_all)
```

Handlers are matched by **class**, most specific first. `Exception` is the catch-all, and it is the one that must never leak: log the traceback with a request id, return a generic body.

```python
async def catch_all(request: Request, exc: Exception):
    rid = request.state.request_id
    logger.exception("unhandled error rid=%s path=%s", rid, request.url.path)
    return JSONResponse(status_code=500,
                        content={"error": {"code": "internal", "request_id": rid}})
```

The `request_id` in the body is the single most useful thing you can put in an error response: the user reports it, you grep the logs, you have the stack. Without it, support is a guessing game.

## One envelope, everywhere

Pick a shape and never deviate:

```json
{"error": {"code": "ticket_not_found", "message": "No ticket with id 91", "request_id": "..."}}
```

Why an envelope rather than a bare `detail` string:

- `code` is stable and machine-readable; clients branch on it, never on prose.
- `message` is for humans and may be translated or reworded.
- Additional keys (`fields`, `retry_after`) can be added without breaking parsers.

The cost is that FastAPI's built-in `422` does not use it — so you override the validation handler to translate `detail: [...]` into your envelope, keeping `loc` and `type`. Consistency is worth the twenty lines.

:::box note "Two envelope styles, both fine"
Flat (`{"code": ..., "message": ...}`) and nested (`{"error": {...}}`) both work. Nested survives the day someone adds a top-level `data` field to success responses. Pick one before your first client integrates, not after.
:::

## Status codes that carry meaning

| Code | Use | Not for |
|---|---|---|
| `400` | malformed request (bad JSON, bad header) | validation of fields (use `422`) |
| `401` | missing/invalid credentials | valid but insufficient (`403`) |
| `403` | authenticated, not permitted | hiding existence (use `404`) |
| `404` | no such resource, or not yours | a method mismatch (`405`) |
| `409` | conflict with current state | a bad field (`422`) |
| `410` | deliberately removed | temporary absence (`404`) |
| `422` | well-formed, unacceptable content | server bugs (`500`) |
| `429` | rate limited, include `Retry-After` | overload (`503`) |
| `503` | dependency down, include `Retry-After` | a bug (`500`) |
| `504` | upstream timeout | your own slow query (`500`) |

The rows people get wrong are `401/403`, `403/404` and `409/422`. Each has a one-line test: *would a correct client do something different?* If yes, the codes must differ.

## Idempotency and retries

A `POST /payments` that times out client-side is ambiguous: did it happen? Clients retry. Without protection you charge twice.

```python
@app.post("/payments", status_code=201)
def create_payment(body: PaymentIn, key: Annotated[str, Header(alias="Idempotency-Key")]):
    cached = store.get(key)
    if cached:
        return JSONResponse(status_code=cached.status, content=cached.body)
    result = charge(body)
    store.put(key, result, ttl=86400)
    return result
```

The key is scoped to the endpoint and the caller, stored with the response, and returned verbatim on replay. Note the subtlety: the *stored* response must include failures too, or a failed charge retried with the same key will be attempted again.

`GET`, `PUT` and `DELETE` are idempotent by definition; `POST` is not, which is why it needs the header. `PATCH` is not idempotent in general (a `+=` patch is not), so treat it like `POST`.

## Logging an error without leaking it

Log: timestamp, request id, method, path, status, duration, user id if known, exception type and stack. Do **not** log: `Authorization`, cookies, request bodies by default, query strings containing tokens, email addresses in full if your policy says otherwise.

The practical rule: log the *shape* of the request, not the request. When you need a body for debugging, behind a flag, sampled, with a retention window.

:::practice "Write the catch-all first"
Before you write a single endpoint, add the catch-all handler and a request-id middleware. Then raise a deliberate `ZeroDivisionError` in a route and confirm: the client sees a generic body with a request id, and the log has the traceback with the same id. That is the whole discipline, in five minutes.
:::

:::resources
WATCH | Errors, status codes, and envelopes — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+errors+status+codes+envelopes | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- No handler raises `HTTPException(500)`.
- The catch-all logs a traceback and returns a request id.
- Every error body uses one envelope, including `422`.
- `POST` endpoints that create side effects accept an `Idempotency-Key`.
:::

:::newpage
:::
