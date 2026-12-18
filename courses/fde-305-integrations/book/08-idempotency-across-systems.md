# Idempotency across systems

> A retry is a promise that the same request can arrive twice. Idempotency is how you keep that promise when the second copy lands on a different service, five minutes later, after a restart.

## The two failures that need it

- **Lost response**: the server committed, the client never learned it.
- **Repeated request**: a retry, a redelivery, a duplicate webhook, a user tapping twice.

Both are normal on any network. Without idempotency, both produce duplicates in the data, and the client notices at month end when the invoices do not reconcile.

## Three places to enforce it

Idempotency can live at more than one layer, and mature integrations use several:

1. **At the edge**: a request key on the API, stored with the response.
2. **In the handler**: a natural unique constraint in the database (order number, external id, date plus site).
3. **In the workflow**: a state machine that refuses to perform a completed step twice.

The edge handles the general case; the constraint handles the case where the key was missing or the request came from another path; the state machine handles multi-step operations.

## The idempotency key, again

```http
POST /v1/payments
Idempotency-Key: 0b5f5f0e-9a13-4c1f-8c2a-4f4b7a1e9d22
```

Server behaviour:

- Store the key with the account, a hash of the request, the status, and the response.
- On a repeat with the same hash, return the stored response, including the same status code.
- On a repeat with a different hash, return `409` — the client has a bug.
- Expire keys after a window appropriate to the retry horizon (24 hours to 7 days).
- Scope the key to the account and the endpoint; never allow cross-tenant lookup.

The hash check is the part people skip, and it is the part that catches a client reusing a key by mistake.

## Natural keys

Where a natural key exists, use a unique constraint as the last line of defence:

- `(tenant_id, external_order_id)` for an imported order.
- `(invoice_number, tenant_id)` for an invoice.
- `(site_id, visit_date, technician_id)` for a visit.

A unique violation then means "already done", and the handler treats it as success rather than an error. That single decision removes a large class of duplicate bugs, including those from paths that bypass the key.

## Multi-step operations

Real operations are rarely one insert. A payment authorisation, a capture, and a receipt are three calls. If the process dies between them, the retry must resume, not restart.

Patterns:

- **A workflow row** with a state (`authorised`, `captured`, `receipted`), advanced step by step, with each step idempotent by its own key (`payment:<id>:capture`).
- **A saga** with compensating actions for steps that must be undone.
- **A two-phase commit** only if the systems support it, which they usually do not.

The rule: every step has an identity, and repeating a step with the same identity is safe.

## Idempotency across a message queue

Queues deliver at least once, so the consumer must be idempotent. Options:

- **Deduplicate on a message id** in a table, with a unique constraint, inside the same transaction as the effect.
- **Make the effect naturally idempotent**: an upsert, a set rather than an increment, a delete by id.
- **Track a processed offset** per partition, and skip anything at or before it.

The transactional placement matters: the dedupe record and the effect must commit together, or a crash between them reintroduces the duplicate.

## Increments and counters

Some operations are not naturally idempotent: `balance = balance + 10`. A retry adds twice.

Fixes, in order of preference:

1. **Store the event, not the delta**: `insert into ledger(entry_id, amount)`, and derive the balance by sum. Duplicate entry ids are rejected by the constraint.
2. **Conditional update**: `update ... where version = ?`, so a replay finds the version already advanced.
3. **A processed-events table** checked in the same transaction.

Ledger-style storage is the standard answer for money, stock, and counts, and it gives an audit trail as a bonus.

## Timeouts and the unknown outcome

The dangerous case is a timeout after commit. The client cannot tell "not applied" from "applied, response lost".

- Always retry with the same key.
- Never generate a new key on retry; that is the bug that produces duplicates.
- For very long operations, return `202` with a status URL, and let the client poll.
- Log the key at every step so support can trace one logical operation through the logs.

## Proving it

A short test suite covers the important cases:

- Same key, same body, twice: one effect, same response.
- Same key, different body: `409`.
- Different keys, same natural key: one record, second rejected or merged.
- Timeout after commit, then retry: one effect.
- Consumer crash after effect, before ack: one effect after redelivery.

These five tests are the evidence that a payment integration is safe, and they are cheap.

:::practice "Make a payment safe"
1. Add an idempotency key to one write, stored with the response hash.
2. Add a unique constraint on the natural key.
3. Split a two-step operation into keyed steps with a workflow row.
4. Run the five tests above against a fake database.
5. Log the key at every step and trace one operation end to end.
:::

:::resources
WATCH | Idempotency across systems — keys, natural keys, and workflows (search: idempotency key design distributed systems exactly once) | https://www.youtube.com/results?search_query=idempotency+key+design+distributed+systems+exactly+once | explain the timeout-after-commit case
READ | your payment provider's idempotency documentation | — | check your retry code
:::

:::checklist
- Writes accept an idempotency key, stored with a body hash and the response.
- Natural keys have unique constraints as a second line of defence.
- Multi-step operations are keyed per step and resume, not restart.
- Counters are stored as events, not increments.
- The five idempotency tests exist and pass.
