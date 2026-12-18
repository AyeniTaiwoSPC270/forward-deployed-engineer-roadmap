# Queues, backpressure, and the async backlog

> The queue is a shock absorber, not a storage unit. Its size is a decision about how long a user waits, and its age is a decision about whether the system is healthy.

## What a queue buys

- Decouples producer speed from consumer speed.
- Absorbs spikes without dropping work.
- Makes retries and replay possible.
- Lets a deploy happen without losing work.

## What a queue costs

- Latency: the work happens later.
- Complexity: another system to operate.
- Duplicates: at-least-once delivery.
- A new failure mode: the backlog.

A queue does not make a slow consumer fast; it makes the slowness visible and movable.

## Backpressure

Backpressure is the signal that the consumer cannot keep up:

- **Implicit**: the queue depth and age grow.
- **Explicit**: the consumer rejects or slows the producer.
- **None**: the queue grows without bound, until memory or disk fails.

Design the explicit kind:

- A maximum queue depth, after which the producer returns an error or waits.
- A rate limit on the producer when the age exceeds a threshold.
- A shedder at the edge for low-priority work.

A system without backpressure does not fail gracefully; it fails at the point of no return.

## Queue age, not depth

Depth tells you how much work is waiting. Age tells you how bad it is:

- 10,000 messages with a 2-second age is fine.
- 100 messages with a 40-minute age is an incident.

Alert on age, plot depth. Age is the user-facing number.

## Priority

- Separate queues or an ordered set of lanes: critical, interactive, background, bulk.
- Consumers serve the higher lanes first, or run separate pools.
- A bulk import must not delay a password reset.

Priority inside one queue requires a data structure that supports it; separate queues are simpler and more predictable.

## The backlog after an outage

When the consumer recovers, the backlog is real work:

- Drain at a safe rate; the dependency may still be fragile.
- Prioritise recent work, because old work may be stale or superseded.
- Consider dropping superseded messages (a later update for the same entity).
- Watch for the load spike and its effect on downstream systems.

A drain at full speed often recreates the outage.

## Idempotency and ordering

- Every message has an id, and the consumer deduplicates (Chapter 8 of the integrations book).
- Ordering within a partition, not globally.
- A message that supersedes an earlier one should say so, via a version or a key.
- A poison message goes to a dead letter after N attempts.

## Scheduling and delayed work

- Delays in the queue where supported, or a `run_at` column polled by a worker.
- A cron for periodic work, with a lock so replicas do not double-run.
- A maximum delay in the contract; a reminder 30 days out needs a scheduled table, not a queue.

## The metrics

- Depth and age, per queue and per class.
- Produce and consume rates.
- Failure rate by error class, and dead-letter count.
- Consumer lag and processing time percentiles.
- The number of in-flight messages and the concurrency limit.

Plot them together; a queue is understood as a balance, not as a single number.

## When to skip the queue

- The user needs the result now; do it synchronously with a timeout.
- The work is trivial; a queue adds latency and operations for nothing.
- The volume is tiny and the failure is harmless; a retry in the caller is enough.

A queue is justified by a real decoupling need, not by fashion.

## The async API

When work is queued, the API changes shape:

- `202 Accepted` with a job id.
- A status endpoint with states and progress.
- A callback or a poll, with `Retry-After`.
- Expiry for results.

(Chapter 30 of the integrations book has the full protocol.)

## The backlog budget

Decide, in advance, the maximum acceptable age:

- "Orders must be processed within 60 seconds."
- "Reports within 10 minutes."
- "Analytics within an hour."

Then alert at a fraction of it, so there is time to act. A backlog budget turns "the queue is big" into "we have 20 minutes before users notice".

:::practice "Measure the backlog"
1. Add a metric for queue age, not just depth.
2. Set a backlog budget per queue and alert at 50%.
3. Add a shedder for bulk work above a depth threshold.
4. Simulate a 30-minute consumer outage and drain safely.
5. Write the priority lanes and their consumers.
:::

:::resources
WATCH | Queues and backpressure — depth, age, and draining (search: backpressure queue backlog metrics priority lanes) | https://www.youtube.com/results?search_query=backpressure+queue+backlog+metrics+priority+lanes | explain age versus depth
READ | your queue's metrics documentation | — | find the age metric
:::

:::checklist
- Queues have a maximum depth and a backpressure signal.
- Alerts are on age, with a backlog budget per queue.
- Priority lanes separate critical work from bulk work.
- Draining after an outage is rate-limited and prioritised.
- Messages are idempotent, ordered per partition, with a dead letter.
