# Async, blocking, and the one call that stops everything

> FastAPI's `async def` is not a speed switch. One synchronous call inside the event loop stops every other request on that process, and it is the most common production bug in async Python.

## One thread, many requests

An async server runs a single event loop on one thread. It handles many requests concurrently by switching between them whenever one awaits IO. There is no second thread to pick up the work while the first is busy.

So:

- `await` on IO yields control: fine.
- CPU work for 200 ms blocks the loop: every request on the process waits 200 ms.
- A synchronous database driver blocks: the loop stops until it returns.

That is the whole model, and every rule follows from it.

## The three kinds of endpoint

**`async def` with `await`ed IO**: the intended path. `httpx.AsyncClient`, `asyncpg`, `aiofiles`.

**`async def` with a blocking call inside**: a bug. It looks async and behaves like a single-threaded server with extra steps.

**`def` (plain)**: FastAPI runs it in a threadpool of about 40 workers. Blocking is fine, but concurrency is capped at the pool size.

```python
@app.get("/a")
async def a():
    await async_client.get(...)       # concurrent

@app.get("/b")
async def b():
    return requests.get(...)          # BLOCKS the loop

@app.get("/c")
def c():
    return requests.get(...)          # runs in a threadpool, ok
```

The trap: `async def` is the documented style, so people write it and call `requests`. The service works in testing with one user and collapses at ten.

## Detecting the block

Two symptoms and two tools.

**Symptom**: latency rises for all endpoints when one unrelated endpoint is busy. That is the signature.

**Tool: a watchdog**. A background task that sleeps 100 ms and measures the drift. If the drift exceeds, say, 500 ms, the loop was blocked.

```python
async def watchdog():
    while True:
        start = time.perf_counter()
        await asyncio.sleep(0.1)
        drift = time.perf_counter() - start - 0.1
        if drift > 0.5:
            logger.warning("event loop blocked for %.2fs", drift)
```

**Tool: `blockbuster`** or a debug middleware that wraps known blocking libraries and raises when called on the loop.

**Tool: `asyncio.debug()`** and slow-callback logging.

Any of these in staging finds the blocking call in minutes.

## Moving work off the loop

Three options, in order of preference.

**Use the async client.** `httpx.AsyncClient` instead of `requests`; `asyncpg` or SQLAlchemy async instead of a sync driver; `aiofiles` instead of `open`.

**Offload to a thread**: `await asyncio.to_thread(fn, args)`. Fine for small blocking IO with no async equivalent.

```python
result = await asyncio.to_thread(legacy_client.fetch, key)
```

**Offload to a process pool** for CPU work: hashing, image resizing, PDF generation, parsing large files.

```python
from concurrent.futures import ProcessPoolExecutor
pool = ProcessPoolExecutor(max_workers=4)

@app.post("/render")
async def render(payload: Payload):
    return await asyncio.to_thread(pool.submit(render_pdf, payload).result)
```

For anything longer than a second, do not do it in the request at all — return 202 and use a job queue.

## Threads, pools, and the limits

The threadpool for sync endpoints defaults to `anyio`'s 40 threads. Under load, 40 slow blocking calls means the 41st waits, and latency rises even though CPU is idle.

Consequences:

- Keep sync endpoints fast; a 5-second sync endpoint caps you at 8 requests per second per process.
- Size the pool deliberately: `anyio.to_thread.current_default_thread_limiter().total_tokens = 100`.
- Never use the same pool for long jobs and short requests; the long jobs starve the short ones.

## Connection pools, async edition

An async database driver needs an async pool, and the pool size interacts with the worker count.

```python
engine = create_async_engine(url, pool_size=10, max_overflow=5, pool_timeout=5)
```

Rules: total connections across all workers must stay under the database's limit; a pool timeout is better than an unbounded wait; and a connection held across an `await` on something slow (an external API) shrinks the pool for everyone.

The failure mode: `pool_size=20` with 8 workers is 160 connections, which exceeds `max_connections=100`, and the service fails mysteriously under load with "too many clients".

## Cancellation and timeouts

When a client disconnects, FastAPI cancels the handler task. Cleanup must be cancellation-safe, or you leak connections and locks.

```python
async with httpx.AsyncClient(timeout=5) as client:
    resp = await client.get(url)
```

Every outbound call gets a timeout. Without one, a slow dependency holds a worker forever, and under load that is an outage.

`asyncio.timeout()` bounds a section:

```python
async with asyncio.timeout(3):
    data = await fetch_all()
```

`asyncio.gather` with `return_exceptions=True` for independent calls, so one failure does not cancel the rest; and `TaskGroup` for structured concurrency where failure should cancel siblings.

## What async does not fix

- **A slow query.** It still takes the time; the loop just waits for it.
- **CPU-bound work.** It blocks unless moved to a process.
- **The database's capacity.** Concurrency is not throughput.
- **A bad algorithm.** 10,000 awaits in a loop is still 10,000 requests.

Async buys you the ability to have many requests in flight while waiting. Nothing else.

## A checklist for reviewing an async service

- Every handler declared `async def` awaits only async operations.
- Blocking libraries are wrapped in `to_thread` or replaced.
- Every outbound call has a timeout.
- The database pool, times the worker count, is under the connection limit.
- Long work returns 202 and goes to a queue.
- The loop-block watchdog is running and alerting.

Six bullets, and they prevent the failure mode where a service that handles 50 requests per second in staging handles 8 in production.

:::practice "Block the loop on purpose"
1. Write an `async def` endpoint that calls `time.sleep(1)`; hit it and a fast endpoint concurrently; measure the fast endpoint's latency.
2. Add the watchdog and observe the warning.
3. Replace the sleep with `asyncio.sleep`; measure again.
4. Move a CPU-bound task to a process pool; compare loop lag.
5. Set the pool too small and observe the timeout under load.
6. Add a timeout to an outbound call and simulate a slow dependency.
:::

:::resources
WATCH | Async, blocking, and the one call that stops everything — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+async+blocking+call+stops+everything | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- No handler declared `async def` calls a blocking library.
- Every outbound call has a timeout, and long work goes to a queue.
- Pool size × workers is under the database connection limit.
:::
