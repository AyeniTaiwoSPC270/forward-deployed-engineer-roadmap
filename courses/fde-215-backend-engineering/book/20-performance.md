# Making an endpoint fast, in the right order

> Performance work without a measurement is decoration. Measure the endpoint, find the largest term, fix it, measure again — and stop when the budget is met.

## The budget

Before optimising, write the target: "p95 under 200 ms at 300 rps on 4 workers". Without it, optimisation continues until boredom, and the last 20% of the work is where the complexity lives.

Where the time goes in a typical endpoint:

```
total 320 ms
  serialisation        5 ms
  application logic   10 ms
  database query     180 ms   <-- 56%
  downstream call    110 ms   <-- 34%
  framework overhead  15 ms
```

Two terms are 90% of the time. Optimising the other three is wasted effort, and that is what happens when nobody profiles.

## Measure first

**Per-endpoint latency** as a histogram, labelled by route. Already covered, and it is the entry point.

**A profile of the slow endpoint.** `py-spy` for a running process, `cProfile` for a script, or an OpenTelemetry span per phase.

```python
with tracer.start_as_current_span("db.query"):
    rows = await db.fetch(...)
```

A span around each phase tells you which block to attack. Without it, you are guessing.

**Query timing** from the database's own statistics. A 180 ms query is a database problem, not a Python problem, and no amount of refactoring the handler helps.

## The usual suspects, ranked

**N+1 queries.** 50 orders, 50 customer lookups. Fix with a join, a batch load, or `selectinload`. This is the most common cause of a slow list endpoint and the cheapest to fix.

**Missing index.** A query at 180 ms becomes 3 ms with the right composite index.

**Over-fetching.** `SELECT *` with a 400-column table, or returning a full object graph when the client needs three fields. Measure the bytes.

**Serialisation cost.** A deeply nested Pydantic model over 5,000 rows is slow. Use `model_construct` or a lighter response schema for list endpoints; validate on input, not output, when the output is trusted.

**Sequential downstream calls.** Three independent calls at 100 ms each. Use `asyncio.gather`:

```python
a, b, c = await asyncio.gather(call_a(), call_b(), call_c())
```

**Blocking the event loop.** Covered earlier; it shows as latency on unrelated endpoints.

**Payload size.** A 2 MB JSON response costs bandwidth, parsing and memory on both ends. Paginate, and return a projection.

## Caching at the right layer

In order of preference:

1. **HTTP caching**: ETag, `Cache-Control`. Zero server cost, and the client or CDN does the work.
2. **A computed field cached on the row**: a denormalised column updated on write, avoiding a join.
3. **An in-process cache** with a short TTL for reference data (config, feature flags, small lookup tables). One fetch per minute instead of per request.
4. **A Redis cache** for expensive shared results.
5. **A materialised view** for aggregates.

Each adds a staleness window, and each should be justified by a measurement showing the cost it removes.

## Pagination and projections

A list endpoint that returns 10,000 rows will be slow regardless of how fast the query is: the serialisation and transfer dominate.

- **Default page size 20–50**, maximum 100–200.
- **Keyset pagination** for deep pages.
- **A summary schema** for lists: id, title, status, updated_at. The detail endpoint returns the rest.
- **A total count only when needed**; `COUNT(*)` over a large filtered set is often the slowest part of the request.

## Concurrency and pools

An endpoint at 300 rps with a 100 ms database query needs 30 concurrent queries by Little's law. With a pool of 10, requests queue; with 100, the database suffers.

Tune the pool to the measured concurrency, not to a guess, and set a pool timeout so a saturated pool returns a fast error rather than an unbounded wait.

## Testing the change

Before and after, same conditions:

```
endpoint         p50     p95     p99     rps
GET /orders      18ms    42ms    180ms   240
GET /orders (+)  12ms    24ms    60ms    520
```

One change at a time, measured on the same data volume. A change that improves the average and worsens the p99 is not an improvement; the p99 is what users remember.

Load test at the target rate, not at one request at a time. Many optimisations (caching, pooling) only show their effect under concurrency, and some (a bigger cache) only hurt.

## When to stop

Stop when the budget is met with margin for growth. Continue only if:

- the endpoint is on the critical path and the budget is at risk,
- the change is small and obviously correct,
- or the complexity is paid for by a measurement.

The failure mode of performance work is a handler rewritten with caching, batching and a custom serialiser, for an endpoint that was 40 ms and is now 12 ms, maintained by nobody who understands it.

## A worked example

`GET /orders?limit=50` at 800 ms p95.

1. Trace: 700 ms in the handler, 40 ms in the query, 60 ms serialisation.
2. Profile: the handler loops over 50 orders and awaits `get_customer(order.customer_id)` — an N+1 with a 12 ms round trip each.
3. Fix: one query with a join, or `asyncio.gather` over unique customer ids.
4. Result: 90 ms p95, with the query at 45 ms.
5. Add a composite index for the new query; 55 ms.
6. Stop: budget was 200 ms, and the remaining time is the database doing real work.

Four steps, each measured, each removing the largest term. That is the whole method.

:::practice "Optimise one endpoint"
1. Measure p50/p95/p99 at a realistic rate; write the budget.
2. Add spans around the phases and find the largest.
3. Fix the largest term only; measure again.
4. Repeat until the budget is met or the remaining term is irreducible.
5. Add a projection or pagination to a list endpoint; measure payload size.
6. Record before and after in a table, one row per change.
:::

:::resources
WATCH | Making an endpoint fast, in the right order — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+making+endpoint+fast+right+order | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every optimisation is preceded by a trace showing where the time goes.
- I fix the largest term, one change at a time, and measure the p99 as well as the mean.
- I stop when the budget is met, not when the code stops being readable.
:::
