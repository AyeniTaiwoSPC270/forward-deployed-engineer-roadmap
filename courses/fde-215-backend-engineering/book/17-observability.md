# Logs, metrics, traces, and the request id

> A backend you cannot see inside is a backend you debug by guessing. Three signals, one correlation id, and an incident becomes a query instead of an investigation.

## The request id

Every request gets an id at the edge, carried through every log line, every outbound call, every job.

```python
@app.middleware("http")
async def request_id(request: Request, call_next):
    rid = request.headers.get("x-request-id") or uuid4().hex
    token = ctx.set({"request_id": rid})
    try:
        response = await call_next(request)
    finally:
        ctx.reset(token)
    response.headers["x-request-id"] = rid
    return response
```

Two rules: generate one if the client did not send one, and return it in the response so a user can quote it in a support ticket. That single header is the difference between "the request failed" and a five-minute diagnosis.

Use `contextvars`, not a global — it is async-safe, and a global will mix ids across concurrent requests.

## Structured logs

A log line is data, not prose.

```python
logger.info("order.created", extra={
    "order_id": order.id, "customer_id": c.id, "total_cents": order.total,
    "request_id": ctx.get()["request_id"],
})
```

```json
{"ts":"2027-05-02T10:11:12Z","level":"info","event":"order.created",
 "order_id":8821,"total_cents":1999,"request_id":"9f2c..."}
```

Why: you can filter by `order_id`, count by `event`, and join across services. A prose log ("Order 8821 created for customer 12") requires a regex and breaks when someone edits the message.

Levels, applied consistently:

- **DEBUG**: off in production, on for one service when investigating.
- **INFO**: state changes worth keeping — order created, job completed, deploy started.
- **WARNING**: something recoverable happened — retry, fallback, slow query.
- **ERROR**: a request failed and someone should look.

The common failure is logging everything at INFO, which makes the logs expensive and useless. Log the events you would want during an incident, not every function entry.

## Never log these

Passwords, tokens, API keys, card numbers, full email bodies, and personal data not needed for debugging.

```python
def redact(d: dict) -> dict:
    return {k: ("***" if k.lower() in SECRET_KEYS else v) for k, v in d.items()}
```

Centralise the redaction in the logger, not at each call site, because the call site that forgets is the one that leaks. A regex for card numbers and JWTs as a backstop catches the rest.

## Metrics

Three kinds, and the ones that matter for a service.

**Counter**: requests, errors, jobs processed. Always increasing.

**Histogram**: latency, payload size. Gives percentiles.

**Gauge**: connections in use, queue depth. Current value.

```python
REQUEST_TIME = Histogram("http_request_seconds", "latency", ["route", "method", "status"])

@app.middleware("http")
async def time_requests(request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    REQUEST_TIME.labels(route=request.url.path, method=request.method,
                        status=response.status_code).observe(time.perf_counter() - start)
    return response
```

Rules that keep metrics useful:

- **Label by route template**, not by raw path. `/orders/{id}` not `/orders/8821`, or you create a million series.
- **Bounded label values.** Status codes are fine; user ids are not.
- **Percentiles from histograms**, not averages. An average latency of 50 ms can hide a p99 of 4 s.

## The four golden signals

For any service: **latency**, **traffic**, **errors**, **saturation**.

| Signal | Metric | Alert on |
|---|---|---|
| Latency | p95, p99 by route | p99 > budget for 5 min |
| Traffic | requests/s | sudden drop (>50%) |
| Errors | 5xx rate, 4xx rate | 5xx > 1% for 5 min |
| Saturation | CPU, pool in use, queue depth | > 80% for 10 min |

A drop in traffic is as alarming as a rise: it usually means the load balancer removed the service, or clients are failing before they reach you.

## Traces

A trace is the request's path across services, with a span per operation.

```python
from opentelemetry import trace
tracer = trace.get_tracer(__name__)

async def get_order(oid: int):
    with tracer.start_as_current_span("db.get_order") as span:
        span.set_attribute("order.id", oid)
        return await repo.get(oid)
```

What traces give you that logs do not: where the time went. A request that takes 800 ms across four services is a single waterfall showing 600 ms in one downstream call.

Instrument the boundaries: HTTP clients, database calls, queue publishes. Auto-instrumentation covers most frameworks with one line, and is the right starting point.

Sampling: 100% in staging, 1–10% in production, always sampling errors and slow requests. Storing every trace is expensive and rarely necessary.

## Alerting that people trust

An alert must be actionable, and it must be rare enough that it is believed.

**Symptom-based, not cause-based**: alert on "p99 above budget", not "CPU above 80%". CPU at 85% with good latency is not an incident.

**With a runbook link** and an owner. An alert without a next step is noise.

**With a threshold derived from the SLO**, not from a round number. If the budget is 300 ms, alert at 300 ms sustained, not at 500 ms because it looks tidy.

**Grouped and deduplicated**: one alert per incident, not one per instance.

The test of an alerting setup: when it fires at 3 a.m., does the person know what to do? If not, it is a dashboard with a pager attached.

## The debugging workflow

Given a report of "checkout is slow":

1. Find the request id from the support ticket, or search logs by user and time.
2. Open the trace; find the slowest span.
3. Filter logs by that request id across services; read the sequence.
4. Check the metrics for that route: is it all requests or a subset?
5. Check saturation: pool, CPU, downstream latency.
6. Form a hypothesis, verify it, fix it.

Steps 1–3 take a minute when the instrumentation exists, and an hour when it does not. That is the return on this chapter.

## Cost

Logs and traces are billed by volume. Three controls:

- **Sample traces**, and keep errors at 100%.
- **Log at INFO, not DEBUG**, and set DEBUG per service when needed.
- **Retention tiers**: 7 days hot, 30 days warm, 1 year cold for audit logs only.

Observability that costs more than the infrastructure it observes is a project that gets cut. Design for the questions you will ask, not for completeness.

:::practice "Instrument one service"
1. Add a request id middleware that propagates through logs and outbound calls.
2. Convert three log lines to structured events with fields.
3. Add a latency histogram labelled by route template and status.
4. Add OpenTelemetry auto-instrumentation and find the slowest span in a request.
5. Write four alerts from the golden signals with thresholds and runbook links.
6. Debug a deliberately slow endpoint using only logs, metrics and traces.
:::

:::resources
WATCH | Logs, metrics, traces, and the request id — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+logs+metrics+traces+request+id | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every request has an id in its logs, its traces, and its response headers.
- Logs are structured, redacted by default, and free of secrets and personal data.
- Alerts are symptom-based, have an owner, and link to a runbook.
:::
