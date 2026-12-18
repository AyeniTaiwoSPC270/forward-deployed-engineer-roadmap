# Marking guide — E00

100 marks · pass 70. Section A 25, B 25, C 25, D 25.

## Bands

| Band | Mark | Descriptor |
|---|---|---|
| Distinction | 85–100 | Artefacts a real reader could use on the first try; diagnosis names the reader's failure, not just the missing section. |
| Merit | 70–84 | Correct structure and content with one vague verification or a missing expected output. |
| Pass | 55–69 | Recognises the defect but the fix is generic ("add more detail"); runbook incomplete in one mandatory section. |
| Fail | below 55 | Prose summary instead of a procedure; no rollback; diagnosis restates the symptom. |

## Section A

- **A1** 3 for the three readers and their questions, 2 for why one document cannot serve all. Naming roles without the question caps at 3.
- **A2** 2 for a genuine before/after, 2 for claim first, 1 for what the reader gains. An invented example with no specifics scores 1.
- **A3** 1 per defect (max 3), 2 for a correct two-step rewrite with expected output. No expected output in the rewrite loses the 2.
- **A4** 2 for the distinction, 1 for a symptom, 2 for the fix (separate modes and link).
- **A5** 2 for a concrete cost, 2 for tolerability/reason, 1 for a revisit trigger. "It is faster but costs more" scores 2.
- **A6** 2 for bounded wait / planning, 2 for cadence forcing, 1 for what silence communicates.

## Section B

- **B1** 1 for affected, 1 for since + 42 minutes, 1 for action, 1 for next update, 1 for the exact four-line shape. A prose paragraph caps at 3.
- **B2** 1 per defect, max 5. Accept `multi_action`, `unmarked_destructive`, `placeholders`, `no_expected_output` with step numbers. The corrected step must mark irreversible and give expected output.
- **B3** 1 per section, 2 for content that would actually run. A section heading with no command scores 0 for that row.
- **B4** 5: 1 for each correct status/condition pair, 2 for retry guidance that distinguishes "fix input" from "retry same request". 500 for a business-rule failure is wrong; 422/409 expected.
- **B5** 5: 2 for claim first, 2 for evidence, 1 for the arithmetic check. Noticing that 40×3 exceeds 100 is the distinction; repeating 40 without noticing caps at 3.

## Section C

Each 5: 2 defect, 1 consequence, 2 fix. A fix that only says "be clearer" earns 1.

- **C1** Must say verification is unmeasurable; fix must include a command, threshold, and observation window.
- **C2** Must name idempotency (or rate limits/consistency) as the missing contract, not merely "missing docs". Consequence must be double charge or equivalent.
- **C3** Must name context and consequences (or revisit trigger) as missing; fix must supersede rather than edit.
- **C4** Must compute the cadence breach (70 > 30) and prescribe an immediate update with a firm next time. "Apologise" alone scores 1.
- **C5** Must name the absence of an index/owners/freshness; fix must include a one-page index and a tested rollback.

## Section D

- **D1** 10: purpose/trigger 1, pre-check 1, procedure with exact commands 3, expected output throughout 2, verification with threshold 1, rollback with point of no return 1, escalation 1. A missing rollback caps at 7. Destructive step unmarked: −2.
- **D2** 8: impact with number 2, duration 1, defensible cause 2, remediation 2, one ask 1. Blame or speculation: −2. Over 150 words: −1.
- **D3** 7: five artefacts 3 (0.6 each), owner and last-verified for each 2, acceptance test that requires the client to act 2. "They read it" is not an acceptance test.

## Oral defence (separate 10% of the course)

Ten minutes: the candidate presents one artefact they wrote and answers (a) who the reader is, (b) what the reader must do, (c) how they tested it, (d) one defect they found after testing. Full marks require a real artefact and a real defect.

## Integrity

The exam is closed book. The runbook in D1 may use a remembered command syntax but must be written from scratch. A candidate who reproduces the model answer verbatim without being able to explain the rollback boundary is capped at 60.
