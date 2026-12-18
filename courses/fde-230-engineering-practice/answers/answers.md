# FDE-230 — Answer book

Model answers for E30, with the marks attached to each step.

---

## Section A — Concepts

**A1 (5).** The four artefacts are the diff, the reason, the verification, and the recovery. Without recovery, a failure cannot be bounded: the team can see what changed and why, and can reproduce the tests, but has no stated way back to the previous state, so the first incident becomes an investigation under pressure. In practice the missing recovery also tends to mean the previous artifact is not retained and the migration is one-way, which turns a five-minute rollback into an hour of forward-fixing. *2 for naming all four, 2 for the failure, 1 for the practical consequence.*

**A2 (5).** (1) Review quality collapses above a few hundred lines: a 1,400-line diff approved in ten minutes was skimmed, and the reviewer's approval transfers no real assurance to the client. (2) The change is not reversible as a unit — if it breaks, you cannot tell which of its several decisions caused it, and reverting loses the good parts too. Structural fix: one logical change per pull request, with refactors and dependency changes split out; enforce a size guideline and a reading guide for genuinely large mechanical changes. *2 per reason, 1 for the fix.*

**A3 (5).** Rebuilding per environment means the tested artifact is not the deployed one: the build is not reproducible, the dependency resolution can differ, and a failure in production cannot be reproduced from staging. The digest is the identity used during an incident: you ask the registry what digest is running, compare it to the digest that passed CI, and roll back to a named previous digest — not "the previous build", which may not exist. *2 for what goes wrong, 3 for the digest's role.*

**A4 (5).** Deploy puts code on machines and is undone by redeploying the previous artifact. Release exposes behaviour to users and is undone by flipping a flag. Migrate changes data shape and, for destructive migrations, cannot be undone by code at all. Order: migrate additively first, deploy compatible code, release behind a flag, and only contract (drop old columns) after the previous version is no longer needed — which is why a Friday release must not include the destructive step. *1 per distinction, 1 for order, 1 for the implication.*

**A5 (5).** Green stops meaning "this commit passed every required check" and starts meaning "the author believed it did not need them"; reviewers learn that red is negotiable, which is how a real failure gets merged. The two legitimate needs usually covered: the pipeline is too slow for docs-only or trivial changes (solved by path filters in the pipeline, not a commit message), and a flaky stage makes a legitimate change look broken (solved by quarantining the stage explicitly). *2 for the meaning, 3 for the two needs with their proper fixes.*

**A6 (5).** Context: the workload is relational with transactions, the team knows SQL, and the alternatives considered were SQLite and DynamoDB. Decision: Postgres 16, managed, in the client's existing VPC. Consequences: migrations become a first-class process, the team must own backups and upgrades, and local development uses the same major version in Docker. *2 for context and alternatives, 1 for the decision, 2 for consequences.*

---

## Section B — Trace

**B1 (6).** `order`: `["lint", "types", "integration", "unit", "e2e"]` (ready jobs alphabetical: lint and types, then integration and unit, then e2e). `stages`: `[["lint", "types"], ["integration", "unit"], ["e2e"]]`. Finish times: lint 1, types 1, unit 4, integration 7, e2e 11. `minutes`: 11. `critical_path`: `["integration", "e2e"]`. *1 order, 2 stages, 1 minutes, 2 critical path.*

**B2 (5).** `minutes` 12. It fails: 12 > 11, `within_budget` false, exit 1. Reduce `integration` first: it is on the critical path and is the longest single job, so cutting it by one minute cuts the total; cutting `e2e` also works but yields less; cutting `lint` does nothing because `integration` is not waiting on it. *2 for the numbers and failure, 2 for the choice, 1 for the reason.*

**B3 (5).** Next version `3.0.0`, bump major. Sections: `docs` → Documentation; `fix` → Bug fixes; `feat(api)` → Features; `chore!` → Breaking. First two lines after `## 3.0.0`: a blank line, then `### Breaking`. *1 version, 1 bump, 2 sections, 1 changelog opening.*

**B4 (4).** `- **checkout**: require an idempotency key (`9f8e7d6`)`. It belongs to **Breaking**, because the `!` marks a breaking change and a breaking commit is listed only there, never also under Features. *2 for the exact bullet, 2 for the section and reason.*

**B5 (5).** The new-file counter starts at 20. Context → 20, next 21; the deleted line does not advance it; `print("x")` is at **21**, next 22; two context lines at 22 and 23, next 24; the final added line is at **24**. *3 for 21, 2 for 24, with the deleted line handled correctly.*

