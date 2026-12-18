# FDE-230 — Marking guide

**100 marks · pass 70 · distinction 85**

Mark against the answer book. Reasoning earns marks; vocabulary is worth a little and precision is worth more.

## Bands

| Band | Marks | What it looks like |
|---|---|---|
| Distinction | 85–100 | Names mechanisms, predicts consequences, and gives a fix that a reviewer would accept. Exact about exit codes, versions, and order. |
| Pass | 70–84 | Correct diagnosis and workable fixes; one answer is shallow or confuses a symptom with a cause. |
| Borderline | 60–69 | Right area, wrong mechanism: "add retries", "roll back the deploy", "review more carefully" as the fix. |
| Fail | below 60 | Practice treated as paperwork; no distinction between deploy, release, and migrate. |

## Weighting

| Section | Marks | Tests |
|---|---|---|
| A — Concepts | 25 | Vocabulary and judgement |
| B — Trace | 25 | Exact arithmetic and ordering |
| C — Diagnosis | 25 | Cause, observation, fix |
| D — Handover | 25 | Whether the plan would survive your absence |

## Notes

**A1.** All four artefacts must be named. Missing the recovery's role in bounding a failure loses 2.

**A2.** "It's hard to review" alone is one reason. The second must be about reversibility or attribution.

**A3.** The digest must be described as the identity used to compare running and tested artifacts. "It's a hash" scores 1.

**A4.** Migrate's irreversibility is the mark. An answer that says "all three can be rolled back" scores at most 2.

**A5.** Bypass needs both legitimate needs; only naming "slow CI" loses the second half.

**A6.** Context + decision + consequences. A one-line "use Postgres because it is good" scores 1.

**B1.** Order and stages are independent marks. `["integration", "e2e"]` is the only correct critical path here; `["lint", "unit", "e2e"]` has finish 8 and is wrong.

**B2.** Reduce integration. Choosing `e2e` scores the 2 for the choice but not the reason unless the answer says both are on the path and integration is longer.

**B3.** `3.0.0` and major. The `chore!` commit goes to Breaking, not Chores; a section error loses 1.

**B4.** The bullet must be exact, including the backticks and the bold scope. Section must be Breaking with the "not repeated" rule stated.

**B5.** 21 and 24. An answer of 22 and 25 counted the deleted line; 1 mark for method only.

**C1.** The loop must include re-runs increasing load or hiding failures. "Measure flakiness" alone is not one of the two numbers; name the failure rate excluding re-runs and queue versus execution time.

**C2.** The key sentence is that the old code cannot run against the new schema. "The migration is not reversible" without the code/schema mismatch scores 3.

**C3.** Migration first. A candidate who reads `charge.py` first but explains the risk ordering scores 2 of 4 on order.

**C4.** Declaration plus roles. A client update without impact and next-update time loses 1.

**D1.** Each artefact needs an acceptance test that does not involve you. A list of documents without tests scores at most 3.

**D2.** Reverse shadowing must be explicit, and "done" must mean unaided execution plus runbook corrections.

**D3.** Domain and CI token are the expected missing rows. Revoking your own credentials on the last day is required for the last mark.

**D4.** The deliberate failure must be explained as proof of monitoring/recovery.

**D5.** Noisy alert: fix or delete, with the reason that unchanged noise trains the client to ignore alerts.

## Oral defence (separate, 15%)

Ten minutes, three questions: one on your Section B arithmetic, one asking what you would do if the first fix in a Section C case did not work, and one asking you to criticise a weak answer you gave. The defence can raise a mark by up to 5 and lower it by up to 10. A candidate who cannot defend the handover plan has not internalised it.

## Re-marking

Submit the answer book with a paragraph naming the specific note above. Re-marks are against this guide, and the decision is final.
