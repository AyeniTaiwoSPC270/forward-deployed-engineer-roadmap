# Infrastructure as Code & Observability

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2.5 (60 hours) |
| **Weeks** | 63–67 · 31 Jan – 5 Mar 2028 |
| **Prerequisites** | FDE-320 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

Manual infrastructure is a story you cannot repeat and cannot rebuild at 2 a.m. Terraform turns your deployment into a file you can review, diff and re-run. Observability turns "the customer says it's slow" into a number. Together they are what lets an FDE hand a working system to someone else and walk away.

## Learning outcomes

1. Describe infrastructure in Terraform: providers, resources, variables, outputs, state.
2. Read a `terraform plan` and predict exactly what will be created or destroyed — before applying.
3. Structure a small module and use remote state safely.
4. Instrument an application with structured logs, metrics and traces.
5. Build a dashboard and one alert that fires on something that actually matters.
6. Use the three pillars to answer "is it broken, and where?" in under five minutes.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **63** | Terraform basics: HCL, plan/apply, state, variables | HashiCorp **Terraform tutorials** "Get Started — AWS" (developer.hashicorp.com) | — |
| **64** | Modules, outputs, remote state, drift, `import` | Terraform docs "Modules" + "State" · Terragrunt-style layout articles | `A1` |
| **65** | Logging: structured logs, levels, correlation IDs | Google SRE Book ch. 16 · OpenTelemetry docs "Logs" | `A2` |
| **66** | Metrics + traces: Prometheus, Grafana, OpenTelemetry | Prometheus docs "Getting started" · Grafana tutorials · OTel "Concepts" | `Q1`, `Q2` |
| **67** | Dashboards, alerting, SLOs, exam, project | Google SRE Book ch. 4 (SLOs) + ch. 5 (alerting) | `E1`, `P1` |

## Method

- **Read the plan out loud.** "It will destroy the database" is a sentence you want to say *before* applying, not after.
- **Never `terraform apply` on a Friday.** Not a joke; this is the rule you'll break once and remember forever.
- **Alert on symptoms, not causes.** "Error rate > 2% for 5 min" beats "CPU > 80%" — CPU is not a customer problem.
- **One dashboard per question.** If a panel does not answer a question you actually ask, delete it.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W64 | W64 Sun | Terraform config for a VM + network + firewall + storage, with variables, outputs and a module, applied then destroyed |
| `A2` | Assignment | 20 | W65 | W65 Sun | Instrument `opsboard-api` with structured JSON logs and correlation IDs; write 5 example queries |
| `Q1` | Quiz | 10 | W66 | W66 Fri | 8 questions: state, plan semantics, drift, module inputs |
| `Q2` | Quiz | 10 | W66 | W66 Fri | 8 questions: metric types, alert design, trace propagation |
| `E1` | Exam | 20 | W67 | W67 Fri | 60 min: given a plan output + a dashboard screenshot, find the destructive change and the misleading panel |
| `P1` | Project | 20 | W63 | W67 Sun | **`opsboard-observability`** — Terraform + Prometheus/Grafana stack, one dashboard, two alerts, one written SLO |
| | | **100** | | | |

## Passing criteria

- ≥70/100.
- `terraform plan` on a fresh clone is reproducible and contains no unexpected destroys.
- The dashboard answers three named questions in a written `QUESTIONS.md`.
- At least one alert has a documented runbook link and a "what to do when it fires" paragraph.

## Portfolio artefact

**`opsboard-observability`** — the artefact that most distinguishes a junior from a deployable engineer. A candidate who can show an SLO, a dashboard and an alert runbook reads as someone who has operated something.

## Deload guidance

Weeks 64 and 66 are the natural cut points. If you are behind, drop the Terraform module refactor (`A1` stretch) and one alert, never the logging work (`A2`) — logs are what you'll actually use in a customer incident.

## Next

`FDE-340 Security & Reliability Fundamentals` — week 68.
