# FDE-300 — Answer book

Model answers for E00. Marks are for the reasoning and the artefact, not for length.

---

## Section A — Concepts

### A1

- **Operator** — "What do I do next, and how do I know it worked?"
- **Evaluator** — "Should I trust this system, and what are its limits?"
- **Maintainer** — "Why is it like this, and what happens if I change it?"

A document for all three alternates between procedure, argument, and history. The operator skips the context and misses a pre-check; the evaluator drowns in commands; the maintainer cannot find the decision. Split by reader and link: one start-here page, then the operator runbook, the evaluator reference, and the decision records.

### A2

Before: "We looked at the database, the cache, and the network. After some testing, we think the connection pool may be too small." After: "**The checkout latency is caused by an undersized connection pool; raising it from 10 to 40 cuts p95 from 2.1 s to 340 ms.**" The reader gains the decision in the first sentence and can stop at any depth. The evidence is still there; it no longer gates the conclusion.

### A3

Defects: (1) two actions plus a condition in one step; (2) the condition "if there are errors" is undefined; (3) no expected output for either command. Rewrite:

1. Run `kubectl logs deploy/api --since=15m | grep -c ERROR`. Expected: a number.
2. If the number is greater than 50, run `kubectl rollout restart deploy/api`. Expected: `deployment.apps/api restarted`. Otherwise go to verification.

### A4

A tutorial teaches by doing, in a safe order, one happy path, for a reader who is learning. A reference is exhaustive, non-linear, and complete about parameters, errors, and limits, for a reader who is looking something up. Symptom: a README that begins with architecture philosophy and ends with a partial command list, or an API page that tries to teach the product before listing the fields. Fix: separate the modes — a short quickstart, a complete reference, and links between them.

### A5

"It is faster" is not actionable. A consequence: "**We accept that p95 read latency rises from 40 ms to about 120 ms during the nightly rebuild, and that the rebuild takes a maintenance window. This is acceptable because reads are cached and the window is outside EU business hours. Revisit if p95 during the window exceeds 300 ms or if the window moves into business hours.**" It names the cost, the reason it is tolerable, and the trigger to revisit.

### A6

A time converts an open-ended wait into a bounded one: stakeholders can plan their next check and stop asking. It also forces the responders to surface a cadence even when there is no progress. A missed update communicates loss of control, regardless of whether the incident is stable — the silence is read as chaos, and trust erodes faster than the outage itself.

---

## Section B — Produce and repair

### B1

**Affected:** Checkout failing for about 30% of EU card payments
**Since:** 14:05 UTC (42 minutes)
**Action:** Failing over to the secondary payment provider
**Next update:** 15:00 UTC

### B2

1. `multi_action:1` — two commands and a condition in one step.
2. `no_expected_output:1` — no expected output for either command.
3. `unmarked_destructive:2` — truncating `sessions` is destructive and unmarked.
4. `placeholders` — `<DB_HOST>` is undefined.
5. `no_expected_output:3` — "restart" has no command and no expected output.

Corrected destructive step:

2. Run `psql -c 'truncate table sessions'` — **irreversible**, destroys all active sessions. Confirm the on-call lead has approved and a backup exists. Expected: `TRUNCATE TABLE`.

### B3

