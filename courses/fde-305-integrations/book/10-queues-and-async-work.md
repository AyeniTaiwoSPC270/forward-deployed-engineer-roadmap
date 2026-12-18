# Queues and async work

> A queue turns a request into a promise: work will happen, later, once. Keeping that promise requires visibility timeouts, dead letters, and a consumer that can be killed at any moment.

## When to put work on a queue

Queue the work when at least one is true:

- It takes longer than a request should (email, PDF, third-party call, image processing).
- It can fail and be retried without the user waiting.
- It spikes: a bulk import, a nightly sync, a webhook flood.
- It must survive a deploy or a crash.

Do not queue what the user needs in the response, and do not queue to avoid designing the failure path. A queue moves the failure, it does not remove it.

## The anatomy

A minimal durable queue needs four things:

1. **A message store**: SQS, RabbitMQ, Redis streams, or a database table.
2. **A producer** that writes the message in the same transaction as the state change it describes (the outbox pattern).
3. **A consumer** that claims a message, processes it, and acknowledges.
4. **A dead-letter queue** for messages that fail permanently.

The database-as-queue option is legitimate and often the best starting point: one less system, transactional with the data, and easy to inspect. It stops being enough at high throughput or when you need many independent consumers.

## Visibility timeout

The consumer claims a message; the queue hides it for a period. If the consumer dies, the message becomes visible again after the timeout.

Choosing the timeout:

- **Too short**: another consumer starts the same work while the first is still running — duplicate execution.
- **Too long**: a crash leaves the message invisible for minutes or hours.

Set it to roughly the p99 processing time plus margin, and extend it (heartbeat) for long jobs. A job that takes 30 seconds with a 10-second visibility timeout will be processed three times.

## Delivery semantics

- **At most once**: may lose work. Rarely acceptable.
- **At least once**: may duplicate. The normal choice.
- **Exactly once**: a property of an end-to-end system, not a queue. You approximate it with idempotent consumers.

So the consumer must be idempotent (Chapter 8), and the ack must happen after the effect commits, not before.

## The consume loop

```ts
while (running) {
  const msg = await queue.receive({ max: 10, visibility: 30 });
  await Promise.all(msg.map(async (m) => {
    try {
      await handle(m);           // idempotent by message id
      await queue.ack(m);
    } catch (e) {
      await queue.nack(m, { retry: isRetryable(e) });
    }
  }));
}
```

Requirements:

- **Backpressure**: limit concurrency; an unbounded `Promise.all` becomes a memory spike.
- **Graceful shutdown**: stop receiving, finish in-flight, then exit. A deploy that kills work mid-flight causes redelivery storms.
- **Poison messages**: a message that always fails must go to the dead letter after N attempts, not loop forever.
- **Per-message timeout**: kill a handler that hangs, rather than losing the consumer.

## Ordering

Most queues order within a partition or a group, not globally. Use that:

- **Partition by entity id** so messages for one order stay in order.
- **One consumer per partition** where ordering matters; parallelise across partitions.
- **Avoid global ordering**; it caps throughput and is rarely needed.

If the business needs strict global order, you have a single-threaded system disguised as a queue, and you should say so.

## Dead letters are a product surface

A dead-letter queue is not a bin. It needs:

- A reason for each message, stored with it.
- A view for an operator: count, oldest, top error.
- A replay action that is safe (idempotent).
- An alert when the depth grows or the oldest is older than an hour.
- A retention policy, so the queue does not grow forever.

Dead letters that nobody watches are silent data loss with extra steps.

## Scheduled and delayed work

Some work must happen later: a reminder in 24 hours, a retry in an hour, a nightly sync. Options:

- **Delayed messages** where the queue supports them.
- **A scheduled table** with `run_at`, polled by a worker with `for update skip locked`.
- **A cron job** for periodic tasks, with a lock so two replicas do not both run it.

The scheduled table is the most portable and the easiest to inspect. Include a `status` and an `attempts` column, and treat it exactly like a queue.

## Queues and the database

The transactional outbox is the reliable way to publish a message that matches a database change:

1. In one transaction, write the entity and the `outbox` row.
2. A relay reads unpublished rows and sends them to the queue.
3. Mark them published, or delete them after a retention window.

This eliminates the "database committed, message lost" failure, which is otherwise extremely common. Chapter 12 covers the relay and the failure modes.

## Capacity and cost

- Measure **throughput** and **oldest message age**, not just queue depth.
- Autoscale consumers on age, not on CPU; a queue backs up while CPU looks idle.
- Cap concurrency per downstream dependency; a queue that scales to 500 workers will overwhelm a vendor's API.
- Watch the cost: some queues charge per request, and polling every 100 ms is expensive at scale.

## Testing queues

- Kill the consumer mid-processing and confirm redelivery and idempotency.
- Send a poison message and confirm the dead-letter path.
- Pause the consumer and confirm the backlog is visible.
- Replay a dead-lettered message and confirm no duplicate effect.
- Run a graceful shutdown and confirm no message is lost.

:::practice "Build a queue with a dead letter"
1. Use a database table as the queue, with `state` and `attempts`.
2. Implement claim, process, ack, and nack with a visibility timeout.
3. Add a dead-letter state after three attempts and a replay action.
4. Kill the consumer mid-processing and confirm correct redelivery.
5. Add a metric for the age of the oldest message.
:::

:::resources
WATCH | Queues and async work — visibility, dead letters, and ordering (search: message queue visibility timeout dead letter queue patterns) | https://www.youtube.com/results?search_query=message+queue+visibility+timeout+dead+letter+queue+patterns | explain the visibility timeout
READ | your queue's documentation on delivery semantics | — | write the ack placement
:::

:::checklist
- Work is queued only where a delay is acceptable.
- Messages are produced in the same transaction as the state change.
- Visibility timeout matches p99 processing, with heartbeats for long jobs.
- Dead letters are visible, alerted, and replayable.
- Consumers have backpressure, graceful shutdown, and per-message timeouts.
