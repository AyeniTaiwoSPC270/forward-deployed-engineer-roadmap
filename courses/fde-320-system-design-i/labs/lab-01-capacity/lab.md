# Lab 1 — Capacity arithmetic

**3 hours · 17 hidden tests · pass 70**

Build `capacity.py`: peak QPS, Little's law, storage with indexes and replication, the queueing penalty on latency, and instance count with headroom.

## Interface

```python
def peak_qps(dau, actions_per_user, peak_factor=4.0, seconds=86400.0) -> float
def concurrency(qps, latency_ms) -> float
def storage_bytes(rows_per_day, bytes_per_row, days, replication=3, index_overhead=0.4) -> int
def utilisation_latency(base_ms, utilisation) -> float
def instances_needed(qps, per_instance_qps, headroom=0.6) -> int
```

## Rules

- Every argument validated; booleans rejected; positive values only where stated.
- `peak_qps` = `dau × actions ÷ seconds × peak_factor`, rounded to 2 decimals.
- `concurrency` = `qps × latency_ms ÷ 1000` (Little's law).
- `storage_bytes` = rows × bytes × days × (1 + index overhead) × replication, floored to int.
- `utilisation_latency` = `base ÷ (1 − u)`, with `0 < u < 1`.
- `instances_needed` = ceil(qps ÷ (per_instance × headroom)), at least 1.

## Tests check

The default and explicit peak factors, validation of each argument, Little's law at two scales, storage with and without overhead, the 70% and 10% queueing penalty, the instance ceiling, and headroom bounds.

:::checklist
- I wrote the units next to every number.
- I stated the first resource to run out.
- I know the utilisation I am planning for, not just the peak.
:::