- **Install:** `pip install -r requirements.txt` (or the project's actual install command).
- **Run:** `make run`, then open `http://localhost:8000`.
- **Test:** `pytest -q`; expected: all tests pass.

A screenshot and a history paragraph do not get a stranger to a running system.

### B4

| Status | Condition | Retry? |
|---|---|---|
| 404 | Payment id does not exist or is not visible to this account | No — fix the id or the credentials first |
| 422 | Refund amount exceeds the remaining refundable balance | No — recompute the balance; retrying unchanged will fail again |
| 409 | Idempotency key reused with a different request body | No — reuse the original body, or generate a new key after checking whether the first request succeeded |

### B5

The checkout p95 latency of 2.1 s is caused by an undersized database connection pool, and raising it from 10 to 40 cuts p95 to 340 ms. The pool saturates at 100% during peak, and a staging test at 40 connections reproduced the improvement. Three instances at 40 connections use 120 of the database's 100-connection limit — wait, that exceeds it; the correct reading is that the database allows 100 connections in total, so the per-instance size must be 33 or fewer, or the instance count must drop. The recommendation is 30 per instance across three instances, leaving ten connections of headroom, and re-measuring before rollout.

*(A candidate who notices the arithmetic conflict between 40×3 and the 100-connection limit earns full marks; one who repeats 40 without noticing scores 3.)*

---

## Section C — Diagnosis

### C1

**Defect.** Verification is unmeasurable. "Healthy" has no signal, threshold, or time window, so the operator cannot distinguish recovery from a momentary gap.

**Consequence.** The runbook is marked complete while the underlying condition persists; the alert returns and the next responder starts from zero.

**Fix.** Replace it with a concrete check and threshold: "Run `kubectl logs deploy/api --since=5m | grep -c ERROR`; expected 0. Run `curl -s -o /dev/null -w '%{http_code}' localhost:8000/healthz`; expected 200. Watch for 10 minutes; if either fails, go to Rollback." State the observation window.

### C2

**Defect.** The reference documents only the happy path and one error. It omits the contract that determines safe retries: idempotency semantics, rate limits, and consistency.

**Consequence.** The partner implements retries on timeout, the server processes the same refund twice, and customers are double-charged. The document was technically accurate about what it covered and still caused the incident.

**Fix.** Add an idempotency section (key scope, reuse rules, conflict status), rate-limit headers and retry-after behaviour, and a consistency note per field. Test the examples against a sandbox and add the retry guidance to the quickstart.

### C3

**Defect.** The record has no context (cost, scale, constraints at the time) and no consequences (what was accepted, what would trigger a revisit). It records the decision but not the reasoning.

**Consequence.** The team cannot tell whether the original assumptions still hold, so it re-litigates from memory; the loudest opinion wins, and the organisation loses the ability to learn from its own choices.

**Fix.** Write a new ADR that supersedes it: restate the original context, list what has changed (price tripled), evaluate the alternatives now, and record the new decision with consequences and a revisit trigger. Do not edit the old record; link it.

### C4

**Defect.** The cadence was broken. A 70-minute gap on a sev2 (expected every 30 minutes) with no new information is worse than an update that says nothing changed.

**Consequence.** Stakeholders fill the silence with worst cases, the account manager escalates, and responders lose time answering questions instead of fixing the incident.

**Fix.** Post an immediate update with impact, duration, current action, and a firm next time. Then assign a comms lead to own the cadence, and put the template and timer in the incident channel. "No change; still investigating X; next update 15:30" is a valid update.

### C5

**Defect.** The pack has no index, no ownership, and no freshness signal. It is a pile of pages, not a system.

**Consequence.** The client cannot find the rollback procedure under pressure, calls the author, and the handover has failed its only test: independent operation.

**Fix.** Add a one-page handover index linking every artefact, with an owner and a last-verified date; mark the rollback runbook and test it with the client's on-call engineer; add a "start here" path. Remove or archive stale pages rather than leaving them to compete.

---

## Section D — Artefacts

### D1 — Runbook: nightly export produces no file

# Nightly export missing

## Purpose and trigger

Use when the `export-missing` alert fires at 02:30 UTC, or when `s3://client-exports/YYYY-MM-DD/` contains no file after 02:00 UTC.

## Pre-check

1. Run `kubectl get jobs -n data | grep nightly-export`. Expected: one job, `Complete` or `Failed`.
2. Run `kubectl logs job/nightly-export -n data --tail=50`. Expected: either `export written: s3://...` or an error line. Record which.

## Procedure

1. If the job is absent, run `kubectl create job --from=cronjob/nightly-export nightly-export-manual -n data`. Expected: `job.batch/nightly-export-manual created`.
2. Run `kubectl wait --for=condition=complete job/nightly-export-manual -n data --timeout=20m`. Expected: `job.batch/nightly-export-manual condition met`.
3. Run `aws s3 ls s3://client-exports/$(date -u +%F)/`. Expected: at least one `.csv.gz` object with a timestamp after the job start.
4. If the job failed on credentials, run `kubectl rollout restart deploy/export-worker -n data`. Expected: `deployment.apps/export-worker restarted`.

## Verification

1. Run `aws s3 ls s3://client-exports/$(date -u +%F)/ | wc -l`. Expected: greater than 0.
2. Download the newest object and run `gzip -t <file>`. Expected: no output (valid gzip).
3. Confirm row count is within 10% of the previous night: `aws s3 cp ... - | zcat | wc -l`. Expected: within tolerance.

## Rollback

Re-running the job overwrites the day's partition and is safe before 04:00 UTC. **Point of no return: after 04:00 UTC the downstream warehouse load starts; do not delete or overwrite the partition after that time.** If the load has started, stop it with `kubectl scale deploy/warehouse-loader -n data --replicas=0` (irreversible for in-flight loads; they must be restarted from the last committed batch), then escalate.

## Escalation

Page the data platform lead if the manual job fails twice or if the partition is missing after 04:00 UTC. Include the job name, the error line, and the S3 path in the page.

### D2 — Customer email

Subject: Checkout outage on 1 July — resolved

Dear [Name],

Between 14:05 and 14:45 UTC on 1 July, about 12% of card checkout attempts in the EU failed. The cause was connection-pool exhaustion during a payment-provider latency spike; no card data was lost and no duplicate charges were created.

We failed over to the secondary provider at 14:32 and the error rate returned to normal by 14:45. Since then we have raised the pool limit, added an alert on pool saturation, and written a failover runbook that the on-call team tested.

Please confirm that your finance team has reconciled 1 July transactions; if you see duplicates, reply to this email and we will investigate the same day.

We are sorry for the disruption.

[Name], [Role]

### D3 — Handover pack

| Artefact | Owner field | Last verified | Acceptance test |
|---|---|---|---|
| Handover index (one page, links to all) | Client platform lead | Date | A client engineer finds the rollback runbook in under 2 minutes |
| Runbooks (one per alert) | On-call lead | Date + release | Client engineer performs the procedure in staging while you watch |
| API/interface reference | Service owner | Date + version | Client engineer makes one success and one failing call from the docs alone |
| Decision records | Tech lead | Date | Client engineer explains why the queue is managed, without asking you |
| Access inventory + known issues | Engagement lead | Date | Client engineer confirms every row and revokes your credentials on the last day |

Each row also needs a named owner, not a team. The acceptance test is the proof; a document nobody has used is a draft.
