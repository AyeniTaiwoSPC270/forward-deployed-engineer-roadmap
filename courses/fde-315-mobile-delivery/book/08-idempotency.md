# Idempotency

> Duplicate orders, double charges, two inspections for one visit: every one of these is an idempotency bug, and every one is preventable with a key and a server that respects it.

## The duplicates come from ordinary events

A mobile app on a weak network produces duplicates without any user doing anything wrong:

- The request succeeds, the response is lost, the client retries.
- The user taps twice because the button did not react in 300 ms.
- The process is killed after the write reached the server but before the local queue was cleared.
- Two drains run because a foreground event and a network event overlapped.
- The user reinstalls and the outbox is restored from a backup.

None of these are rare. On a lossy network with a 15 s timeout, a lost response is common. That is why the design assumption is "every write will be sent at least twice".

## At-least-once delivery, effectively-once result

The transport gives you at-least-once. The server must convert that into an effectively-once result. The mechanism is a key that is stable across retries:

```http
POST /v1/inspections
Idempotency-Key: 8f14e45f-ea3a-4b0f-9f4a-6c2f0c1b7a11
Content-Type: application/json

{ "site_id": "s_204", "notes": "...", "base_version": 3 }
```

The server keeps a record of the key and its result for a window — a day is typical, a week for field apps where a phone may be out of signal for days. On a repeat, it returns the stored response with the same status code, without reapplying the write.

```sql
-- server side
create table idempotency_keys (
  key        text primary key,
  account_id text not null,
  request_hash text not null,  -- catch key reuse with a different body
  status     integer,
  response   text,
  created_at timestamptz not null default now()
);
```

Two details that separate a correct implementation from a plausible one:

- **Scope the key to the account.** A key from another tenant must not return someone else's data.
- **Hash the request body.** If the same key arrives with a different payload, that is a client bug; return `409`, do not silently return the first result.

## Where the key is generated

On the device, once, when the user acts — not when the request is sent. If the key is generated at send time, every retry has a new key and the duplicates return.

The key belongs in the outbox row, created in the same transaction as the local write. It must survive a restart, a reinstall restore, and a queue replay. Lab 2 covers the case where the same key is reused after the local row is resumed.

Use a UUID v4 or a ULID. Do not derive the key from content like a hash of the form, because two genuinely identical inspections on the same day are legitimate and would collapse into one.

## Idempotency for updates and deletes

Creates are the easy case. Updates need one more idea: the version.

```sql
update inspections
   set notes = $1, version = version + 1
 where id = $2 and version = $3;   -- base_version from the client
```

If zero rows match, the client's base is stale. That is a conflict, covered in the next chapter. The important part: an update replayed with the same key returns the earlier result, and an update replayed with a new key but a stale version returns `409` instead of overwriting.

Deletes are naturally idempotent if the server treats "already gone" as success. Return `204` for both, or the client will retry a delete forever.

## The UI's part

The client must not create the duplicates the server is then asked to prevent:

- **Disable the control on press**, before the async work starts.
- **Do not use the network result to re-enable it**; re-enable when the local write commits.
- **Show the row immediately** with a pending marker, so the user sees their action was recorded.
- **Do not allow a second identical submit** while the first is pending; instead offer "add another" which creates a genuinely distinct record.
- **Guard against double navigation events**: a fast double tap on a list row can mount a screen twice.

These are small details, and together they remove most duplicate reports before they exist.

## Reconciliation, when prevention is not enough

Some duplicates will reach the server anyway: a restored backup, a queue replayed by hand, an old client version. Provide a reconciliation path:

- A unique constraint on a natural key where one exists (site + date + technician).
- A report of probable duplicates for an operator to merge.
- A merge operation that keeps the newer edits and re-points references.
- Never a bulk delete of "duplicates" by a script without a dry run.

A forward deployed engineer should be able to say: "the system accepts duplicate submissions, and here is the constraint that stops them, plus the report that finds the ones that slipped through."

## Timeouts and the dangerous retry

The failure that creates duplicates is a timeout after the server committed. The client cannot distinguish it from a timeout before commit. Therefore:

- Never retry a write that lacks a key.
- Prefer the outbox for all writes, so retries are deliberate and keyed.
- If a write must be synchronous (a payment authorisation), use the provider's idempotency support and pass a key.
- Log the key with the request so support can trace one user action end to end.

:::practice "Prove the key works"
1. Add `Idempotency-Key` to one write and store it in the outbox row.
2. Send the same request twice with the same key and check the database has one row.
3. Send the same key with a modified body and confirm you get a conflict.
4. Kill the app between commit and response, relaunch, and confirm one server row.
5. Simulate a double tap on a save button and confirm one write.
:::

:::resources
WATCH | Idempotency in practice — keys, retries, and duplicate prevention (search: idempotency key api design retries duplicates) | https://www.youtube.com/results?search_query=idempotency+key+api+design+retries+duplicates | explain why the key is created on device
READ | Stripe API documentation, "Idempotent requests" | — | compare with your design
:::

:::checklist
- Every write carries a key generated on the device at the moment of user action.
- The server stores the key with the result, scoped to the account, and hashes the body.
- The UI cannot submit the same write twice.
- Updates use a version and return a conflict, not a silent overwrite.
- There is a duplicate report and a merge path for the cases that slip through.
