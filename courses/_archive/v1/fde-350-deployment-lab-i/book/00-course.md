# Customer Deployment Lab I

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2 (48 hours) |
| **Weeks** | 72–75 · 27 Mar – 23 Apr 2028 |
| **Prerequisites** | FDE-320 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

Everything so far has been your code, your repo, your laptop. This is the first course where the constraint is someone else's: a fixed environment, a real dataset you did not design, a deadline you did not set, and a person waiting for a demo. The engineering is deliberately not new — the conditions are.

## Learning outcomes

1. Take an existing app and deploy it into a constrained environment under a written spec.
2. Work from a customer brief rather than a feature list: extract requirements, assumptions and unknowns.
3. Handle messy data: profile it, clean it defensibly, document what you changed and why.
4. Produce a demo that runs live and a fallback that runs if the demo breaks.
5. Write the handover document a customer's team could use without you.
6. Manage a 4-week engagement: scope, cut, deliver, and say what you didn't do.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **72** | Brief analysis, scoping, environment survey, risk list | YC Startup School "How to talk to users" (free) · Shape Up (free online) ch. 1–4 | `A1` |
| **73** | Environment build: constrained deploy, data import, profiling | DuckDB docs (profiling) · `pandas` "10 minutes" | `A2` |
| **74** | Build + integrate; demo rehearsal #1 | Your own FDE-250/310/320 artefacts | `Q1` |
| **75** | Harden, hand over, demo, retrospective | Google SRE "Postmortem culture" | `P1` |

## The scenario

**Brief (fixed, released week 72):** a mid-size support organisation runs 6,000 tickets/month across three teams. They have: a Postgres database you may read, an API you may deploy next to, no internet access from the app host, and an IT policy that forbids new SaaS vendors.

**Your job:** deploy OpsBoard *inside* those constraints, import their ticket data, and give their team-lead one screen that answers "what needs attention today?"

**Constraints that are not negotiable:**

- App host has no outbound internet → dependencies must be vendored/containerised and shipped.
- Database read-only, accessible over the provided connection string, no schema changes.
- 8 GB RAM, 2 vCPU shared.
- Demo is live, in front of the "customer", 10 minutes.

Unknowns are part of the assessment: where the brief is silent, you decide and you record the decision.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 15 | W72 | W72 Sun | Engagement brief: requirements table, assumptions, unknowns, risk list, 4-week plan with cuts |
| `A2` | Assignment | 15 | W73 | W73 Sun | Data profile + import report: row counts, null/duplicate analysis, cleaning decisions, what you refused to clean |
| `Q1` | Quiz | 10 | W74 | W74 Fri | 8 questions on scoping, constraint handling, handover quality |
| `P1` | Project | 60 | W72 | W75 Sun | **The deployment** — running instance in the constrained environment, handover pack, demo recording + live demo, retrospective |
| | | **100** | | | |

### `P1` rubric (60 points)

| Criterion | Pts |
|---|---|
| Runs in the constrained environment, no internet, on the given spec | 15 |
| Correct behaviour against the customer's real (messy) data | 10 |
| Handover pack: runbook, access notes, known issues, next steps | 12 |
| Demo: 10 min, live, with a working fallback recording | 10 |
| Retrospective: what you cut, what you'd do with two more weeks | 8 |
| Data cleaning documented and defensible | 5 |

## Passing criteria

- ≥70/100, **and**
- the deployment runs from the handover document alone (someone else follows it and it works), **and**
- you can state, in one sentence each, the three biggest things you chose not to do and why.

## Portfolio artefact

**The deployment + handover pack.** This is the first artefact framed as customer work rather than coursework: a brief, a constraint, a live system and a document. It is also the direct rehearsal for `FDE-450` and the capstone.

## Next

`FDE-360 Support Engineering & Incident Response` — week 76.
