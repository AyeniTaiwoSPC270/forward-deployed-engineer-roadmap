# Idempotency and batch contracts

> The moment a client retries, your API is being called twice. Design the write path so the second call is boring.

## The retry reality

Clients retry because:

- A timeout means "unknown", not "failed".
- Proxies and load balancers retry on connection errors.
- Users tap again when nothing happens.
- Mobile clients use an outbox that resends on reconnect.

So every write endpoint is called at least twice, sometimes with the same intent and sometimes by different paths. The contract must make both safe.

## The key, in the contract

```http
POST /v1/transfers
Idempotency-Key: 2f1c9b7a-...
Content-Type: application/json

{ "to": "acct_9", "amount_minor": 1250, "currency": "GBP" }
```

Server obligations:

1. Scope the key to the account and the endpoint path.
2. Store the request hash, the status, and the response body.
3. Return the same response for a repeat, with the same status.
4. Return `409` if the same key arrives with a different body.
5. Expire after a documented window.

Client obligations:

1. Generate the key before the first attempt, not on each retry.
2. Reuse it for every retry of the same logical request.
3. Use a new key for a genuinely new request.

The contract states both, because half the duplicates in the world come from a client that generates a key per attempt.

## What counts as a repeat

Be specific in the docs:

- Same key, same body: return the stored result.
- Same key, different body: `409`, with the original request id.
- Same key, after expiry: treated as new. Say so, so clients do not rely on indefinite memory.
- Same body, different key: a new request. Idempotency is per key, not per content.

## Natural keys as a backstop

Where a business key exists, enforce it:

- `POST /invoices` with `(tenant, invoice_number)` unique.
- `POST /visits` with `(site, date, technician)` unique.

Return `409` with the existing resource's id, so the client can treat it as success. Document the rule; a client that does not know will create a new number and try again.

## Batch endpoints

A batch is a contract of its own:

```json
POST /v1/items:batch
{ "items": [{ "id": "local_1", ... }, { "id": "local_2", ... }] }

200 OK
{
  "results": [
    { "id": "local_1", "status": 201, "resource_id": "itm_88" },
    { "id": "local_2", "status": 422, "error": { "code": "invalid_price" } }
  ]
}
```

Rules:

- **Per-item results**, always. A single status hides partial failure.
- **Per-item keys** or a batch key plus item ids, so a retry is safe per item.
- **A size limit** (100 or 500), documented.
- **Ordering**: define whether items are independent; if they are not, use separate requests.
- **Atomicity**: state whether the batch is all-or-nothing; usually it is not, and saying so prevents surprises.

An all-or-nothing batch is a transaction with a large lock. It is rarely worth it.

## Partial success and the client

The client must handle a mixed result:

- Apply the successes locally.
- Retry only the retryable failures, with the same item keys.
- Surface permanent failures to a human.
- Never resend the whole batch because one item failed, or you will duplicate the successes.

## Streaming and long batches

For very large imports:

- Accept the upload, return `202` with a job id.
- Report progress and per-row errors through a status endpoint.
- Cap the file size and the row count.
- Provide a downloadable error report.

(Chapter 30 of the integrations book covers the protocol in full.)

## The concurrency contract

- Every mutable resource carries a version.
- Updates send the version they read.
- Mismatch returns `409` with the current resource.
- Document whether `PUT` replaces the whole resource (and clears omitted fields) or merges.

The most common production bug in this area is a client that sends a partial `PUT` and clears a field it did not mean to touch. Use `PATCH` with explicit semantics, or `PUT` with required fields only.

## Deleting

- `DELETE` returns `204` whether or not the resource existed, so retries are safe.
- Deletes are soft where recovery matters; the contract says which.
- A delete that cascades is documented, with the entities affected.
- Bulk delete is a job, not a request.

## Proving it

Contract tests that every client can rely on:

- Same key twice: one resource, same body.
- Same key, different body: `409`.
- Batch with one invalid item: others succeed, one error.
- Update with a stale version: `409` and the current body.
- Delete twice: `204` both times.

If these are in the docs and the test suite, integration is mostly mechanical.

:::practice "Harden one write"
1. Add an idempotency key with a stored body hash and response.
2. Add a natural-key constraint as a backstop.
3. Build a batch endpoint with per-item results and limits.
4. Add a version check with a `409` body.
5. Write the five contract tests.
:::

:::resources
WATCH | Idempotency and batch contracts — keys, partial success, and versions (search: api idempotency key batch endpoint partial success design) | https://www.youtube.com/results?search_query=api+idempotency+key+batch+endpoint+partial+success+design | list the five server obligations
READ | Stripe's idempotency documentation | — | compare windows and errors
:::

:::checklist
- Every write accepts a key, with server and client obligations documented.
- Natural keys back up the idempotency key.
- Batch endpoints return per-item results, with a documented size limit.
- Updates carry a version and return `409` with the current resource.
- The five contract tests exist and pass.
