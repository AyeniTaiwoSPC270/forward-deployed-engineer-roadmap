# Customer Deployment Lab II

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2.5 (60 hours) |
| **Weeks** | 100–104 · 16 Oct – 19 Nov 2028 |
| **Prerequisites** | FDE-430 · FDE-440 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

`FDE-350` deployed a known application into a constrained environment. This one deploys an *unknown* one: you take last month's solution design and discovery pack and actually build and ship it, end to end, in five weeks. It is the last rehearsal before the capstone, with the full stack — data, API, UI, AI, deploy, handover.

## Learning outcomes

1. Deliver a scoped engagement from written design to live system inside a fixed deadline.
2. Integrate the whole stack: pipeline → API → UI → AI feature, deployed and observed.
3. Manage trade-offs under time pressure and record each decision with its cost.
4. Run a customer-facing demo, take feedback in the room, and commit to a next slice.
5. Hand over a system with runbooks, docs, tests and known issues.
6. Prove value against the success metric you promised in `FDE-440`.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **100** | Kickoff, scope freeze, environment, skeleton deploy | Your `FDE-440` design · `FDE-320` pipeline templates | `A1` |
| **101** | Core build: data → API → UI happy path | Your `FDE-410`/`FDE-230` artefacts | — |
| **102** | AI feature integration + eval | Your `FDE-430` harness | `A2` |
| **103** | Hardening: security pass, observability, tests, demo dry-run | `FDE-340`/`FDE-330` checklists | `Q1` |
| **104** | Demo, handover, retrospective | `FDE-360` postmortem format | `P1` |

## The scenario

**Brief:** your `FDE-440` proposal, now approved. The customer has signed off the phases and the success metric; the deadline is real; the budget is one engineer for five weeks.

**New this time:**

- The AI feature must degrade gracefully — if the model is unavailable, the product still works.
- The customer will ask for one change mid-engagement (released week 102). You must handle it by trading scope, not by working more hours.
- The demo includes the customer's own data, not yours.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W100 | W100 Sun | Engagement kickoff pack: scope freeze, work breakdown, risk register, environment plan, definition of done |
| `A2` | Assignment | 15 | W102 | W102 Sun | Mid-engagement change request: written impact analysis, scope trade decision, updated plan — plus the AI integration with eval results |
| `Q1` | Quiz | 10 | W103 | W103 Fri | 8 questions: scope trade-offs, handover quality, graceful degradation |
| `P1` | Project | 55 | W100 | W104 Sun | **The delivery** — live system, handover pack, demo, value report against the promised metric, retrospective |
| | | **100** | | | |

### `P1` rubric (55 points)

| Criterion | Pts |
|---|---|
| Live system meets the frozen scope, works on customer data | 14 |
| Full stack integrated: pipeline, API, UI, AI, deployed | 10 |
| AI feature degrades gracefully and is evaluated | 8 |
| Tests + CI green; security pass complete | 8 |
| Handover pack: runbook, docs, known issues, next slice | 8 |
| Demo + value report against the success metric | 7 |

## Passing criteria

- ≥70/100, **and**
- delivered inside the frozen scope with the change request handled by a documented trade, **and**
- the success metric is measured on real data and reported honestly (including if it missed), **and**
- the handover pack is sufficient for a stranger to operate the system.

## Portfolio artefact

**The delivery** — live system + handover + value report. Together with `FDE-440`'s proposal, this is a complete engagement: proposed, built, delivered, measured. Very few junior candidates can show that.

## Semester 4 exit gate

- [ ] `ticket-pipeline` runs and is idempotent
- [ ] `ticket-ai` has a baseline comparison and a cost sheet
- [ ] `support-copilot-retrieval` has measured recall@5 ≥ 0.80
- [ ] `discovery-pack` proposal written and pitched
- [ ] One full delivery with value report
- [ ] Portfolio ≥ 8 repos, each with a README a stranger can follow

Any box empty → two repair weeks before `FDE-490`.

## Next

`FDE-490 Capstone: Forward Deployed Engagement` — week 105.
