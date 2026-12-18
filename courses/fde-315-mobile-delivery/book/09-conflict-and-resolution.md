# Conflict and resolution

> Two devices, one record, no shared clock. A conflict policy is not a technical detail you add later; it is a product decision that determines whose work survives.

## How conflicts appear

Offline-first systems create conflicts on purpose: that is what letting people work without a network means. The common shapes:

- **Field vs office.** A technician edits a job note offline; a dispatcher reassigns the job.
- **Two technicians.** Both update the same inspection from different sites.
- **Retry after reconnect.** A queued update arrives after a newer one.
- **Long offline window.** A phone returns after three days with 40 queued edits.

A conflict exists whenever a write is based on a version that is no longer current. Without a version check, the danger is not an error but a silent overwrite, which is worse because nobody notices.

## Four policies, choose per field

There is no universal answer. There are four defensible policies, and the right one depends on what the field means:

| Policy | Rule | Use for |
|---|---|---|
| Last write wins | newest `updated_at` wins | cosmetic fields, drafts |
| Server wins | reject the client change, refetch | status, assignment, pricing |
| Client wins | accept the client change and bump version | personal notes |
| Merge | field-level merge, then human | forms with independent fields |

Last write wins is the most common and the most dangerous, because "newest" depends on device clocks, which users change and phones drift. If you use it, the timestamp must come from the server on receipt, or the comparison must use a server-issued sequence.

Server wins is right for anything with authority: a job's status, who owns it, what it costs. The technician's note is not authority; the dispatcher's assignment is.

## Optimistic concurrency in practice

The mechanism is small and it works:

1. Every record carries a `version` integer, incremented by the server on each accepted write.
2. The client sends the version it read.
3. The server updates only if the versions match.
4. No match means `409 Conflict` with the current server record in the body.

```json
HTTP/1.1 409 Conflict
{ "error": "version_conflict",
  "current": { "id": "i_88", "notes": "Site closed early", "version": 7 } }
```

The client now has three options: overwrite with the current version, merge, or surface the conflict. Each is a product decision with a different UI.

## The conflict screen

Most conflicts should not reach the user. Those that do need a screen that makes the choice obvious:

- Show both versions side by side, labelled with who and when.
- Show only the fields that differ.
- Offer "keep mine", "keep theirs", or edit into a third version.
- Never silently pick one and hide that a choice was made.
- Preserve the losing version in an audit log, so it can be recovered.

For a field app, the best conflicts are prevented rather than resolved: make the fields independent (a note and a status do not share a row version), so that two edits to different fields do not collide at all.

## Field-level merge

If two devices edit different fields of the same record, a record-level version check produces a needless conflict. A field-level merge avoids it:

```json
{ "base": 3,
  "changes": { "notes": "Panel replaced", "photo_ids": ["p9"] } }
```

The server applies only the changed fields, checks each field's own version, and returns the merged record. The cost is complexity: you need a per-field version or a last-write timestamp per field, and you need to decide what "merge" means for arrays and nested objects.

The rule of thumb: use field-level merge for forms with independent inputs, and record-level versions for anything with invariants across fields (a total must equal the sum of lines).

## Time is not a version

Device clocks are unreliable: wrong time zone, manually changed, drifting, or reset after a battery change. Never order writes by client timestamp without a server-issued sequence.

Patterns that survive bad clocks:

- **Server sequence:** the server stamps each accepted write with a monotonic sequence, and clients compare sequences.
- **Lamport or hybrid clocks:** a counter carried with the record, incremented on write, with a tiebreaker on device id.
- **Server-assigned `updated_at` plus a version integer:** simple, and enough for most products.

Use client time for display ("edited 2 hours ago") and never for ordering.

## Deletions and tombstones

A delete must propagate, or the record returns from another device's stale sync. A hard delete makes that impossible, because there is nothing left to sync.

Use tombstones:

- Set `deleted_at` instead of removing the row.
- Include tombstones in the delta sync for a window longer than the longest offline period.
- Purge tombstones after that window on the server, and force a full resync for clients that have been away longer.
- Make a delete idempotent: deleting an already-deleted record is success.

The purge window is a real number you must state: "tombstones are kept for 30 days; a device offline longer than 30 days will do a full refresh."

## The policy document

Write the policy down before the build, per entity and per field. It becomes the test plan.

| Entity | Field | Policy | Conflict UI |
|---|---|---|---|
| inspection | notes | merge | none |
| inspection | status | server wins | banner on submit |
| job | assignee | server wins | banner |
| job | completion_note | client wins | none |
| contact | phone | last write wins | none |

That table is short, and it answers the questions that otherwise arrive as production bugs.

:::practice "Make a conflict happen"
1. Add a `version` column and a server-side compare-and-set update.
2. Create a conflict: edit the same record on two devices, both offline.
3. Return `409` with the current record and log it.
4. Build one conflict screen showing both versions and the differing fields.
5. Write the per-field policy table for your app.
:::

:::resources
WATCH | Conflicts and resolution — versions, merges, and tombstones (search: offline first conflict resolution last write wins versioning) | https://www.youtube.com/results?search_query=offline+first+conflict+resolution+last+write+wins+versioning | list the four policies
READ | the chapter's policy table once more after the video | — | fill it in for your entities
:::

:::checklist
- Every synced record has a server-issued version, and writes compare it.
- The policy per field is written down, not decided at random.
- Conflicts that reach the user show the difference and preserve both versions.
- Ordering never depends on device clocks.
- Deletes are tombstones, with a stated retention window.
