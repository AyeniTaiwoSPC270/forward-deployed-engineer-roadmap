# FDE-300 — Technical Communication

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. A is concepts, B is produce-and-repair, C is diagnosis from a document, D is full artefacts. No computer, no notes.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Name the three readers of a technical document and the one question each is trying to answer. Why does a document written for all three usually serve none?

**A2.** Explain "claim first" using a before/after pair of your own. What does the reader gain when the conclusion is in the first sentence?

**A3.** A runbook step says: "Check the logs and restart the pod if there are errors." List three distinct defects in that sentence and rewrite it as two steps.

**A4.** What is the difference between a tutorial and a reference? Give one symptom of a document that mixes them, and the fix.

**A5.** An ADR's consequences section says "it is faster". Rewrite it as a consequence a successor could act on, including one cost.

**A6.** Why does an incident update promise a time for the next update rather than saying "soon"? What does a missed update communicate, regardless of the actual incident state?

---

## Section B — Produce and repair (25 marks)

**B1.** (5 marks) Rewrite as a four-line incident update. Incident: checkout failing for about 30% of EU card payments since 14:05 UTC; it is now 14:47 UTC; the team is failing over to the secondary payment provider; the next update will be at 15:00 UTC; severity sev1. Include the duration in the update.

**B2.** (5 marks) A runbook's procedure reads:

> 1. Run `kubectl get pods` and `kubectl logs deploy/api` if the pod is crashing.
> 2. Run `psql -c 'truncate table sessions'`.
> 3. Set `<DB_HOST>` and restart.

List five distinct defects, using the validator's vocabulary, and give the corrected step for the destructive one.

**B3.** (5 marks) A README contains: a title, one paragraph of architecture history, a screenshot, and a link to `docs/`. Using the audit's required sections, name the three missing sections and write the minimum content for each (one line of prose or one command each).

**B4.** (5 marks) For `POST /v1/payments/{id}/refund`, write the error table for: unknown payment, refund larger than the remaining balance, and a duplicate idempotency key with a different body. Give status code, condition, and one sentence on whether the client should retry.

**B5.** (5 marks) Turn these notes into a claim-first paragraph of at most four sentences: p95 latency was 2.1 s; connection pool was 10; pool saturation at 100% at peak; staging test at 40 connections gave 340 ms; database allows 100 connections; three instances.

---

## Section C — Diagnosis (25 marks)

For each document, state the defect, the consequence in the reader's hands, and the fix. 5 marks each.

**C1.** A runbook's verification section says: "Confirm the service is healthy." The alert fires again 20 minutes after a successful-looking recovery.

**C2.** An API reference documents the success response and the 400 error, but not idempotency, rate limits, or eventual consistency. The first integration partner ships a retry loop that double-charges customers.

**C3.** An ADR from eighteen months ago says "use the vendor's managed queue". The vendor has since tripled its price and the team is re-arguing the decision from scratch. The record has no context or consequences sections.

**C4.** During a sev2 incident, the last stakeholder update was 70 minutes ago and said "investigating". The account manager has escalated twice.

**C5.** A handover pack is a wiki with 40 pages, no index, no owners, and no last-verified dates. Two weeks after handover, the client's team cannot find the rollback procedure and calls you at 2 a.m.

---

## Section D — Artefacts (25 marks)

**D1.** (10 marks) Write a complete runbook for this failure: the nightly export job produces no file. It must include purpose/trigger, pre-check, procedure with expected output, verification, rollback (or an explicit statement that there is none and why), and escalation. Use numbered steps with exact commands and one irreversible marker where relevant.

**D2.** (8 marks) Write a customer email about a 40-minute checkout outage that affected 12% of EU transactions and is now resolved. Include impact, duration, cause at the level you can defend, what you have changed, and one thing you need from the customer. Maximum 150 words.

**D3.** (7 marks) You are handing over a service in two weeks. List the five artefacts in your handover pack, the owner and last-verified field each needs, and the acceptance test that proves the client can use it without you.

---

*End of paper. Total 100 marks. Pass 70.*
