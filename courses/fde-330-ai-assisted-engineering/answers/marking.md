# FDE-330 — Marking guide

## Weighting

| Component | Weight | Evidence | Pass |
|---|---|---|---|
| Labs | 40% | 43 hidden tests across 3 labs | 70% per lab |
| Examination | 25% | E30 paper | 70/100 |
| Verified change | 15% | Spec, prompt, diff, tests, review notes | Every line explained; tests fail if behaviour changes |
| Eval report | 10% | 30 cases, baseline, category accuracy, gate | Gate rejected at least one change |
| Public artefact | 10% | Eval set or prompt library | Reproducible without the author |

## Lab marking

Scale from hidden tests: all green full marks, 70% passes. A solution that hard-codes the test values caps at 50.

Deductions:
- Interface drift — 0.
- `render` that silently substitutes empty strings for missing values — −10.
- An eval `gate` that only checks overall accuracy, ignoring a failing category — −10.
- `pack` exceeding the budget or losing characters in `chunk` — −10.

## Review of the verified change

Four questions:
1. Show me the specification and the diff it produced.
2. Which line are you least sure about, and what test covers it?
3. What did the assistant invent that you removed?
4. If the behaviour changed, which test fails?

A candidate who cannot answer (4) has not verified anything.

## Exam marking notes

- Section B: method marks. B1 without token conversions earns half. B3 must list all three gate reasons.
- Section C: cause, impact, fix roughly equal. "Use a better model" is not a fix.
- Section D: reward pre-retrieval authorisation, post-generation citation verification, and a zero-tolerance gate on restricted and injection cases. Penalise relying on the prompt for security.

## Resubmission

One resubmission within four weeks: the failing module or the exam at the next sitting. The verified change may be resubmitted once with the review notes attached.

## Integrity

The tests are visible. The oral review asks the candidate to change a budget or a threshold live; the eval report must be reproducible by the reviewer.
