# The transactional outbox

> A database write and a message send cannot be made atomic by trying harder. The outbox makes them atomic by writing one row and sending from it.

## The dual-write problem

The naive pattern is:

```ts
await db.insert(order);
await queue.publish({ type: 'order.created', id: order.id });   // can fail
```

Two failure windows:

- **Crash between them**: the order exists, no one is told.
- **Publish succeeds, transaction rolls back**: the message describes an order that does not exist.

Both happen in production, and both are hard to diagnose because each system looks fine on its own. Retrying helps only if the first write succeeded and the second did not, which you cannot tell after a crash.

The outbox removes the window by making the message part of the same transaction:

```ts
await db.transaction(async (tx) => {
  await tx.insert(order);
  await tx.insert(outbox, {
    id: uuid(), topic: 'order.created', payload: {...}, state: 'pending',
  });
});
```

Now either both exist or neither does. A separate relay publishes from the outbox.

## The relay

The relay reads unpublished rows and sends them, in order, with a claim so two relays do not send the same row:

```sql
with claimed as (
  select id from outbox
   where state = 'pending' and next_attempt_at <= now()
   order by created_at
   for update skip locked
   limit 50
)
update outbox o set state = 'sending', attempts = attempts + 1
  from claimed c where o.id = c.id
returning o.*;
```

Steps:

1. Claim a batch.
2. Publish to the queue or call the consumer.
3. On success, mark `sent` (or delete after a retention window).
4. On failure, set `next_attempt_at` with backoff.
5. On repeated failure, dead-letter and alert.

A common variant is a relay that publishes and waits for an acknowledgement from the broker, which is the only way to know the message is durable in the queue.

## At-least-once, again

The relay can crash after publishing and before marking sent. The message is then published twice.

That is fine, because the consumer is idempotent by message id (Chapter 8). The outbox guarantees at-least-once delivery; the consumer guarantees one effect. Together they give the property people loosely call exactly-once.

If the consumer is not idempotent, the outbox does not save you. That is the coupling most teams miss.

## Ordering

Publish in `created_at` order, one relay per topic, to keep per-entity order. If you run several relays in parallel, partition by entity id so one entity's messages go to one partition.

Cross-entity ordering is usually unnecessary; if it is necessary, the design has a shared invariant that should be enforced in the database, not by message order.

## Cleanup and volume

The outbox grows. Manage it:

- Delete or archive `sent` rows after a retention window (a day or a week).
- Index on `(state, next_attempt_at)` so the claim query stays fast.
- Watch the depth and the age of the oldest pending row; both are metrics (Chapter 18).
- Partition or archive at high volume; a table with 50 million rows and no index is an outage waiting.

## Outbox versus event sourcing

They are related and not the same:

- **Outbox**: a delivery mechanism. The state is the entity; the message is a notification.
- **Event sourcing**: the events are the state, and the entity is derived.

Most integrations need the outbox only. Event sourcing is a bigger commitment: versioning events, replaying, migrating projections. Choose it when the audit trail and temporal queries are the product, not because delivery is hard.

## The inbox side

Symmetry helps: an inbound event is written to an `inbox` table with a unique id before processing, then processed by a worker. That gives you:

- Deduplication on receipt.
- A record of every event, for support.
- A retryable, inspectable backlog.

The inbox and the outbox together make the boundary explicit: everything crossing is stored, and can be replayed.

## When the outbox is not enough

- **Very high throughput**: a relay adds latency; consider a log-based broker with transactional produce.
- **Multiple consumers with different needs**: publish to a topic, let each consumer keep its own inbox.
- **Read-your-writes requirements**: the user must see the effect immediately; write the entity locally and update the UI, not wait for the message.

## Testing the outbox

- Commit, kill before relay, restart: message sent once.
- Commit, relay publishes, crash before marking: message sent twice, consumer applies once.
- Consumer down for an hour: backlog drains in order after recovery.
- Poison message: dead-lettered after N attempts with the error preserved.
- Relay with two instances: no duplicate sends of a claimed row.

Lab 5 is built on this shape, with a visibility queue and hidden tests.

:::practice "Build the relay"
1. Add an `outbox` table and write the message in the same transaction as the entity.
2. Claim with `for update skip locked` and a batch size.
3. Publish, then mark sent; on failure, set a backoff time.
4. Add a dead-letter state and a depth metric.
5. Kill the relay between publish and mark, and prove the consumer applies once.
:::

:::resources
WATCH | The transactional outbox — atomic writes and the relay (search: transactional outbox pattern relay implementation) | https://www.youtube.com/results?search_query=transactional+outbox+pattern+relay+implementation | draw the dual-write window
READ | microservices.io, "Transactional outbox" | — | compare with your publish code
:::

:::checklist
- The entity write and the outbox row commit in one transaction.
- A relay claims rows safely and publishes in order.
- Consumers are idempotent, so at-least-once is safe.
- The outbox is cleaned up and monitored for age and depth.
- Inbound events use an inbox with a unique id before processing.
