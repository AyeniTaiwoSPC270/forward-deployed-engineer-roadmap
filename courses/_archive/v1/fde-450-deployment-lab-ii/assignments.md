# FDE-450 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-450/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **one thing you promised in the scope freeze and did not deliver**, and why. Honest scope accounting is the skill being assessed; hiding it is the fastest way to fail this course.

---

## `A1` · Assignment — Kickoff pack · 20 pts · set W100 · due W100 Sun

**Do this:** convert your `FDE-440` solution design into an execution plan:

1. **Scope freeze:** the exact list of what ships by W104, each item with a definition of done.
2. **Work breakdown:** every item split into tasks ≤6 hours, with dependencies.
3. **Risk register:** 8 risks; the top 3 with a trigger, a mitigation, and a fallback.
4. **Environment plan:** hosts, services, data, access, and what you need on day one.
5. **Quality bar:** the tests, security checks and docs that gate "done".
6. **Milestones:** end-of-week state for W101–W104.

**Submit:** `A1/KICKOFF.md`, `A1/WBS.csv` (task, estimate, dependency), `A1/NOTES.md`.

**Rubric (20):** 7 scope is frozen and unambiguous · 5 breakdown is realistic at 12 h/week · 4 risks have real fallbacks · 4 quality bar is checkable · (0) notes within above.

---

## `A2` · Assignment — Change request + AI integration · 15 pts · set W101 · due W102 Sun

**Scenario:** in week 102 the customer asks for a new feature (released with the brief). You cannot extend the deadline.

**Do this:**
1. **Impact analysis:** what it costs (hours), what it touches, what it puts at risk.
2. **Trade decision:** what you will cut or defer to fit it, written as a proposal to the customer.
3. **Updated plan:** the revised scope freeze, dated.
4. **AI integration:** the feature from `FDE-430` running in the delivered product, with eval results and a fallback when the model is down.

**Submit:** `A2/CHANGE-REQUEST.md`, `A2/REVISED-SCOPE.md`, `A2/EVAL.md`, `A2/NOTES.md`.

**Rubric (15):** 6 impact analysis is quantified · 5 trade decision is explicit (not "we'll try to fit it in") · 4 AI integration works with eval evidence · (0) notes within above.

---

## `Q1` · Quiz — 10 pts · due W103

8 questions: scope trade-offs, handover quality, graceful degradation, what to do when the metric misses.

---

## `P1` · Project — The delivery · 55 pts · set W100 · due W104 Sun

**Goal:** the second full engagement — proposed, built, delivered, measured.

**Deliverables:**

| # | Item |
|---|---|
| 1 | Live system meeting the frozen scope, on the customer's data |
| 2 | Full stack: pipeline → API → UI → AI, deployed |
| 3 | AI feature with eval results and graceful degradation |
| 4 | Tests + CI green; security pass complete (`FDE-340` audit list) |
| 5 | `HANDOVER.md` — runbook, docs, known issues, next slice |
| 6 | `VALUE-REPORT.md` — the promised metric, before and after, honestly |
| 7 | Demo (live) + `RETRO.md` |

### Rubric (55)

| Criterion | Pts |
|---|---|
| Live system meets frozen scope, works on customer data | 14 |
| Full stack integrated and deployed | 10 |
| AI feature degrades gracefully and is evaluated | 8 |
| Tests, CI, security pass | 8 |
| Handover pack sufficient for a stranger | 8 |
| Demo + value report against the success metric | 7 |

---

## Passing requirements

- ≥70/100, **and**
- delivered within the frozen scope (or with a documented, customer-accepted trade for the change request), **and**
- the value report states the metric honestly — including "it did not move", with an explanation, **and**
- the handover pack works without you.

## What "value report" means here

Not "users liked it". The number you named in `FDE-440`: baseline, target, measured result, method, and the caveats. A missed target with a clear explanation scores higher than an unmeasured success claim.
