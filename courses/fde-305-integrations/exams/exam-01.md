# FDE-305 — Integrations

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. A is concepts, B is tracing, C is diagnosis, D is design. No computer, no notes.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Name the four things that cross an integration boundary. For each, give one incident caused by leaving it unspecified.

**A2.** Explain the OAuth 2.0 authorization-code flow with PKCE in five steps. What does PKCE prevent that `state` does not?

**A3.** Why must a webhook receiver verify the signature before parsing the JSON? What breaks if it re-serialises the body before verifying?

**A4.** Distinguish a timeout from a failed request. Why does the distinction change whether a retry is safe, and what must the operation have for a retry to be safe?

**A5.** Explain at-least-once delivery and exactly-once effects. Why is "exactly-once delivery" usually a marketing claim?

**A6.** A vendor returns 200 with a missing `currency` field. Name the failure class, why retries will not help, and the two defences from the book.

---

## Section B — Trace (25 marks)

**B1.** (5 marks) A retry policy uses full jitter with `base = 1 s`, `cap = 20 s`, and a seeded random source that yields 0.5 for every attempt. Compute the ceiling and the delay for attempts 0, 1, 2, 3, 4, and 5. At which attempt does the cap bind?

**B2.** (5 marks) Classify each response as retry, do not retry, or retry only with a new idempotency key. Give one sentence each.

| Response | Situation |
|---|---|
| 429, `Retry-After: 30` | rate limited |
| 409 | idempotency key reused with a different body |
| 422 | refund exceeds remaining balance |
| timeout after `POST /charges` | no response received |
| 503 | vendor maintenance |

**B3.** (5 marks) A queue has `visibility = 30`, `max_attempts = 3`. Trace the outcomes for this sequence and give the final `queued`, `inflight`, `dead` counts at t = 100.

- t=0: enqueue A
- t=0: receive A; no ack
- t=10: receive (what happens?)
- t=30: receive A; nack
- t=30: receive A; nack
- t=30: receive A; nack

**B4.** (5 marks) Current state for payment `pay_1` is `created = 100`. Events arrive in this order: `evt_a` (created 120), `evt_b` (created 90), `evt_a` again. Using claim-before-apply and a strict newer-than rule, state the result for each event and the final stored `created`.

**B5.** (5 marks) An access token expires at epoch 1,000. The refresh skew is 60 s. At which epoch does `is_expired` first return true? If a worker refreshes at 940 and a second worker refreshes at 941 with the same refresh token, what is the likely failure, and what is the fix?

---

## Section C — Diagnosis (25 marks)

For each, state the cause, the consequence, and the fix. 5 marks each.

**C1.** A webhook handler validates the signature, writes the event to the database, and returns 200 — but the database write is asynchronous, queued behind a worker that is 40 minutes behind. The vendor sees 200 and never retries. During a worker outage, 6,000 events are lost.

**C2.** A payment client times out after 2 seconds, retries three times immediately, and the customer is charged three times. The vendor confirms all three requests arrived.

**C3.** Two workers refresh the same OAuth refresh token at the same moment. One succeeds; the other receives `invalid_grant` and marks the integration as permanently broken. The next scheduled job fails.

**C4.** A malformed message enters a queue with unlimited retries. The consumer crashes on it every time, the queue age climbs, and healthy messages behind it are delayed for hours.

**C5.** An integration launches 50 parallel workers, each respecting a 10 requests/second limit. The vendor returns 429 for 80% of calls and threatens to suspend the account.

---

## Section D — Design (25 marks)

A logistics client wants you to integrate their warehouse system with a payment provider. The flow: create a payment when an order ships, receive `payment.succeeded` / `payment.failed` webhooks, refund on return, and reconcile daily. The client's warehouse posts about 4,000 orders a day, with a peak of 40 per minute. The payment provider offers REST with idempotency keys, signed webhooks, a sandbox, and a 99.9% SLA.

**D1.** (10 marks) Write the integration contract: the endpoints and direction, the idempotency key for each mutating call, the timeout and retry table, and the webhook verification and deduplication rules.

**D2.** (8 marks) Design the failure handling: what happens when the provider is slow, when a webhook is duplicated, when a refund times out, and when the daily reconciliation finds a mismatch. Name the queue, dead-letter, and alert for each.

**D3.** (7 marks) Write the handover checklist for the client's two engineers: the artefacts, the dashboard panels, the three drills they must perform, and the one thing you will explicitly tell them is not covered.

---

*End of paper. Total 100 marks. Pass 70.*
