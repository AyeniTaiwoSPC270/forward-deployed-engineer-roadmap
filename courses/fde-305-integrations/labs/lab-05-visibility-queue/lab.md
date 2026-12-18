# Lab 5 — Visibility-timeout queue

**5 hours · 17 hidden tests · pass 70**

Build `queue.py`: an in-memory queue with visibility timeouts, delivery attempts, ack/nack, dead-lettering, and stats.

## Interface

```python
class Queue:
    def __init__(self, visibility=30, max_attempts=3)
    def enqueue(self, payload, now=0, key=None) -> str
    def receive(self, now) -> dict | None
    def ack(self, message_id) -> None
    def nack(self, message_id) -> str        # "requeued" | "dead"
    def extend(self, message_id, now) -> None
    def stats(self, now) -> dict
```

## Rules

- `receive` returns the first message whose `visible_at <= now`, marks it in flight, increments `attempts`, and hides it until `now + visibility`.
- A visibility timeout expiry makes the message deliverable again (at-least-once).
- `ack` deletes an in-flight message; unknown or not-in-flight raises.
- `nack` requeues immediately, or moves to `dead` when attempts reached `max_attempts`.
- `extend` resets the visibility deadline for a long job.
- `stats` returns `queued`, `inflight`, `dead`, `oldest_visible_age`.
- Constructor validates positive visibility and attempts; booleans rejected.

## Tests check

Enqueue ids, receive/attempt counts, visibility expiry, ack, nack requeue and dead-letter at the cap, dead attempts preserved, extend, stats, key preservation, and constructor validation.

:::checklist
- Processing is idempotent because redelivery is guaranteed.
- Visibility exceeds p99 processing time.
- The dead-letter queue has an owner and an alert.
:::
