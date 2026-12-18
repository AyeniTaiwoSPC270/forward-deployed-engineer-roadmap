# What a backend does, and what it owes

> A client sends bytes it controls to a process it does not. Everything between those bytes and a correct answer is the job.

## The one-sentence version

A backend turns an untrusted request into a trustworthy answer, and leaves enough evidence behind that you can explain the answer a week later.

That sentence has three obligations hidden in it, and almost every production incident is one of them being skipped:

1. **Untrusted** — the request can be malformed, oversized, hostile, replayed, or simply wrong. Assuming otherwise is the classic first bug.
2. **Trustworthy** — the answer must be correct under concurrency, not merely correct on your laptop with one user.
3. **Explainable** — when someone asks "why did this order fail at 14:03", the logs, the status code and the stored state must agree.

## The request lifecycle

Every framework, in every language, has this pipeline. FastAPI just names the stages.

```
bytes
  → parse          HTTP: method, path, query, headers, body
  → route          which handler is responsible? (404 or 405)
  → validate       is the shape and content acceptable? (422)
  → authorize      may this caller do this? (401 or 403)
  → handle         the actual work, including the database
  → serialize      Python object → JSON, with the right status
  → respond        status, headers, body
  → observe        one log line, one metric, no secrets
```

Read it top to bottom and notice the ordering is not arbitrary. Validation before authorization leaks nothing about your schema to an unauthenticated caller only if you order them the other way — which is why the order is a **security decision**, not a style choice. This book returns to that.

:::box note "A handler is a function with a contract"
The handler receives already-parsed, already-validated values. It should not be doing `int(request.query["page"])` and catching `ValueError` — that is the framework's job, and when you do it yourself you will forget one path and return a 500 for a user error.
:::

## The four answers a client can distinguish

A client cannot read your code. It can only read the status line. So the status line has to carry the distinction the client needs to act on.

| Status | Means | What a good client does |
|---|---|---|
| `200` / `201` | worked | proceeds; `201` also reads `Location` |
| `400` / `422` | **you** sent something wrong | fixes the request; does not retry unchanged |
| `401` / `403` | identity or permission | re-authenticates, or stops |
| `404` | no such resource (or not yours) | stops |
| `409` | conflicts with current state | re-reads, then decides |
| `429` | too fast | waits, honours `Retry-After` |
| `5xx` | **we** failed | retries with backoff, if idempotent |

The single most common design error in a junior API is collapsing all client mistakes into `400` with a prose message, and all server mistakes into `500` with a stack trace. The first makes clients guess; the second hands an attacker your file paths.

:::box warn "500 means bug"
A `500` is a promise that you did not anticipate this. It belongs in a log with a stack trace and in a dashboard with a threshold. If a `500` happens for a missing field, the bug is that the field was not validated — not that the handler crashed.
:::

## What "stateless" really means

HTTP is stateless: the protocol carries no memory between requests. Your process may still hold state — a connection pool, a cache, a counter — but no request may *depend* on a previous request having hit the same worker. That is why:

- sessions live in a cookie or a shared store, never in a module-level dict;
- any instance must be able to serve any request (so you can restart, scale, or lose one);
- background work goes to a queue, not to `asyncio.create_task` inside a handler that might be killed.

The test is brutal and useful: **kill the process between two requests.** If the second request breaks, you were storing state in the wrong place.

## Concurrency, in one page

A sync handler runs in a thread from a pool. An `async` handler runs on the event loop and must never block it.

```python
# blocks the whole event loop: every other request waits
@app.get("/report")
async def report():
    return build_report()          # 4 seconds of CPU

# correct: hand CPU-bound work to a thread, or a worker
@app.get("/report")
def report():
    return build_report()
```

The rule: `async def` only if every call inside it is either `await`-ed or trivially fast. One `time.sleep`, one blocking `requests.get`, one heavy loop, and you have serialised your entire server behind it.

:::practice "Twenty minutes"
Take any API you have used recently — a weather API, a shop, a status page. For each endpoint, write down the method, the success status, and two failure statuses it must distinguish. Then find one place where it returns the same status for two different causes, and explain what a client would have to guess.
:::

:::resources
WATCH | What a backend does, and what it owes — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+backend+owes | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the eight stages of the request lifecycle in order.
- I know why `async def` with a blocking call is worse than a sync handler.
- I can say what a client should do differently for `400`, `401`, `409` and `503`.
- I can explain why a module-level dict is not a cache in a multi-worker deployment.
:::

:::newpage
:::
