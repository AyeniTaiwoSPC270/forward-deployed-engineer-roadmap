# FDE-490 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-490/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **a decision you reversed** during the capstone and what evidence changed your mind. A capstone with no reversals usually means no measurement.

---

## `A1` · Assignment — Engagement charter · 10 pts · set W105 · due W106 Sun

**Do this:** before you build anything:

1. **The user:** who they are, what they do today, how you have access to them (5+ sessions required later).
2. **The problem:** the workflow you are changing, with the current cost (time per week, errors, or waiting).
3. **Baseline:** the number you will move, measured **now**, with the method.
4. **Success metric:** target, threshold for "worked", threshold for "failed".
5. **Scope:** what ships in 9 weeks; **non-goals:** at least 5.
6. **Risks:** 6, with the one that could kill the project named explicitly.
7. **Architecture sketch:** how your existing artefacts combine.

**Submit:** `A1/CHARTER.md`, `A1/baseline.csv|md` (the raw measurement), `A1/NOTES.md`.

**Rubric (10):** 4 problem and baseline are real and measured · 3 scope/non-goals credible for one person in 9 weeks · 2 architecture reuses your artefacts sensibly · 1 notes.

---

## `A2` · Assignment — Integration report · 10 pts · set W106 · due W108 Sun

**Do this:** after joining pipeline → API → UI into one deployed system:

1. **Architecture diagram** — every component, every arrow, what protocol.
2. **8 decisions** — context, options considered, choice, consequences (ADR format).
3. **What broke** — the integration failures you hit (data shape mismatch, auth between services, timezone bugs, CORS, schema drift) and how each was resolved.
4. **What you'd design differently** if you started today.

**Submit:** `A2/ARCHITECTURE.md` + diagram, `A2/decisions/`, `A2/INTEGRATION.md`, `A2/NOTES.md`.

**Rubric (10):** 4 diagram is accurate and complete · 3 decisions show real alternatives · 2 integration failures are specific · 1 notes.

---

## `A3` · Assignment — AI layer report · 10 pts · set W108 · due W110 Sun

**Do this:**
1. **Eval results:** the eval set (size, how built, when frozen), metrics, and the baseline comparison.
2. **Failure taxonomy:** every failure category with counts and one example each.
3. **Cost:** per 1,000 interactions, monthly at the user's actual volume.
4. **Fallback:** what happens when the model is unavailable or slow; proven by a test.
5. **What you chose not to build** and why (e.g. fine-tuning, agents, streaming).

**Submit:** `A3/AI-REPORT.md`, `A3/eval/` (the harness and data), `A3/NOTES.md`.

**Rubric (10):** 4 eval is real, sized, and frozen before tuning · 3 failure taxonomy is honest · 2 cost is measured not estimated · 1 notes.

---

## `Q1` · Quiz — 10 pts · due W111 Fri

10 questions drawn from your own capstone: architecture trade-offs, evaluation validity, what you'd do with 3 more weeks, how you'd onboard a second engineer.

**Rubric (10):** 6 answers are specific to your system · 4 reasoning holds up (no generic textbook answers).

---

## `P1` · Project — The engagement · 60 pts · set W105 · due W114 Sun

### Deliverables

| # | Item | Notes |
|---|---|---|
| 1 | Live product | URL or one-command local run, documented |
| 2 | Real usage | ≥5 sessions with a real user, logged with dates and observations |
| 3 | Value report | baseline → result, method, caveats |
| 4 | Handover pack | runbook, docs, known issues, next slice |
| 5 | Writeup | 8–12 pages: problem, approach, decisions, results, limits |
| 6 | 20-min defence | live, with hard questions |

### Rubric (60)

| Criterion | Pts |
|---|---|
| Real user, real problem, evidenced discovery | 10 |
| Live, deployed, working on real data | 12 |
| AI feature grounded, evaluated, cited, degrades gracefully | 10 |
| Measured outcome vs the week-106 baseline | 10 |
| Handover pack sufficient for a stranger | 8 |
| Writeup + defence: honest, specific, survives questions | 10 |

---

## Integrity (non-negotiable)

- **No fabricated usage.** Sessions are logged with dates; a defence question will probe them.
- **Permission only** for real customer or personal data; anonymise anything public.
- **AI assistance is allowed**, but every component must be explicable line by line.
- **Plagiarism** of another project's code without attribution and understanding is a fail.

## Passing requirements

- ≥70/100, **and**
- live and reachable, **and**
- ≥5 documented real usage sessions, **and**
- value report includes the baseline and the honest result, **and**
- you can name three things still wrong with it, unprompted.
