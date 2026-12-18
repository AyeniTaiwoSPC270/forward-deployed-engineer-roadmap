# The outbox

> The outbox is the single most important table in an offline app. It holds every write the user made that the server has not yet confirmed, and it is the only thing standing between a lost connection and lost work.

## Why a queue and not a retry

A naive approach retries the failed request in memory. It works until the app is killed, the phone reboots, or the user puts the phone in a pocket for an hour. Then the write is gone, and the user believes it succeeded because the UI said so.

The outbox makes the write durable before it is sent:

1. The user saves. In one transaction, write the entity change locally and insert an outbox row with a unique idempotency key.
2. The UI updates immediately from local data, marked pending.
3. A drain loop picks up pending rows in order, sends them, and marks them done.
4. If the process dies, the row is still there on next launch.

The user's work is safe at step 1, not at step 3. That is the whole point.

## The row

```sql
create table outbox (
  id              text primary key,   -- uuid v4, the idempotency key
  entity          text not null,      -- 'inspection'
  entity_id       text not null,
  op              text not null,      -- create | update | delete
  payload         text not null,      -- json, the full desired state
  base_version    integer,            -- server version the edit was based on
  attempts        integer not null default 0,
  next_attempt_at text not null,
  state           text not null,      -- pending | sending | dead
  last_error      text,
  created_at      text not null
);
```

Design notes:

- **The key is created on the device**, before the first send. It is sent as `Idempotency-Key`. If the same key arrives twice, the server returns the first result.
- **Payload is the desired state**, not a delta. Full state is easier to replay and to reconcile than a patch that assumed a version.
- **`base_version`** enables the server to reject a write based on stale data, which turns a silent overwrite into a conflict you can resolve.
- **`state = dead`** is a dead-letter state. A row that has failed permanently must not block the queue forever, and must be visible to the user.

## Ordering

Ordering is the subtle part. Two rules handle most cases:

1. **Per entity, in order.** Writes to the same record must apply in the order the user made them. A create then an update must not arrive reversed.
2. **Across entities, any order** is usually fine, and parallel sending improves throughput.

Implement ordering with a monotonically increasing sequence per entity, and a drain that takes the lowest pending row per entity, not the oldest globally. If you serialise everything, one stuck upload blocks every other write.

A common failure: the user creates a record offline, the create fails with a 4xx, and subsequent updates for the same record are dead-lettered because the create never landed. Handle this explicitly: a failed create marks dependent updates as blocked and tells the user, rather than sending updates for a record the server does not have.

## The drain loop

The loop is deliberately boring:

```ts
async function drain() {
  if (draining) return;              // one drain at a time, per process
  draining = true;
  try {
    while (true) {
      const row = await nextReadyRow();   // pending, due, lowest per entity
      if (!row) break;
      await attempt(row);
    }
  } finally {
    draining = false;
  }
}
```

Requirements around it:

- **Single flight.** Use a mutex, not a timer, or two drains will send the same row.
- **Trigger on four events**: app foreground, network regained, after a local write, and a periodic background task.
- **Respect `next_attempt_at`** so backoff is durable across restarts.
- **Mark `sending` before the request, and reset stale `sending` rows on launch**, because a crash mid-send leaves the row stuck.
- **Cap attempts** at a sensible number, then dead-letter and tell the user.

The stale `sending` reset is easy to forget and produces a queue that silently stops after one crash.

## Success, failure, and the third case

Three outcomes, three behaviours:

- **Confirmed.** Mark the row done, apply the server's canonical version to the local entity, clear the pending flag. Do this in one transaction.
- **Rejected (4xx that is not 408/429).** The write will never succeed. Dead-letter it, revert the local change or mark it failed, and show the user why.
- **Unknown (timeout, 5xx, no network).** This is the dangerous one. The server may have applied the write. Keep the row, schedule a retry, and let the server deduplicate by key. Never treat a timeout as a failure at the data layer.

The third case is why the key exists. Without it, a timeout plus a retry is a duplicate order, and the client's finance team finds it.

## Progress and honesty

The user must be able to see the queue. A small sync indicator with three numbers is enough: pending, sending, failed. Tap it to see the failed items and retry.

Do not hide failures. An outbox that silently drops rows is worse than one that shows "1 item failed to send — tap for details", because the first produces a support ticket a week later and the second produces a tap.

## Testing the outbox

Test it like a state machine, with a fake server:

- Save, kill the process before drain, relaunch: the row sends exactly once.
- Save, server returns 200, response lost, retry: the server sees one row (dedupe works).
- Save, server returns 422: the row dead-letters and the UI shows the error.
- Ten saves to one entity while offline: they send in order and the final state matches.
- Ten saves to ten entities: they send concurrently and none are lost.
- Clock moves backwards: backoff still works.

Lab 2 builds exactly this, with 18 tests. Do it before you need it in a client project.

:::practice "Build the smallest correct outbox"
1. Add an `outbox` table with the columns above.
2. Make one screen's save write entity and outbox in one transaction.
3. Write a drain loop with single flight, ordered per entity, capped retries.
4. Kill the app mid-drain and confirm the row resumes exactly once.
5. Show pending and failed counts in the UI, with a retry action.
:::

:::resources
WATCH | The outbox pattern — durability, ordering, and idempotency (search: transactional outbox pattern idempotency key explained) | https://www.youtube.com/results?search_query=transactional+outbox+pattern+idempotency+key+explained | draw the save and drain sequence
READ | the chapter's schema once more after the video | — | add `base_version` to your table
:::

:::checklist
- The entity write and outbox row commit in one transaction.
- Every row carries a device-generated idempotency key.
- Drain is single-flight, ordered per entity, with durable backoff.
- Stale `sending` rows reset on launch.
- Failed rows are dead-lettered and visible to the user.
