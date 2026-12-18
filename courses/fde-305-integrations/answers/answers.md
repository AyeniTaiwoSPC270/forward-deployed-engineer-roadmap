# FDE-305 — Answer book

Model answers for E05. Arithmetic is shown; marks in Section D are for decisions a client could actually operate.

---

## Section A — Concepts

### A1

- **Identity** — who is calling and with what scope. Unspecified: a shared API key with full scopes leaks and one integration can delete another's data.
- **Data** — schema, version, and authoritative source. Unspecified: a renamed field silently nulls a column and the nightly report is wrong for a week.
- **Intent** — what the caller meant, including whether a repeat is a new request. Unspecified: a retry double-charges a customer.
- **Failure** — how each side learns the other did not act. Unspecified: the vendor returns 200, your write fails, and nobody reconciles.

### A2

1. Generate a random `code_verifier`; compute `code_challenge = BASE64URL(SHA256(verifier))`.
2. Redirect to the authorization endpoint with `client_id`, `redirect_uri`, `scope`, `state`, `code_challenge`, and `S256`.
3. The provider authenticates the user and redirects back with `code` and the same `state`; verify `state`.
4. Exchange the code at the token endpoint, sending the `code_verifier`.
5. The provider hashes the verifier and compares it to the challenge; on match it issues tokens.

PKCE prevents an attacker who intercepts the authorization code from exchanging it, because they lack the verifier. `state` only proves the callback belongs to the request you started (CSRF); it does not protect the code exchange.

### A3

The signature covers the exact bytes the vendor signed. Parsing first means an attacker can send a body your parser accepts but the signature covers different content, or a duplicate key that changes meaning. Re-serialising changes whitespace, key order, and number formatting, so the recomputed digest no longer matches and every valid webhook is rejected (or, worse, verification is skipped). Capture the raw body, verify, then parse.

### A4

A timeout means no response was received; the server may have processed the request successfully, failed, or never seen it. A failed request (connection refused, 4xx) is a known outcome. A retry after a timeout can duplicate the side effect, so it is safe only when the operation is idempotent — an idempotency key the server enforces, or a state check that proves the first attempt did not commit.

### A5

At-least-once means every message is delivered one or more times; duplicates are normal. Exactly-once *effects* means the side effect happens once even if the message is delivered repeatedly, achieved with an idempotency key and a transactional write. Exactly-once delivery cannot be guaranteed end-to-end across a network: the acknowledgement can be lost after the work is done, so the sender must retry. Brokers that claim it are usually providing exactly-once within their own boundary, not across yours.

### A6

The failure class is **silent corruption / schema drift**. Retries return the same well-formed 200 with the field still missing, so they add load without changing the outcome. Defences: (1) validate required fields at the edge and reject with a specific error and correlation id; (2) reconcile against the vendor's records (or a schema check) so a missing field is detected as a mismatch rather than trusted.

---

## Section B — Trace

### B1

Ceiling = `min(20, 1 × 2^attempt)`; delay = `0.5 × ceiling`.

| Attempt | Ceiling | Delay |
|---|---|---|
| 0 | 1 | 0.5 s |
| 1 | 2 | 1 s |
| 2 | 4 | 2 s |
| 3 | 8 | 4 s |
| 4 | 16 | 8 s |
| 5 | 20 | 10 s |

The cap binds at attempt 5 (2⁵ = 32 > 20). Total wait across attempts 0–5 is 25.5 s.

### B2

| Response | Decision | Reason |
|---|---|---|
| 429 + `Retry-After: 30` | Retry after 30 s | Honour the header; immediate retries worsen the limit |
| 409, key reused with different body | Do not retry; fix the key or body | The server is telling you the request is ambiguous; retrying unchanged repeats it |
| 422, refund exceeds balance | Do not retry | Deterministic business-rule failure; recompute the balance |
| Timeout after `POST /charges` | Retry only with the same idempotency key | Outcome unknown; the key makes the repeat harmless |
| 503 | Retry with backoff | Transient; cap attempts and respect the retry budget |

### B3

- t=0: A enqueued, visible; receive → attempt 1, invisible until 30.
- t=10: nothing visible → `None`.
- t=30: visibility expired → receive again, attempt 2.
- nack at t=30 → requeued, visible immediately.
- receive → attempt 3; nack → attempts reached max → **dead**.
- receive at t=30 after that → `None`.

Final at t=100: `queued = 0`, `inflight = 0`, `dead = 1`.

### B4

- `evt_a` (120): newer than 100 → processed; stored `created = 120`.
- `evt_b` (90): not newer → treated as stale, no state change (release any claim).
- `evt_a` again: claim fails → duplicate, no side effect.

Final stored `created = 120`; one side effect for `evt_a`.

### B5

`is_expired` first returns true when `now >= 1000 − 60 = 940`. At 939 it is false; at 940 it is true.

The race: refresh-token rotation invalidates the old token after the first refresh. The second worker presents the now-invalid token and receives `invalid_grant`. The fix: single-flight refresh (a lock or a single refresher process), refresh before the skew (for example at 900), store the new token atomically, and treat `invalid_grant` as a signal to reload the stored token rather than marking the integration permanently broken.

---

## Section C — Diagnosis

### C1

**Cause.** The handler acknowledges before the event is durably recorded. The 200 means "accepted", not "persisted"; a crash or worker outage loses whatever was still in memory.

**Consequence.** 6,000 events are lost with no retry, because the vendor believes delivery succeeded. Reconciliation will find the gap days later.

