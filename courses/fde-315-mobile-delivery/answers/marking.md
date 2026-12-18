# FDE-315 — Marking guide

## Weighting

| Component | Weight | Evidence | Pass |
|---|---|---|---|
| Labs (hidden tests) | 40% | 86 tests across 5 labs | 70% of each lab; all five submitted |
| Examination | 25% | E15 paper | 70/100 |
| Oral defence | 15% | 20 min, one lab and one design question | Defends choices, names trade-offs |
| Code review | 10% | One module reviewed against the checklist | No correctness or safety defect |
| Public artefact | 10% | A module or teardown published with a README | Reproducible by a stranger |

## Lab marking

Each lab is marked out of its hidden tests, scaled: 100% of tests = full component mark, 70% = pass. A lab with a hard-coded lookup table that passes tests but fails on a new input is capped at 50 and referred to the oral defence.

Deductions:
- Interface drift (different names or signatures) — 0, the tests cannot run.
- Mutating caller-owned data — −10.
- No input validation on public functions — −5.
- Unbounded cache or queue growth — −10.

## Oral defence

Three questions, five minutes each:
1. Walk through one lab's failure mode and the test that catches it.
2. Why is the idempotency key device-generated, and what breaks if it is not?
3. In your design, what happens when two technicians edit the same inspection offline?

A candidate who cannot explain their own sync code has not finished the course, regardless of the test result.

## Code review checklist

- [ ] Public functions validate and raise `ValueError` with the argument name.
- [ ] Booleans rejected where integers are expected.
- [ ] No shared mutable state returned to callers.
- [ ] Ordering guarantees documented and tested.
- [ ] Retry limits and dead-letter paths exist.
- [ ] No secrets, tokens, or device identifiers in logs.
- [ ] The README states what the module does not handle.

## Exam marking notes

- Section A: credit the constraint and the decision, not the vocabulary.
- Section B: method marks for the trace even when the final count is wrong; a right answer with no working earns half.
- Section C: cause, impact, fix each worth roughly a third. A fix that only masks the symptom (retry harder, hide the error) earns no fix mark.
- Section D: reward explicit conflict policy, explicit push fallback, and client ownership of accounts. Penalise silent overwrite, push-only notification, or a handover that depends on the engineer's personal account.

## Resubmission

A failed component may be resubmitted once within four weeks. Labs resubmit the failing module; the exam is retaken in the next sitting with a different paper. The oral defence is not resubmittable — it is a conversation, and the record stands.

## Academic integrity

Hidden tests are visible, so the risk is copying a solution rather than guessing tests. The oral defence exists to catch that: a candidate must be able to change their code live. Code review checks commit history for a single dump.
