# FDE-225 — Marking guide

**100 marks · pass 70 · distinction 85**

Mark against the answer book, not against elegance. A correct answer written plainly earns full marks; a fluent answer with the mechanism missing does not.

---

## Bands

| Band | Marks | What it looks like |
|---|---|---|
| Distinction | 85–100 | Names mechanisms, predicts the failure, and gives a fix that would survive review. Uses exact vocabulary (stub/spy/fake, killed/survived, pollution) without prompting. |
| Pass | 70–84 | Correct diagnosis and a workable fix; one or two answers are shallow or name a symptom rather than a cause. |
| Borderline | 60–69 | Recognises the right area but proposes a treatment that hides the problem (retry, `approx`, sleep longer, skip the test). |
| Fail | below 60 | Coverage treated as proof, mocks used without an adapter argument, or diagnosis by guess. |

## Section weighting

| Section | Marks | What it tests |
|---|---|---|
| A — Concepts | 25 | Vocabulary and judgement; five of six, 5 each |
| B — Trace | 25 | Reading code precisely; arithmetic and mutant reasoning |
| C — Diagnosis | 25 | Cause, next observation, fix, from real evidence |
| D — Design | 25 | Whether you can plan a suite and a pipeline |

## Per-question notes

**A1–A6.** Award the marks listed in the answer book. In A1, "tests could be wrong" without saying what makes them wrong scores 1. In A2, definitions must be distinguishable: a stub that also records is a spy, and the answer should notice. In A3, the adapter must be an interface *you* own; "wrap it in a function" without saying why the tests then stop touching the vendor scores half. In A5, equivalent mutants must be named as unkillable, not merely "hard".

**B1.** Follow the arithmetic. A candidate who writes `49.95` and then `950.05` has missed floor division — 1 mark for method, no marks for the answer.

**B2.** The trap is claiming a branch is uncovered. All four branch outcomes occur. Full marks require noticing that line coverage of the loop body says nothing about the zero-iteration case.

**B3.** The test must use an inexact division. A test that keeps 1000 scores 1 — it reproduces the existing blind spot.

**B4.** Any change that preserves 10% on 1000 while breaking another percentage earns the marks. "Change the rounding" is too vague.

**B5.** The rejection must name the shared implementation. "It's fine because it tests the relationship" scores 0.

**B6.** "Run tests in a fixed order" scores 1 — it hides pollution. The fix must remove shared state.

**C1.** `pytest.approx` as the fix: 4 of 6. Cause alone: 2.
**C2.** "Add retries" or "mark it skip": 0 for the fix. Adapter plus fake: full.
**C3.** "Increase the timeout" scores 2 at most; the answer must replace sleep with a condition wait. Intercepting the API earns the last 2.
**C4.** Naming pollution: 3. The two measurements: 2. Noticing the 71% mutation score: 1.

**D1.** Counts need not match exactly; the shape must be a pyramid with a thin E2E layer and the 30 live-server tests converted, not merely slowed down.
**D2.** Each test needs a bug the current suite cannot catch. "Test the endpoint" scores 0.
**D3.** At-least-once delivery must be named. A synchronous fake with only a happy path scores 2.
**D4.** Order, time budget, and one required check. Parallelism optional. Quarantine with an owner and deadline earns the second half.
**D5.** Numbers plus publishing plus a decision on the two tests. "Tell people to care more" scores 0.

## Oral defence (separate, 15%)

The exam is written; the defence is where a marker checks that the reasoning is yours. Three questions, ten minutes: one from Section B on your own trace, one from Section C asking what you would do if the first fix did not work, and one asking you to criticise an answer you gave. The defence can raise a mark by up to 5 and lower it by up to 10; a candidate who cannot explain their own Section D plan cannot pass on the plan alone.

## Re-marking

If a mark seems wrong, submit the answer book with a one-paragraph argument naming the specific marking note above. Re-marks are done against this guide, not against the model answers, and the decision is final.
