# Work that outlives the request

> Anything that takes longer than a second, must not be lost when the client disconnects, or needs retries, belongs in a job — not in the handler that the user is waiting on.

## When to move work out

Four signals.

**Duration**: over ~500 ms of work the user is not watching. Over 2 s, the request is at risk of a timeout.

**Retries**: the work calls an external system that fails transiently. A request handler cannot retry for ten minutes.

**Fan-out**: one input triggers twenty downstream operations, some of which fail.

**Nothing to return**: the response is "accepted", and the result arrives by email, webhook or polling.

The alternative, doing it inline, costs: a slow response, a lost operation when the client times out, no retry, and a worker held for the duration.

## The shape

```python
@app.post("/reports", status_code=202)
async def create_report(payload: ReportRequest, db: Db) -> dict:
    job_id = await enqueue(db, "render_report", payload.model_dump())
    return {"job_id": job_id, "status_url": f"/reports/{job_id}"}
```

Three properties: the response is immediate, the job carries an id the client can poll, and the work is recorded before the response is sent.

That last one is the important part: **enqueue must be durable before you return 202.** Writing to Redis with persistence off, then returning 202, loses jobs on a restart and the user waits forever.

## Reliable enqueueing: the outbox

The failure mode: you write the order to the database, then publish a message, and the process dies between the two. The order exists; the email never sends.

The fix is transactional: write the job to an outbox table in the same transaction as the data change, then a relay publishes it.

```sql
CREATE TABLE outbox (
  id bigserial PRIMARY KEY,
  topic text NOT NULL,
  payload jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  published_at timestamptz
);
CREATE INDEX outbox_unpublished ON outbox (id) WHERE published_at IS NULL;
```

```python
async with db.transaction():
    order = await create_order(db, payload)
    await db.execute(
        "INSERT INTO outbox (topic, payload) VALUES ($1, $2)",
        "order.created", json.dumps({"order_id": order.id}),
    )
```

A relay loop reads unpublished rows, publishes them, marks them. At-least-once delivery, exactly-once effects — provided the consumer is idempotent.

## Idempotency

Every job must be safe to run twice, because at-least-once is the only delivery guarantee you get.

Three mechanisms.

**A natural key**: the job's effect is keyed by `order_id`, and the write is an upsert.

**A processed table**: record the message id when handled, in the same transaction as the effect.

```sql
INSERT INTO processed_messages (id) VALUES ($1) ON CONFLICT DO NOTHING;
-- if 0 rows inserted, skip the work
```

**State transition guards**: `UPDATE orders SET status='sent' WHERE id=$1 AND status='pending'`, and act only if a row was updated.

The third is the most elegant and the least used: make the state machine reject the duplicate instead of relying on a separate table.

## Retries with backoff

```python
def backoff(attempt: int) -> float:
    return min(60, 2 ** attempt) * random.uniform(0.5, 1.0)
```

Exponential with full jitter: the base prevents a retry storm, the jitter prevents synchronisation, the cap prevents unbounded waits.

Retry only transient failures: timeouts, 429, 502/503, connection resets. Never retry a 400 or a validation error; it will fail identically forever and fill the queue.

Attempt limits and dead-lettering: after n attempts, move the job to a dead-letter queue with the error, and alert. A job that retries forever is a queue that silently stops draining.

## Choosing a queue

**Postgres as a queue** (`SELECT ... FOR UPDATE SKIP LOCKED`): no new infrastructure, transactional with your data, adequate to a few thousand jobs per minute.

```sql
SELECT id, payload FROM jobs
WHERE run_at <= now() AND status = 'pending'
ORDER BY id
FOR UPDATE SKIP LOCKED
LIMIT 10;
```

**Redis** (RQ, Celery, arq): fast, simple, and you must decide about persistence and visibility timeouts.

**SQS / Cloud Tasks**: managed, at-least-once, invisible infrastructure, per-message cost.

**Kafka**: an ordered log for streams and event sourcing, not a task queue.

For most FDE work, Postgres with `SKIP LOCKED` is the right first answer: it removes a dependency, keeps the job and the data in one transaction, and handles thousands per minute.

## Workers are not web servers

A worker process has different requirements: it runs long, it must not be killed mid-job without a grace period, and it should be scaled by queue depth rather than by request rate.

- **Graceful shutdown**: finish the current job on SIGTERM, then exit. Without it, every deploy leaves orphaned work.
- **Visibility timeout** longer than the slowest job, or the job runs twice while still in progress.
- **Concurrency per worker** tuned to the work: IO-bound jobs can run 20 at once; CPU-bound jobs should match cores.
- **Separate queues** for fast and slow jobs, so a slow batch does not delay a password reset email.

## Scheduling

Cron-like recurring jobs (nightly report, hourly sync) should be idempotent and safe to overlap. Two instances of a nightly aggregation running concurrently is a corrupted total.

Guard with an advisory lock:

```sql
SELECT pg_try_advisory_lock(hashtext('nightly_report'));
```

Or a `job_runs` table with a unique constraint on the scheduled time, so the second instance fails to insert and exits.

## Observability for jobs

The web request has a status code; the job has only its effects. Give it three signals:

**Queue depth and age of the oldest job.** Age is the better alert: depth spikes are fine if they drain, but an old pending job means the workers are stuck.

**Success and failure rates**, with the error type.

**Dead-letter count**, alerted on any increase.

Attach a correlation id to the job and propagate it to logs, so a failed job can be traced back to the request that created it.

## The failure that repeats

The endpoint returns 200, the email never arrives, and nobody notices for a week because there is no dead-letter alert. The mechanism: a job failed six times, retried silently, and the queue moved on.

The fix is organisational as much as technical: a dead-letter queue with an alert, and someone who owns it. A queue without an owner is a queue that is not really running.

:::practice "Move one thing off the request path"
1. Find a slow endpoint; measure its p95.
2. Move the work to a Postgres job table with `SKIP LOCKED`; return 202 and a status URL.
3. Add an idempotency guard so running the job twice is safe.
4. Add exponential backoff with jitter and a dead-letter after five attempts.
5. Kill a worker mid-job and confirm graceful shutdown.
6. Alert on dead-letter count and on the age of the oldest pending job.
:::

:::resources
WATCH | Work that outlives the request — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+work+outlives+request | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Work is durably recorded before the 202 is returned.
- Every job is idempotent, retries transient failures only, and dead-letters eventually.
- Alerts fire on dead letters and on queue age, and someone owns them.
:::
