# Marking guide — E05

100 marks · pass 70. Section A 25, B 25, C 25, D 25.

## Bands

| Band | Mark | Descriptor |
|---|---|---|
| Distinction | 85–100 | Contract a client could operate; failure paths have owners and alerts; names the residual risk without prompting. |
| Merit | 70–84 | Correct mechanisms, one missing timeout or a vague reconciliation. |
| Pass | 55–69 | Recognises duplicates and retries but fixes them with "add more retries"; no idempotency key. |
| Fail | below 55 | Describes the happy path; retries a non-idempotent charge; no webhook verification. |

## Section A

- **A1** 2 for the four categories, 3 for four distinct incidents. Incidents that repeat the same failure score 2.
- **A2** 3 for the five steps including the verifier at exchange, 1 for PKCE preventing code interception, 1 for the `state` distinction.
- **A3** 2 for raw bytes, 2 for re-serialisation changing whitespace/order, 1 for the practical consequence.
- **A4** 2 for the ambiguity, 2 for idempotency, 1 for the state-check alternative.
- **A5** 2 for each semantics, 1 for why exactly-once delivery is impossible end-to-end.
- **A6** 2 for silent corruption, 1 for why retries fail, 2 for validation + reconciliation.

## Section B

- **B1** 3 for the six delays, 1 for the ceiling row, 1 for identifying attempt 5 as the cap. No cap identified: −1.
- **B2** 1 per row, with the idempotency-key nuance on the timeout and 409. Blind "retry" on 422 or 409: 0 for that row.
- **B3** 3 for the attempt trace, 1 for the t=10 no-op, 1 for the final counts. Missing the visibility expiry: cap at 2.
- **B4** 2 for evt_a processed, 1 for evt_b stale, 1 for duplicate, 1 for final 120. Processing evt_b out of order: 0 for the ordering marks.
- **B5** 2 for 940, 2 for the rotation race, 1 for single-flight/atomic store. "Retry refresh" without rotation awareness: 1.

## Section C

Each 5: 2 cause, 1 consequence, 2 fix. Fixes that add retries without addressing idempotency or durability score at most 1.

- **C1** Must identify ack-before-durable-write. "Use a queue" alone is not enough unless the ack is after a confirmed write.
- **C2** Must name the missing idempotency key. "Add backoff" only: 2.
- **C3** Must name rotating refresh tokens and concurrency; fix must single-flight or compare-and-swap.
- **C4** Must name unbounded retries/poison message and require a DLQ with an owner and alert.
- **C5** Must identify per-account vs per-worker limits; fix must share the bucket or reduce concurrency. "Add retries" is wrong and scores 0 for the fix.

## Section D

- **D1** 10: endpoints and directions 2, idempotency keys for create/refund/webhook 3, timeout/retry table 3, webhook verify + dedupe 2. A retry table without idempotency caps at 6.
- **D2** 8: slow provider 2, duplicate webhook 1, refund timeout 2, reconciliation mismatch 2, named queues/DLQ/alerts 1. Generic "monitor it" loses the specific marks.
- **D3** 7: artefacts 2, dashboard panels 2, three drills 2, explicit gap 1. A handover with no admitted gap caps at 6.

## Oral defence (separate 15%)

Fifteen minutes on the candidate's own integration: walk one duplicate webhook end to end, one timeout recovery, and one reconciliation mismatch. Full marks require showing the idempotency key and the durable write, not describing them.

## Integrity

Closed book. The design in D may reuse patterns from the labs but must be written for this client, with its numbers (4,000/day, 40/min peak). A generic answer that ignores the peak scores at most 15/25 in D.
