# Lab 6 — Growth, rotation, RPO and the backup chain

**3 hours · 28 hidden tests · pass 70**

Build `retention.py`: project when a disk fills, size a rotation policy, compute an RPO, check a backup chain for the two failures that ruin restores, and list the backups a restore actually needs.

## Interface

```python
def growth_per_day(used_before, used_after, days) -> float
def days_until_full(used, total, growth_per_day_value) -> float | None
def project_bytes(used, growth, days) -> int
def full_date(used, total, growth, start) -> date | None
def rotated_size(file_bytes_per_day, days, compress_ratio=0.1) -> int
def rpo_minutes(interval_minutes, max_lag_minutes=0) -> int
def chain_problems(full_age_days, incrementals, max_chain_days) -> list
def restore_chain(backups, target) -> list
```

## Rules

- Growth is `(after - before) / days`; a decrease raises, because a shrinking disk is not a forecast.
- `days_until_full` returns `0.0` when the disk is already full and `None` when growth is zero.
- `rotated_size` is `bytes_per_day * days * compress_ratio`; the ratio is in `[0, 1]`.
- `rpo_minutes` is the backup interval plus the maximum replication lag.
- `chain_problems` reports a full backup older than the limit, an incremental older than the backup before it, and a chain with no incrementals.
- `restore_chain` sorts the backups, keeps those at or before the target, takes the last full and everything after it, and returns the ids oldest first. No full backup before the target raises.

## Why this lab exists

"Backups are on" is not a restore plan. The two silent killers are a chain whose full backup has aged out and a restore that needs a file nobody kept. Both are arithmetic, and both are cheap to check.

## Tests check

Growth arithmetic and its two rejections, days until full in three states, projection, the projected date including the never case, rotation size with and without compression, a bad ratio, RPO with and without lag, four chain cases, restore selection across two fulls, ISO timestamps, a naive target, no full, nothing before the target, and an invalid kind.

:::checklist
- I can state the RPO and RTO of the systems I run.
- I know which full backup my last restore would have used.
- I have measured a restore, not just scheduled one.
:::
