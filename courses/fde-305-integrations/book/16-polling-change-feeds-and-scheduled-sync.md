# Polling, change feeds, and scheduled sync

> Webhooks are a gift, not a guarantee. Every integration needs a way to learn what it missed, and that is what polling is for.

## Why polling remains necessary

- Webhooks get lost, especially during your deploy or a vendor incident.
- Some vendors offer no webhooks and never will.
- Some events are aggregated and never emitted individually.
- Reconciliation needs a full comparison occasionally, regardless of events.

The mature design uses webhooks for latency and polling for correctness. The webhook says "something changed"; the poll guarantees nothing was missed.

## The four polling strategies

**Full scan.** Fetch everything, compare, apply differences. Simple, expensive, and the only option for some vendors. Use with a schedule and paging.

**Changed-since.** The vendor exposes `updated_at` or a version, and you ask for records changed after your cursor. The common case. Beware of clock skew and of records updated during your fetch.

**Cursor or token.** The vendor returns an opaque cursor for the next page or the next change set. The best case, because ordering is the vendor's responsibility.

**Log or feed.** A change-data-capture stream, an audit log, or a table of revisions. Highest fidelity, and the most work to consume.

For each, keep the cursor durably, advance it only after the data is committed, and support a full resync when the cursor is invalid.

## The changed-since trap

`GET /items?updated_since=T` misses items updated during the request, and double-counts items at the boundary. Mitigations:

- **Overlap the window** by a minute or two, and make the apply idempotent.
- **Use a high-water mark from the data**, not from your clock: take the maximum `updated_at` seen, and start the next poll from slightly before it.
- **Ask the vendor for a cursor** where possible; it is designed to avoid this.
- **Handle equal timestamps**: paginate by `(updated_at, id)` rather than `updated_at` alone, or you will loop on a page boundary.

The last one is a classic infinite loop: two records with the same timestamp, page size one, and the poll never advances.

## Scheduling

- **Interval**: each entity has a natural freshness. Stock every five minutes, invoices hourly, catalogues nightly.
- **Jitter**: spread polls so they do not align across tenants.
- **Backoff on failure**, with a cap.
- **Skip if still running**: a poll that overlaps the previous one creates duplicates and load.
- **Respect business hours** where latency does not matter; the nighttime load is cheaper.

Implement a lock per job (`run once at a time`), and a heartbeat so a stuck run does not permanently block the schedule.

## Rate limits and polling

Polling competes with interactive traffic for the same quota (Chapter 13):

- Give polling its own budget and key where possible.
- Prefer one larger page to many small calls.
- Use `fields` to fetch only what you need.
- Never poll faster than the vendor's freshness; asking every second for data that changes hourly is waste.

## Idempotent apply

A poll re-delivers data you may already have. The apply must be idempotent:

- Upsert by id, with a version comparison.
- Skip if the incoming version is not newer.
- Record the cursor in the same transaction as the apply.
- Handle deletions with tombstones, or a full scan with a diff.

If the apply is not idempotent, the second poll doubles something, and the bug appears only after a retry.

## Detecting missed events

Reconciliation is the safety net (Chapter 17), but a cheap version runs every poll:

- Compare a count and a checksum of recent records.
- If the vendor's count differs from yours by more than a threshold, trigger a deeper sync.
- Track the gap between the newest event received and the newest record available; a growing gap means lost webhooks.

That gap metric is often the first sign that a webhook endpoint is silently failing.

## Long-running syncs and restarts

A sync over a million records cannot finish in one run:

- Checkpoint after each page, with the cursor and counts.
- Resume from the checkpoint on restart.
- A max runtime per run, so the job yields and schedules a continuation.
- A visible progress indicator for the operator.

Never rely on holding state in memory across a run; a deploy will take it away.

## Testing polls

- Page boundary with equal timestamps: no loop, no missed records.
- Record updated during the page: the overlap catches it.
- Cursor invalid: a full resync path works.
- Poll overlap: the lock prevents a second run.
- Failure mid-page: the cursor does not advance and the page is re-applied idempotently.

:::practice "Build a safe poll"
1. Implement changed-since polling with an overlapping window.
2. Store the cursor in the same transaction as the applied page.
3. Add a lock and a heartbeat so runs cannot overlap.
4. Add a gap metric between newest event and newest record.
5. Handle an invalid cursor with a full resync.
:::

:::resources
WATCH | Polling and change feeds — cursors, overlap, and resync (search: api polling incremental sync cursor design) | https://www.youtube.com/results?search_query=api+polling+incremental+sync+cursor+design | list four polling strategies
READ | your vendor's sync documentation | — | find the cursor semantics
:::

:::checklist
- Polling complements webhooks and reconciles what events miss.
- The strategy is chosen deliberately, with a durable cursor.
- Windows overlap, and the apply is idempotent.
- Jobs are locked, jittered, and back off on failure.
- A cursor gap metric detects lost webhooks.
