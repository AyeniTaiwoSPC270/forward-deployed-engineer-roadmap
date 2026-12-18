# FDE-320 — Marking guide

## Weighting

| Component | Weight | Evidence | Pass |
|---|---|---|---|
| Labs | 40% | 87 hidden tests across 5 labs | 70% per lab; all five submitted |
| Examination | 25% | E20 paper | 70/100 |
| Written design | 15% | Two pages: requirements, estimates, API, model, failures | Numbers with units, failure path present |
| Design review | 10% | 20 minutes defending decisions | Answers "what breaks at 10×" without deflecting |
| Public artefact | 10% | Design + arithmetic published | A stranger can follow the assumptions |

## Lab marking

Each lab scales from its hidden tests: all green = full component mark, 70% = pass. A solution that hard-codes the test values is capped at 50 and referred to the review.

Deductions:
- Interface drift — the tests cannot run, 0.
- Numbers returned without validation or with booleans accepted — −5 per function.
- A circuit breaker that never half-opens, or a cache/queue with no bound — −10.
- Tests edited or skipped — 0 for the lab, academic-integrity note.

## Design review

Four questions:
1. What is the unit of work, and what happens on retry?
2. Where is the source of truth for each field?
3. What does the user see when each dependency is down for five minutes?
4. What breaks at 10×, and what would you do first?

A candidate who has not thought about failure is not ready, whatever the test score.

## Exam marking notes

- Section B: method marks for the arithmetic; a bare number earns half. Wrong units lose one mark even when the digits are right.
- Section C: cause, impact, fix roughly equal. A fix that only adds retries where retries are the problem earns no fix mark.
- Section D: reward explicit audit transactionality, idempotent approval, and scope discipline. Penalise storing document bytes in the database, approvals without an audit row, and a v1 that includes real-time collaboration.

## Resubmission

One resubmission within four weeks. Labs resubmit the failing module; the exam is retaken at the next sitting with a different paper; the design review is not resubmittable.

## Integrity

The tests are visible; the review exists to catch a copied solution. Code review checks the commit history for a single dump and asks the candidate to change a boundary condition live.
