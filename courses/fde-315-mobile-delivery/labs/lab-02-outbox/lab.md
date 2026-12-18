# Lab 2 — The outbox

**5 hours · 16 hidden tests · pass 70**

Build `outbox.py`: a durable queue of pending writes with idempotency keys, ordered draining, retry limits, and dead-letter separation.

## Interface

```python
class Outbox:
    def enqueue(self, operation, payload, key) -> str
    def pending(self) -> list[dict]
    def dead(self) -> list[dict]
    def mark_sent(self, item_id) -> None
    def fail(self, item_id) -> None
    def drain(self, send, max_attempts=3) -> dict
```

## Rules

- Keys are unique; a duplicate raises. Pending rows carry `id`, `seq`, `operation`, `payload`, `key`, `attempts`, `status`.
- `drain` processes in sequence, calls `send(item)` which returns `ok`, `retry`, or `permanent`. `ok` marks sent; `permanent` marks failed; `retry` stops the drain to preserve order and increments attempts.
- When attempts reach `max_attempts`, the item is marked failed without another call.
- `pending` returns deep copies.
- `mark_sent`/`fail` on an unknown or non-pending item raises.

## Tests check

Enqueue and duplicates, ordering, transient stop, retry then success, permanent failure, max-attempt dead-lettering, explicit mark/fail, copy safety, key generation, and argument validation.

:::checklist
- The local write and the outbox insert happen in one transaction.
- The key is generated on the device and reused on retry.
- I killed the app mid-sync and got exactly one server mutation.
:::
