# Lab 2 — Contracts and idempotency

**4 hours · 19 hidden tests · pass 70**

Build `contracts.py`: stable error responses, an opaque cursor, bounded pagination, and an idempotency store that replays a stored response instead of re-running the work.

## Interface

```python
def error_response(code, message, field=None, retry_after=None) -> dict
def encode_cursor(value) -> str
def decode_cursor(cursor) -> str
def paginate(items, cursor=None, limit=20, max_limit=100) -> dict
def IdempotencyStore.execute(key, handler) -> dict
```

## Rules

- Error codes map to fixed statuses; unknown codes and empty messages raise. `rate_limited` requires a non-negative `retry_after` and emits the header.
- Cursors are URL-safe base64 of a JSON object `{"k": value}`, opaque to clients; malformed cursors raise.
- `paginate` rejects a non-list, a non-positive limit, and a limit above the maximum; returns `{items, next_cursor}` with `None` on the last page.
- Idempotency: the first call runs the handler and stores a copy; a repeat returns `replayed: True` with a copy. Handlers must return a dict.

## Tests check

Status mapping, body shape, unknown codes, rate-limit header, cursor round trip and opacity, malformed cursors, first/second/last pages, limit bounds, replay without re-execution, copy safety, and argument validation.

:::checklist
- Every error has a machine code a client can branch on.
- Cursors are stable under inserts (the tiebreaker is deterministic).
- A duplicate retry cannot create a second record.
:::
