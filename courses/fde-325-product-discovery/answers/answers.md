# FDE-325 — Product Discovery · Answer book

Model answers with mark allocation. The arithmetic is marked on method; a bare number is worth half.

---

## Section A

**A1 (5).** Desirability → interviews and a fake-door test; viability → unit economics and a willingness-to-pay conversation about current spend; feasibility → a spike with the real data; usability → a prototype test with five users (2.5). Teams skip desirability because feasibility feels like progress and the client has already asserted demand (1.5). It is the expensive one because a feasible product nobody wants has consumed the whole budget (1).

**A2 (5).** "Tell me about the last time you planned routes. Walk me through it." / "What does the spreadsheet make hard?" / "What do you spend on this today — tools, overtime, mistakes?" One and a half marks each for the rewrite, half for removing the hypothesis.

**A3 (5).** Template: when [situation], [person] needs to [progress], but [obstacle], which costs [evidence]. Testable means a specific situation and person, a measurable cost, and no solution words (3). The cost slot must have a number with a source — interview count × minutes × loaded rate, or a system metric (2).

**A4 (5).** Job: keep customers informed without spending the afternoon on the phone. Task: update the status field. Solution: an SMS template with a one-click send. One and a half each, half for the distinction that the job survives a change of solution.

**A5 (5).** Each peek is another test; at alpha 0.05 with many looks the family-wise false-positive rate climbs toward 1 (2). Peeking also stops on noise, so the effect estimate is biased upward (1.5). Fix: fix the sample in advance, use a sequential design with adjusted boundaries, or pre-register one analysis (1.5).

**A6 (5).** The Musts are a wish list, not a scope: the team has not made the trade-off (2). The facilitator returns to the goal and the capacity, asks which Musts deliver the outcome, and moves the rest to Should/Won't with a written reason (2). The cap is the constraint; a Must that does not fit is a Should with better marketing (1).

---

## Section B

**B1 (5).** Treatment = 15% (1). Variance = 0.12×0.88 + 0.15×0.85 = 0.1056 + 0.1275 = 0.2331 (1.5). n = (1.96 + 0.84)² × 0.2331 ÷ 0.03² = 7.84 × 0.2331 ÷ 0.0009 ≈ **2,033 per arm** (2.5).

**B2 (5).** Rates 10% and 12% (1). Pooled = 880/8,000 = 11% (0.5). SE = √(0.11 × 0.89 × (2/4,000)) = √0.00004895 ≈ 0.006996 (1.5). z = 0.02 ÷ 0.006996 ≈ **2.86**; p ≈ **0.0043** (1.5). p < 0.05 and the lift is positive → **ship** (0.5). Note the sample exceeds the 2,033 planned, so the test was adequately powered.

**B3 (5).** A = 4,000 × 2 × 0.8 ÷ 5 = **1,280**. B = 1,000 × 3 × 0.5 ÷ 2 = **750**. A ranks first (3). Challenge A's reach first: "all 4,000" needs a definition of who actually has the workflow; confidence 0.8 is also optimistic without evidence (2).

**B4 (5).** Musts total 17 ≤ 20 → valid (1.5). Cut the Could (2), then the smaller Should (3) (1.5). A Must cannot be cut without renegotiating the release goal; if it does not fit, it was mislabelled, and the facilitator should re-run the Must conversation rather than silently drop it (2).

**B5 (5).** Missing: empty, permission_denied, concurrent_edit, large_input → not ready (3). Example criterion: "Given a coordinator without the override permission, when they attempt to override a stop, then the action is disabled with an explanation and no request is sent" (2).

---

## Section C

**C1 (5).** Cause: selection bias — participants were chosen by someone with an interest in yes; the sample has no disconfirming cases (2). Impact: a build with no users and a damaged relationship (1.5). Fix: recruit from behaviour logs, include people who stopped using the current process, ask about past actions, and add a fake-door or pilot with a behavioural metric (1.5).

**C2 (5).** Cause: optional stopping — peeking and stopping on a significant result inflates false positives (2). Impact: shipping a null change, and a team that stops trusting experiments (1.5). Fix: fix the sample, analyse once, or use a sequential test with adjusted alpha; record the decision rule before launch (1.5).

**C3 (5).** Cause: reach inflated to the whole customer base and effort estimated by the sponsor of the work (2). Impact: the wrong project first, and a ranking nobody believes (1.5). Fix: define reach as users who will encounter the workflow in the period, use a three-point effort estimate from the people who will build it, and lower confidence when evidence is thin (1.5).

**C4 (5).** Cause: the outcome is unmeasurable ("see things"), no acceptance criteria, no role specificity (2). Impact: two different builds and a review argument (1.5). Fix: rewrite with a specific role and outcome ("see which deliveries are at risk before 9 a.m."), add Given/When/Then criteria, list edges, and require a testable criterion before ready (1.5).

**C5 (5).** Cause: no problem statement — delivery tracked the client's feature list, not the outcome (2). Impact: budget spent, problem unsolved, trust lost (1.5). Fix: write the problem statement with the sponsor before delivery, tie every item to it, and review the outcome metric at the first slice (1.5).

---

## Section D

**D1 (8).** Interview 8–10 coordinators across shifts and tenures, the ops director, one driver, and one customer-service lead; include two who have built their own workaround (3). Guide: last disrupted day, what you did next, hardest part, who else was involved, what happens when it goes wrong (2). Artefacts: the spreadsheet, a screenshot of the WhatsApp flow, the whiteboard photo, the daily report (2). Exit criterion: build only if ≥ 6 of 10 describe the same unprompted pain and 2 will pilot (1).

**D2 (7).** Statement: "When a delivery fails, coordinators need to re-plan the remaining route and tell the customer in under 10 minutes, but they reconcile three channels by hand, which costs about 14 minutes per failure and 40 failures a day." (3). Assumptions: (a) coordinators will accept a suggested re-plan if they can edit one stop — test with a clickable prototype and count edits; (b) the customer message is the real pain, not the route — test by offering a one-click message first; (c) the data needed to re-plan is available in the TMS — kill test: a one-day data audit; if stop-level ETAs are missing, the project cannot work (4, with the kill assumption weighted).

**D3 (6).** Slices: one-click customer message; failed-delivery queue; suggested re-plan with override; route-level ETA; auto-assignment. Scores (reach, impact, confidence, effort): 40×2×0.9÷2 = 36; 40×2×0.8÷3 = 21.3; 40×3×0.5÷6 = 10; 40×1×0.6÷4 = 6; 40×2×0.3÷8 = 3. Order as listed. Not in v1: auto-assignment, optimisation, driver app changes, multi-depot (3).

**D4 (4).** Pack: problem statement, themes and counts, assumptions and results, chosen slice with rejected alternatives, stories and edges, success metric, open questions (2). Kickoff: problem, evidence, scope and non-goals, metric, first two weeks (1). Metric: median minutes from failure to customer notified, baseline measured in discovery, target under 10 (1).

---

## Marking summary

| Section | Marks | Pass suggests |
|---|---|---|
| A | 25 | 17 |
| B | 25 | 17 |
| C | 25 | 17 |
| D | 25 | 17 |
| **Total** | **100** | **70** |

A discovery plan with no disconfirming participants, or a claimed validation with no behavioural metric, cannot exceed half marks in D.
