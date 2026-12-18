# FDE-410 · Answer Key

## `Q1` (10 × 1)

1. Running it twice leaves the same state; use `INSERT ... ON CONFLICT DO NOTHING/UPDATE`, a merge on a natural key, or delete-then-insert for the partition.
2. Full refresh rebuilds everything (correct for small tables or after logic changes); incremental processes only new/changed rows (cheap, needs a watermark and late-data handling).
3. A marker of how far you have processed (a timestamp or id); if it moves backwards or is reset, rows are either reprocessed (duplicates) or skipped.
4. It defines what one row means; mixed grain means aggregates double-count or silently drop detail.
5. Fact: events and measures, one row per event. Dimension: descriptive attributes. Measures live in facts.
6. Any four: uniqueness (duplicate keys), not-null (missing required), referential (orphans), accepted values (bad enums), freshness (stale data), row-count/volume (silent drop).
7. It converts a visible failure into invisible missing data — the pipeline reports success while losing rows.
8. An event arriving after its date's aggregate was computed; the daily number must be recalculated or the aggregate must be append/upsert based.
9. So you can test the logic on fixtures without a network, a source system, or a schedule — and so the transform can be re-run independently.
10. A retry without a dedupe key, or a watermark that was not persisted (so the run started from the beginning).

---

## `E1` (15)

1. **(6)** 3 for the mechanism (retry re-inserts because there is no unique key / no upsert), 3 for the fix (unique constraint + `ON CONFLICT`, or idempotency key).
2. **(6)** 3 for finding it, 3 for detection (row-count reconciliation vs source, a `quarantine` table with the parse failures, and a volume test that fails the run when the drop exceeds a threshold).
3. **(3)** A reconciliation metric: source rows vs loaded rows per run, alerted on a delta.

**Total 15.** Below 10 → redo `L1` before `P1`.
