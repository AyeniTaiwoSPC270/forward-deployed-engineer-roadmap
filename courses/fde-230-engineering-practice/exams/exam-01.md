# FDE-230 — Engineering Practice

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. A is short answers, B is tracing, C is diagnosis from evidence, D is a written plan. No computer, no notes.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Name the four artefacts of a change, and explain what fails when the recovery artefact is missing but the other three are present.

**A2.** A team's pull requests average 1,400 changed lines and are approved in under ten minutes. Give two distinct reasons this is dangerous, and one structural change that fixes it.

**A3.** "Build once, promote the artifact." Explain what goes wrong when each environment rebuilds from source, and how the artifact's digest is used during an incident.

**A4.** Difference between deploy, release, and migrate. For each, state whether it can be undone, and what that implies for the order of operations in a Friday release.

**A5.** A required CI check can be bypassed with `[skip ci]`. Describe the effect on the meaning of a green build, and name the two legitimate needs that bypass is usually covering for.

**A6.** An ADR says "we will use Postgres". Rewrite it as a decision record with the three sections that make it useful, in two or three sentences.

---

## Section B — Trace (25 marks)

**B1.** (6 marks) Given the pipeline below, write `order`, `stages`, `minutes`, and `critical_path`. `minutes` are per job; all run in parallel within a stage.

```json
[
  {"name": "lint",        "minutes": 1, "needs": []},
  {"name": "types",       "minutes": 1, "needs": []},
  {"name": "unit",        "minutes": 3, "needs": ["lint", "types"]},
  {"name": "integration", "minutes": 6, "needs": ["lint"]},
  {"name": "e2e",         "minutes": 4, "needs": ["unit", "integration"]}
]
```

**B2.** (5 marks) The graph gains `{"name": "deploy", "minutes": 1, "needs": ["e2e"]}` and the budget is 11 minutes. State the new `minutes`, whether it passes, the exit code, and the one job whose duration you would reduce first, with the reason.

**B3.** (5 marks) From `previous_version = "2.7.3"`, commits: `docs: readme`, `fix: guard empty cart`, `feat(api): add idempotency key`, `chore!: drop Python 3.9`. Give the next version, the bump, which section each commit appears in, and the first two lines of the changelog after the version header.

**B4.** (4 marks) A changelog bullet is `- guard empty cart (`abc1234`)` for the commit `fix: guard empty cart`. Write the exact bullet for `feat(checkout)!: require an idempotency key` with hash `9f8e7d6`, and say which section it belongs to and why.

**B5.** (5 marks) A hunk begins `@@ -20,4 +20,6 @@` and contains, in order: a context line, a deleted line, an added `print("x")`, two context lines, and an added line. What line numbers do the two added lines receive?

---

## Section C — Diagnosis (25 marks)

State the most likely cause, the next observation, and the fix. Marks are for reasoning.

**C1.** (7 marks) A team's `main` pipeline passes 62% of the time. The standard remedy in the channel is "re-run until green". Median runtime is 24 minutes. There are 9 engineers. Describe the loop this creates, the two numbers you would measure first, and the first structural change you would make. Do not propose a bigger runner.

**C2.** (6 marks) A release adds a `NOT NULL` column and drops `legacy_total` in the same migration. Twelve minutes after deploy, error rates triple. The on-call engineer runs `kubectl rollout undo`. Nothing improves. Explain why the rollback failed, and what the release plan should have said.

**C3.** (6 marks) A pull request of 1,900 lines is approved in four minutes with the comment "LGTM". It touches `requirements.txt`, a migration, `src/payments/charge.py`, and 14 test files. List the four things you would read first, in order, and the single question you would ask in the thread.

**C4.** (6 marks) During an incident, three engineers are debugging in parallel, nobody has posted an update in 25 minutes, and the client's account manager has messaged twice. Write the next three actions, in order, and the first client update in one sentence.

---

## Section D — Handover plan (25 marks)

You have spent four months building a FastAPI + Postgres service for a logistics client. It deploys with GitHub Actions to their AWS account, has two runbooks, and one alert that fires most weeks. Their platform team of two will take over on 30 June; you leave on 27 June. The client's on-call engineer has never deployed it.

Write a plan covering:

**D1.** (6 marks) The handover artefacts, and for each, the acceptance test that proves it works without you.

**D2.** (6 marks) The shadowing schedule for the final two weeks, with who does what and what "done" means for each session.

**D3.** (5 marks) The access inventory: the categories you would list, the two rows most likely to be missing, and what you do with your own credentials on the last day.

**D4.** (4 marks) The final demo: what you show, in what order, and one failure you deliberately demonstrate.

**D5.** (4 marks) The alert that fires most weeks: what you do with it before handover, and why leaving it unchanged is the wrong call.

---

*End of paper. Total 100 marks. Pass 70.*