**Fix.** Write the raw event and the idempotency record synchronously in the same transaction before returning 200 (or push to a durable queue with a confirmed write). Make the database write the acknowledgement boundary, not an async side effect. Add a reconciliation job for the window.

### C2

**Cause.** The retry treated a timeout as a failure and retried a non-idempotent charge immediately, with no idempotency key.

**Consequence.** Three charges, a refund case, and a customer who no longer trusts the integration.

**Fix.** Send an idempotency key on every charge; on timeout, query the charge by key before retrying; use exponential backoff, not immediate retries. Test the timeout path with a fake server that records requests.

### C3

**Cause.** Concurrent refresh with a rotating refresh token. Both workers read the same token; the first rotates it; the second presents the invalidated one.

**Consequence.** One worker marks the integration broken, and subsequent jobs fail even though a valid token exists.

**Fix.** Single-flight the refresh (distributed lock keyed by integration), store tokens atomically (compare-and-swap), refresh earlier with a skew, and on `invalid_grant` reload the stored token once before declaring failure. Never log the token.

### C4

**Cause.** No maximum delivery count and no dead-letter queue. The poison message is redelivered forever and blocks the partition or the consumer.

**Consequence.** Queue age grows, healthy messages are delayed for hours, and the consumer spends its capacity crashing.

**Fix.** Cap attempts (for example 3), move to a DLQ with the payload, error, and attempt history, alert on DLQ depth, and fix or discard the message. Add validation at the edge so malformed payloads never enter the queue.

### C5

**Cause.** The rate limit is per account, not per worker. Fifty workers each doing 10 req/s attempt 500 req/s against a 10 req/s limit.

**Consequence.** 429s, retries that amplify load, and a suspension threat. The integration is now a risk to the client's account.

**Fix.** A shared token bucket keyed by the vendor's limit (not per process), honour `Retry-After`, reduce concurrency to match the quota, and queue work rather than parallelising harder. Request a quota increase with measured demand if genuinely needed.

---

## Section D — Design

### D1 — Integration contract

**Endpoints**

| Direction | Call | Purpose |
|---|---|---|
| Outbound | `POST /v1/payments` | Create a payment when an order ships |
| Outbound | `POST /v1/payments/{id}/refunds` | Refund on return |
| Inbound | `POST /webhooks/payments` | `payment.succeeded`, `payment.failed` |
| Outbound | `GET /v1/payments?from=&to=` | Daily reconciliation |

**Idempotency keys**

- Create payment: `order_id` (one payment per order). Store the key with the order before the call.
- Refund: `return_id`; a partial refund uses `return_id:line_id` if the provider allows multiple refunds.
- Webhook processing: the provider's event id.

**Timeouts and retries**

| Call | Timeout | Retries | On timeout |
|---|---|---|---|
| Create payment | 2 s | 3, exponential 0.5/1/2 s, full jitter | Query by idempotency key before retrying |
| Refund | 3 s | 3, same policy | Query by key; never blind retry |
| Webhook ack | 5 s total | none — the provider retries | Return 5xx only after durable write fails |
| Reconciliation | 60 s per page | 2 | Alert; do not block the daily job |

Retry only 408/429/5xx and timeouts; never 4xx. Honour `Retry-After`.

**Webhook verification**

Verify `HMAC-SHA256(secret, timestamp + "." + raw_body)` in constant time, reject timestamps older than five minutes, and store event ids for at least the tolerance window. Claim the id before applying; return 200 only after the durable write; duplicates return 200 without reapplying. Out-of-order events are compared by `created` and stale ones ignored.

### D2 — Failure handling

- **Provider slow:** per-call timeouts; circuit breaker opens after five consecutive failures for 60 s; create-payment requests queue for retry and the order shows "payment pending" rather than failing. Alert on p95 > 1 s and on breaker open.
- **Duplicate webhook:** idempotency table on event id; duplicate returns 200 and is counted. Alert if duplicates exceed 5% (vendor or our ack is unhealthy).
- **Refund timeout:** do not retry blindly; query by refund key. If unknown, place on a `refund-unknown` queue with a 15-minute delayed retry and page the on-call after two unknowns. Reconciliation resolves the final state.
- **Reconciliation mismatch:** write to a `reconciliation-mismatch` table with order id, provider id, amounts, and status; alert on any mismatch older than one day; a human resolves, and every resolution adds a test or a check.
- **Queues:** `payments-to-create` (max 5 attempts, DLQ), `webhooks-to-apply` (max 3, DLQ), `refunds-unknown` (delayed, DLQ). Every DLQ has an owner and an alert on depth > 0 for 10 minutes.

### D3 — Handover

**Artefacts:** integration contract (D1), runbook with the five common failures, dashboard, access inventory, decision records (provider choice, queue semantics), reconciliation procedure, known-issues list.

**Dashboard panels:** provider latency p50/p95/p99, error rate by class, webhook received/processed/duplicate/failed, queue depth and oldest age, DLQ depth, idempotency conflicts, breaker state, reconciliation mismatches, rate-limit headroom. Vendor status link at the top.

**Three drills:** (1) replay a duplicate and a stale-signature webhook and show the logs; (2) force a provider timeout and demonstrate the key-based recovery without a double charge; (3) run reconciliation with an injected mismatch and resolve it.

**Explicitly not covered:** the provider's exact retry window and the reconciliation lag (currently up to 24 hours). The client must monitor mismatches daily and escalate to the provider for anything older than the window; we will not be available to interpret it.