---

## Section C — Diagnosis

**C1 (7).** The loop: a red build is assumed to be noise, so people re-run; re-runs make the pipeline busier and slower; slower runs increase timeouts and overlap, which creates more failures; more failures justify more re-runs. Within a month nobody reads a failure, and the first real regression is found by a customer. Measure first: (1) the failure rate *excluding* re-runs, and the top three failing tests by frequency; (2) median queue time versus median execution time — a 24-minute pipeline that spends 12 minutes queued is a capacity problem, not a test problem. First structural change: make time-to-first-signal under two minutes by running lint and unit tests on every push, with integration and e2e after merge; then delete or fix the top three flaky tests. *3 for the loop, 2 for the measurements, 2 for the change.*

**C2 (6).** The rollback redeployed the previous code, but the migration is irreversible and was already applied: the old code no longer matches the schema (the dropped column is gone, the new `NOT NULL` column has no default for old rows and old code does not populate it), so the previous version fails against the current database. Nothing improves because the failure is in the data, not the binary. The release plan should have said: expand (add nullable column), deploy code writing both, backfill, switch reads, and only contract in a later release — and it should have stated that this migration could not be rolled back. *3 for the schema/code mismatch, 3 for expand-and-contract.*

**C3 (6).** Order: (1) the migration — irreversible and highest risk; (2) `src/payments/charge.py` — the money path; (3) `requirements.txt` — a dependency change can alter behaviour everywhere, and a lockfile change in a 1,900-line PR is easily missed; (4) the test changes — do they pin the new behaviour or merely follow it? The question: "which of these 1,900 lines would you revert if charge failures appeared after deploy, and can you point me at the test that would catch it?" *4 for the order with reasons, 2 for a question that exposes reversibility.*

**C4 (6).** Actions: (1) declare the incident in one channel and assign an incident commander and a comms owner; (2) the IC establishes impact in user terms and decides the first mitigation (rollback or flag), with one person executing; (3) the comms owner posts a client update and a next-update time. Update: "Checkout is failing for roughly 12% of orders since 14:05; we have rolled back the 14:02 release and are verifying recovery; next update at 14:45." *2 per action, 1 for the update containing impact, action, and time.*

---

## Section D — Handover plan

**D1 (6).** README (acceptance: the client engineer clones and runs it in a fresh environment in under ten minutes, using only the README); runbooks for deploy, rollback, and the recurring alert (acceptance: the client executes each in staging without prompting); ADRs for the four irreversible decisions (acceptance: they can answer "why Postgres" and "why cents" from the documents); access inventory (acceptance: every row has a client owner and a rotation date); known-issues list (acceptance: each item names a first symptom and an owner); "what I would do next" (acceptance: the client's tech lead agrees with the top item). *1 per artefact with its acceptance test.*

**D2 (6).** Week 1: you deploy, they watch and ask questions; then they deploy to staging with you watching, silent unless something breaks. Week 2: they deploy to production with you present, then they run the rollback drill, then they handle the recurring alert end to end while you observe. Done means: they executed it, unaided, and the runbook was corrected wherever they hesitated. The final session is reverse-shadowing on their on-call engineer's own laptop, not yours. *3 for the schedule, 3 for "done" and the correction loop.*

**D3 (5).** Categories: cloud accounts and roles, database credentials, CI/CD secrets and deploy keys, domain and DNS, third-party API keys, monitoring and alerting accounts, source control and package registries. Most likely missing: the domain registration (often in a personal or marketing account) and the CI deploy token held by the vendor. On the last day: rotate every credential you touched, transfer ownership, and confirm the client can deploy after your access is revoked. *2 categories, 2 missing rows, 1 last-day action.*

**D4 (4).** Show the main workflow end to end with real data, slowly; then one edge case they asked about; then deliberately trigger a validation failure and show the alert firing in staging; then the rollback. Leave the environment running for a week with a test account. The deliberate failure is the point: it proves the monitoring and the recovery are real, not slideware. *2 for order, 2 for the deliberate failure and why.*

**D5 (4).** The alert fires most weeks and is therefore either mis-tuned or pointing at a real recurring condition. Before handover: measure its precision (how often it required action), fix the threshold or the underlying cause, and if it is genuinely noisy, delete it and document why. Leaving it unchanged hands the client an alert they will learn to ignore in the first month, which destroys the value of every other alert. *2 for the diagnosis, 2 for the action and consequence.*

---

*End of answer book. 100 marks.*
