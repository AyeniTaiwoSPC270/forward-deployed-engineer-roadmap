# Lab 3 — Idempotent webhook events

**4 hours · 20 hidden tests · pass 70**

Build `events.py`: validation, an event store with claim/release, a handler that processes each event once, ordering helpers, and deduplication.

## Interface

```python
class EventStore:
    def claim(self, event_id) -> bool
    def release(self, event_id) -> None
    def seen(self, event_id) -> bool
    def __len__(self) -> int

def validate(event) -> None
def handle(event, store, apply) -> str      # "processed" | "duplicate"
def is_newer(event, current_created) -> bool
def latest_per_key(events) -> dict[str, dict]
def dedupe(events) -> list[dict]
```

## Rules

- Event requires non-empty string `id` and `type`, integer `created` (booleans rejected), and `data` as a dict when present.
- `handle` validates, claims the id, applies, and releases the claim if `apply` raises. A failed claim returns `"duplicate"` without calling `apply`.
- `is_newer` is strict `>`.
- `latest_per_key` uses `key` or `data.id`, keeps the greatest `created`, and raises when neither exists.
- `dedupe` keeps the first occurrence, preserving order.

## Tests check

Validation of each field, duplicate delivery, claim release after failure, store semantics, non-store and non-callable rejection, newer/stale ordering, latest-per-key, and dedupe order.

:::checklist
- The side effect happens after the claim and the claim is released on failure.
- I test concurrent duplicates, not just sequential ones.
- I keep the raw payload for replay.
:::
