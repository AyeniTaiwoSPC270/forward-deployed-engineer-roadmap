# Sync design

> Sync is a protocol, not a function. It has a version, an ordering, a failure model, and a contract with the server that must be written down before either side is coded.

## What sync has to do

For each entity, sync must answer four questions:

1. What changed on the server since I last looked?
2. What has this device changed that the server has not seen?
3. How do the two sets reconcile?
4. What happens when one of those steps fails halfway?

Most home-made sync answers only the first, partially, and then discovers the rest in production.

## Pull: deltas with a cursor

Never pull everything. Pull changes since a cursor:

```http
GET /v1/sync/orders?since=eyJ2Ijo3LCJ0IjoiMjAyNy0wOC0xMlQwOToxMiJ9
200 OK
{ "changes": [ ... ], "next": "...", "more": true }
```

Design points:

- **Cursor is opaque** and server-generated. Do not build it from client time.
- **Changes include updates and tombstones**, ordered by a server sequence, not by `updated_at` alone (ties happen).
- **Pages are bounded** (say 200 records) and the response says whether more remain.
- **The client applies a page and stores the cursor in the same transaction.** Otherwise a crash replays or skips a page.
- **Full resync is supported**: if the cursor is too old or invalid, the server says "full", and the client rebuilds. This is not an error path; it is a normal path for a device that has been off for a month.

Snapshot-then-delta is the pattern for first sync: fetch a snapshot with a cursor, then apply deltas from that cursor.

## Push: the outbox, ordered and keyed

Push is the outbox from Chapter 7, with two additions for sync:

- **A push batch endpoint** reduces round trips: send up to 20 outbox rows in one request. The response is per row, so one failure does not fail the batch.
- **A per-entity sequence** ensures the server sees a create before its update, even in a batch.

Batch endpoints need care: a partial success must be reported per item, never as a single status code. "207-style" per-item results, or a list of accepted and rejected keys.

## The order of operations

A sync pass has a fixed order, and getting it wrong produces flicker or lost edits:

1. Push local writes first, so the server has the user's work before it returns changes.
2. Pull deltas, applying them to the database.
3. Push again if the pull produced conflicts to resolve.
4. Update the cursor and the last-sync time.
5. Emit a completion event the UI listens to.

Pushing first matters because a pull can overwrite a local edit that has not been sent. If you must pull first, protect local pending rows from being overwritten by comparing `sync_state`.

## Applying deltas safely

An apply is a transaction per page, not per record. Inside:

- Upsert by id.
- Skip or merge rows that are locally pending: the user's unsent work wins until it lands, subject to the conflict policy.
- Apply tombstones as soft deletes.
- Store the new cursor.

If the apply fails, roll back the page and keep the old cursor. A half-applied page is how a client ends up with 20 records and a cursor that says 40.

Also handle the case where a delta references a record the client has never seen (a child of a parent outside the window). Either include parents in the payload or allow orphan rows until the next pass; never crash on a missing foreign key.

## Sync triggers and budgets

Sync is expensive. Trigger it deliberately:

- On launch, after the local paint.
- On foreground, if the last sync is older than a threshold.
- On network regain, with a debounce.
- On a user pull-to-refresh.
- In a background task, if the platform allows it (see Chapter 14).

Add a minimum interval (say 30 seconds) so foreground events do not cause a sync storm, and a maximum batch size so one pass does not run for ten minutes on 3G.

## Progress, cancellation, and resumption

A sync can take minutes on a weak link. It must be:

- **Resumable**: cursors and outbox state make the next pass continue, not restart.
- **Cancellable**: a user switching accounts must not apply another account's data.
- **Observable**: a small status with phase ("sending 3 of 12", "receiving changes").
- **Scoped to the account**: every request carries the session, and a session change aborts the pass and clears the local database for the previous account.

That last item is a security bug waiting to happen. When a user signs out, delete their local data, their media cache, and their outbox.

## Testing sync

Build a fake server that can:

- Return pages with `more: true`, then fail.
- Return a tombstone for a record the client has.
- Return a conflict on a pushed row.
- Return an invalid cursor and demand a full resync.
- Delay a response past the client timeout.

Then run the matrix with the app killed at each step. A sync implementation that has not been tested against a kill is not tested.

:::practice "Write the protocol"
1. Document the pull endpoint: cursor format, page size, tombstones, full resync.
2. Document the push batch: per-item results, ordering, key handling.
3. Implement push then pull, with the cursor stored in the same transaction as the page.
4. Add a "full resync" path and test it with a cleared local database.
5. Kill the app during a page apply and confirm no data loss and no duplicate apply.
:::

:::resources
WATCH | Sync design — cursors, deltas, and resumable passes (search: mobile sync protocol delta sync cursor design) | https://www.youtube.com/results?search_query=mobile+sync+protocol+delta+sync+cursor+design | write the four sync questions
READ | the chapter's order of operations once more after the video | — | check push-before-pull in your code
:::

:::checklist
- Pull uses an opaque cursor and bounded pages, applied with the cursor in one transaction.
- Changes include tombstones and are ordered by a server sequence.
- Push is batched with per-item results and per-entity ordering.
- Sync is resumable, cancellable, and scoped to the account.
- Full resync is a supported path, and the client is tested against a kill.
