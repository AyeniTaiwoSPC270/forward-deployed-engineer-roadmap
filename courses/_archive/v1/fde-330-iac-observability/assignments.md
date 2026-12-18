# FDE-330 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-330/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **what the `plan` said before you applied** — the plan output is the evidence that you knew what you were doing.

---

## `A1` · Assignment — Terraform for a real environment · 20 pts · set W63 · due W64 Sun

**Do this:** describe the FDE-310 VM environment in Terraform:

1. Provider configured, version pinned.
2. `variables.tf`: region, instance size, SSH key path, allowed CIDRs. `terraform.tfvars.example` committed, real tfvars gitignored.
3. `main.tf`: VM/instance, network, subnet/firewall, storage, and a static IP.
4. A local `module "app_host"` with clean inputs/outputs.
5. `outputs.tf`: public IP, hostname, SSH command.
6. Remote state (S3/GCS bucket + lock) configured and documented.
7. `EVIDENCE.md`: the plan output for create, the plan after a no-op change (**must be empty**), and the destroy.

**Requirements:** `terraform fmt` and `terraform validate` clean; no secrets in state committed to git; no resource created outside Terraform afterwards.

**Submit:** the module, `A1/EVIDENCE.md`, `A1/NOTES.md`.

**Rubric (20):** 8 config is complete and idiomatic · 4 module boundaries sensible · 4 state handled safely · 2 evidence shows a clean no-op plan · 2 notes.

**Anti-patterns:** hardcoded IDs, `count` for what should be `for_each`, no version pin, local state only.

---

## `A2` · Assignment — Instrument OpsBoard · 20 pts · set W64 · due W65 Sun

**Do this:**
1. **Structured logs:** JSON, with `timestamp`, `level`, `service`, `request_id`, `user_id` (hashed/id only), `route`, `status`, `duration_ms`. No PII, no secrets.
2. **Correlation:** a `request_id` generated at the edge, propagated to logs (and to the LLM calls in later courses).
3. **Metrics:** request count, duration histogram, error count — by route and status class. Plus one business metric (tickets created/closed).
4. **Traces:** OpenTelemetry spans for the request → DB → external call path.
5. `QUERIES.md`: 5 log queries that answer real questions (slowest route, error spike by user, 5xx over time, etc.) written in your log tool's query language.

**Submit:** the instrumented service, `A2/QUERIES.md`, `A2/LOG-SAMPLE.jsonl` (10 lines proving the shape), `A2/NOTES.md`.

**Rubric (20):** 8 log structure and correlation · 5 metrics are meaningful (histograms, not averages) · 4 traces connect the path · 3 `QUERIES.md` answers real questions.

---

## `Q1` · Quiz — 10 pts · due W66

8 questions: state locking, drift, `plan` semantics, `for_each` vs `count`, module inputs/outputs, why `terraform destroy` on prod is a bad day.

---

## `Q2` · Quiz — 10 pts · due W66

8 questions: counter vs gauge vs histogram, percentile vs mean latency, trace/span propagation, symptom-based alerting, cardinality problems.

---

## `E1` · Exam — 20 pts · due W67 Fri

60 min: you are given a `terraform plan` output and a dashboard screenshot.
1. Find the destructive change in the plan and say what it would do to production.
2. Identify the two panels that answer no real question, and one that is misleading (mean latency hiding a tail).
3. Write one alert rule that would catch the incident implied by the dashboard.

**Rubric (20):** 8 destructive change found with consequence · 6 panel critique with reasoning · 6 alert rule is symptom-based and actionable.

---

## `P1` · Project — `opsboard-observability` · 20 pts · set W63 · due W67 Sun

**Goal:** portfolio artefact **#11** — the artefact that makes you look operable.

**Deliverables:**
1. Terraform (from `A1`) extended with the observability stack: Prometheus + Grafana (compose or managed), scraping OpsBoard.
2. **One dashboard** with 6 panels max, each answering a named question in `QUESTIONS.md`.
3. **Two alerts:** one availability (error rate), one saturation or business (queue backlog / tickets unanswered > N hours), each with a runbook link.
4. **One SLO** written down: "99% of ticket-list requests < 800 ms over 28 days", with the SLI definition and the error budget.
5. **`RUNBOOK.md`** for each alert: what it means, 3 checks, mitigation, when to escalate.
6. A demo: one deliberate failure injected, screenshot of the alert firing and the dashboard showing it.

**Submit:** the project, `P1/QUESTIONS.md`, `P1/SLO.md`, `P1/RUNBOOK.md`, `P1/NOTES.md`.

**Rubric (20):** 6 dashboard answers its questions · 5 alerts are symptom-based with runbooks · 4 SLO is correctly defined (SLI, target, window, budget) · 3 injected failure is visible in the data · 2 notes.

---

## Passing note

A dashboard that nobody can read is worse than no dashboard. The test is: hand it to someone who has not seen OpsBoard and ask them "is it healthy right now?" — they should answer in under 30 seconds.
