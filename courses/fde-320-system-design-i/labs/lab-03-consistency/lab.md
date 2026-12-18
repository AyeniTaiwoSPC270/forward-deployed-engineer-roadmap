# Lab 3 — Consistency tiers

**3 hours · 18 hidden tests · pass 70**

Build `consistency.py`: assign each data type a tier, decide whether a replica is fresh enough, keep reads monotonic, and choose the freshest healthy replica.

## Interface

```python
def tier_for(data_type) -> str          # strong | read_your_writes | eventual
def read_ok(lag_ms, max_stale_ms, requirement="eventual") -> bool
def monotonic_read(last_seen, replica_value) -> int
def choose_replica(replicas, max_stale_ms, requirement="eventual") -> dict | None
```

## Rules

- Known types only: balances and payments are strong; order status and profile are read-your-writes; feed, counts, and search are eventual. Unknown types raise.
- `strong` requires zero lag; the other tiers compare against `max_stale_ms`. Negative values and unknown requirements raise.
- `monotonic_read` returns the larger of the two values, so a read never goes backwards.
- `choose_replica` considers only healthy replicas that pass `read_ok`, then picks the lowest lag; `None` if none qualify.

## Tests check

Every tier, unknown types, all three requirements at the boundary, negative input, monotonic both directions and bool rejection, freshest selection, unhealthy skip, no-match, and a non-list argument.

:::checklist
- I named the tier per data type, not per system.
- I know what a user sees during a 30-second lag.
- Strong reads have a stated cost.
:::
