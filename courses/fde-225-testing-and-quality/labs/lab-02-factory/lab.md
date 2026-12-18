# Lab 2 — A factory that cannot produce nonsense

**4 hours · 28 hidden tests · pass 70**

## Goal

Build `factory.py`: deterministic test data with valid defaults, overrides that state only what a test cares about, and validation that refuses to build a record the domain would reject. The hidden tests treat your factory as production code — because it is: every test in a project depends on it.

## Required interface

A module, imported by the hidden tests.

```python
class FrozenClock:
    def __init__(self, start: str = "2027-01-01T00:00:00Z"): ...
    def now(self) -> str: ...
    def advance(self, seconds: int) -> str: ...

def reset() -> None
def make_order(**overrides) -> dict
def make_orders(n: int, **overrides) -> list[dict]
def make_ticket(**overrides) -> dict
```

### `make_order`

Default result, exactly:

```json
{
  "id": "o-1",
  "status": "draft",
  "currency": "USD",
  "items": [{"sku": "A-1", "qty": 1, "unit_cents": 500}],
  "total_cents": 500,
  "created_at": "2027-01-01T00:00:00Z"
}
```

- `total_cents` is always recomputed as `sum(qty * unit_cents)` after overrides; it is derived and cannot be overridden.
- `id` is `o-1`, `o-2`, … across the process; `reset()` restarts at 1 and resets the clock.
- `created_at` comes from the module clock; each `make_order` advances it by 60 seconds after use.
- `status` must be one of `draft`, `paid`, `shipped`, `cancelled`.
- `currency` must be one of `USD`, `EUR`, `GBP`.
- Each item must have `sku` (non-empty string), `qty` (integer ≥ 1), `unit_cents` (integer ≥ 0).

### `make_orders`

Returns `n` orders, each built in sequence (so ids increment and `created_at` advances). `n < 0` raises `ValueError("n must be >= 0")`. Overrides apply to every record.

### `make_ticket`

Default:

```json
{"id": "t-1", "status": "open", "priority": "normal", "assignee_id": null, "created_at": "..."}
```

`status` in `open`, `waiting`, `closed`; `priority` in `low`, `normal`, `high`, `urgent`.

### Errors

Every validation failure raises `ValueError` with a message naming the field and the offending value:

- `unknown field: 'foo'`
- `derived field: 'total_cents'`
- `invalid status: 'lost'`
- `invalid qty: 0`
- `invalid unit_cents: -1`
- `empty sku`

### Determinism

Two calls with the same overrides and a `reset()` in between must produce byte-identical output. `advance(-1)` raises `ValueError`. Returned structures must be independent — mutating one must not affect the next `make_order()`.

## What the hidden tests check

- The default record, key by key.
- `total_cents` from multiple items, and recomputation when `items` is overridden.
- Ids increment, are unique across kinds (`o-` and `t-` counters are separate), and restart on `reset()`.
- `created_at` advances 60 s per order; the clock is frozen otherwise.
- Every validation error above, with its exact message.
- Unknown and derived overrides are rejected.
- `make_orders(0)` is `[]`; `make_orders(3)` has three distinct ids; `make_orders(-1)` raises.
- Mutating a returned dict does not leak into the next record.
- `reset()` makes output reproducible.

:::terminal
$ python -c "import factory; print(factory.make_order(status='paid')['total_cents'])"
$ python -m pytest tests/ -q
:::
