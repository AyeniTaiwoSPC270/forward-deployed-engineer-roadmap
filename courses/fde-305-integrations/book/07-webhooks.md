# Webhooks

> A webhook is an HTTP request you did not ask for, arriving at a time you did not choose, from a system that will retry it. It is the hardest simple thing in integrations.

## The shape of the problem

A vendor sends `POST /webhooks/orders` with a JSON body whenever an order changes. Your endpoint must:

1. Prove the request really came from the vendor.
2. Reject replays and stale deliveries.
3. Handle duplicates, because delivery is at least once.
4. Respond quickly, before the vendor times out.
5. Do the work reliably, even if it fails after responding.
6. Recover events that never arrived.

An endpoint that only does step 1 is a demo. Production needs all six.

## Receiving: the fast path

Vendors time out in seconds — typically 5 to 30. Your endpoint must acknowledge fast:

```ts
app.post('/webhooks/vendor', async (req, res) => {
  const raw = req.rawBody;                        // exact bytes, not re-serialised
  if (!verifySignature(raw, req.headers, secret)) return res.status(401).end();
  const event = parse(raw);
  if (!event) return res.status(400).end();
  await events.insertIfAbsent(event);             // durable, idempotent
  res.status(200).end();                          // acknowledge before processing
});
```

The insert is the work: write the event to a store, keyed by the vendor's event id. The processing happens in a worker (Chapter 11). Anything slow in the request path becomes a timeout, a retry, and a duplicate.

## Verifying the signature

Most vendors sign the raw body with HMAC-SHA256:

```text
signed_payload = timestamp + "." + raw_body
signature = hex(hmac_sha256(secret, signed_payload))
```

Verification rules that matter:

- **Use the raw bytes.** Re-serialising JSON changes whitespace and key order, and the signature will not match.
- **Check the timestamp** against a tolerance (five minutes is typical) to stop replays of old, valid requests.
- **Compare in constant time** (`crypto.timingSafeEqual`), not `===`.
- **Support two secrets** for rotation (Chapter 4).
- **Log the event id, never the signature or the secret.**

If the vendor signs only the body and not the timestamp, a captured request can be replayed forever. Store the event ids you have processed, so a replay is a no-op.

## Idempotency on receipt

A unique constraint is the simplest correct implementation:

```sql
create table webhook_events (
  id           text primary key,   -- vendor event id
  type         text not null,
  payload      jsonb not null,
  received_at  timestamptz not null default now(),
  processed_at timestamptz,
  attempts     integer not null default 0,
  state        text not null default 'pending'
);
```

`insert ... on conflict do nothing` makes a duplicate delivery a no-op, and the worker only sees each event once. If the vendor has no stable event id, derive one from the fields that identify the event (type, object id, version) and accept the risk of collapsing two genuinely distinct events.

## Ordering is not guaranteed

Vendors may deliver `order.updated` before `order.created`, or send two updates out of order. Design for it:

- **Never trust arrival order.** Use the object's version or `updated_at` from the payload, and ignore an event older than what you have applied.
- **Store the version you applied** per object, so a stale event is a no-op.
- **Fetch on demand when needed.** For critical writes, use the event as a signal and fetch the current state from the vendor's API.
- **Do not require a create before an update.** Upsert, and treat a missing parent as a retry-later case.

The fetch-on-signal pattern is often more robust than trusting the payload, at the cost of an extra API call and rate-limit pressure.

## Responding: what the status codes mean

- **2xx**: accepted. The vendor stops retrying. Send this only after the event is durably stored.
- **4xx** (other than 408/429): the vendor may or may not retry; usually it treats this as a permanent failure and stops. Use it only for genuinely invalid requests, and alert, because the event is now lost.
- **5xx**: retry. Correct for a transient failure before you have stored the event.
- **429**: too many requests; include `Retry-After` if the vendor respects it.

Never return `200` and then drop the event because processing failed. That is silent data loss. Store, acknowledge, process, and if processing fails repeatedly, dead-letter and alert.

## Security beyond the signature

- **Allowlist the vendor's IPs** if they publish ranges, as a second signal.
- **Rate limit the endpoint** so a flood cannot exhaust the worker pool.
- **Validate the content type and size**; reject a 50 MB body early.
- **Never execute payload content**: no URLs fetched, no templates rendered, no shell.
- **Scope the event to a tenant**: a valid signature from a shared vendor secret still needs the tenant check (Chapter 3).

## The operational surface

A webhook integration needs a page, not just an endpoint:

- Events received, processed, failed, dead-lettered, by type.
- Lag: time from receipt to processed, p95.
- Signature failures, which often indicate a misconfigured secret or an attack.
- A list of recent failures with the payload and the error, redacted.
- A "replay" action for a dead-lettered event.

Without this, "the webhook is not working" costs an hour of log archaeology.

## Testing webhooks

Three layers:

1. **Unit**: signature verification with good, bad, stale, and replayed requests.
2. **Integration**: the full path with a fake sender, including a duplicate and a slow handler.
3. **Manual**: a real delivery from the vendor's sandbox, into a staging endpoint.

The vendor's "send test event" button is not a test. Build a sender that can replay, duplicate, and reorder.

:::practice "Build a real receiver"
1. Verify an HMAC signature over the raw body, with a timestamp tolerance.
2. Store events with a unique id and acknowledge before processing.
3. Write a worker that processes each event once and records the result.
4. Send the same event five times and confirm one effect.
5. Build a list of failed events with a replay action.
:::

:::resources
WATCH | Webhooks — signatures, idempotency, and ordering (search: webhook signature verification idempotency retries best practices) | https://www.youtube.com/results?search_query=webhook+signature+verification+idempotency+retries+best+practices | list the six steps
READ | Stripe documentation, "Webhooks best practices" | — | compare your status codes
:::

:::checklist
- Signatures are verified over the raw body, in constant time, with a timestamp window.
- Events are stored durably and acknowledged before processing.
- A unique constraint makes duplicates a no-op.
- Ordering is never assumed; versions are compared before applying.
- Failed events are visible and replayable.
