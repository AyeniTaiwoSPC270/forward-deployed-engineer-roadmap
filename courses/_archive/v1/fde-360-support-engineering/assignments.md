# FDE-360 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-360/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **the first thing you would do at 02:00 with no coffee** — the answer that reveals whether your triage is actually muscle memory.

---

## `A1` · Assignment — Triage pack · 20 pts · set W76 · due W76 Sun

**Do this:** eight realistic complaints about OpsBoard. For each, produce:

| Field | Requirement |
|---|---|
| Verbatim complaint | as the customer said it |
| Restated problem | what is actually broken, in one sentence |
| Severity | S1–S4 with the definition you're using |
| First 3 diagnostic steps | specific commands or screens, in order |
| Evidence you expect | what a healthy result looks like vs a broken one |
| Most likely cause | one, plus one alternative |
| What you'd tell the customer now | two sentences, no jargon |

**The eight complaints (deliberately vague):**
1. "The dashboard is wrong."
2. "It's slow."
3. "Nobody can log in."
4. "Tickets from yesterday are missing."
5. "The AI summary made something up."
6. "We got 500 errors for about ten minutes."
7. "The export has duplicate rows."
8. "It worked yesterday."

**Submit:** `A1/TRIAGE.md` (table per complaint), `A1/NOTES.md`.

**Rubric (20):** 8 restatements are specific and testable · 5 first steps are cheap and correct · 4 severities are consistently applied · 3 notes.

---

## `A2` · Assignment — Communication pack · 20 pts · set W76 · due W77 Sun

**Scenario:** OpsBoard's API is returning 503s for a subset of customers. You are on call. Time zero is 14:00.

**Do this:**
1. **T+15 status update** — internal (team channel).
2. **T+45 status update** — to the affected customer, non-technical.
3. **T+2h resolution notice** — what happened, what you did, what's next.
4. **Customer-facing summary** (150 words) for their ops manager, no jargon.
5. **`COMMS-RULES.md`** — the 6 rules your updates follow, each with a good/bad example from your own writing.

**Each update must contain:** what's affected, what you know, what you don't know, what you're doing, when the next update is.

**Submit:** `A2/` (5 files), `A2/NOTES.md`.

**Rubric (20):** 8 updates contain all five elements every time · 5 tone is calm, specific, non-defensive · 4 customer version is genuinely understandable · 3 notes.

**Marked down:** "we're looking into it" with no ETA; blaming another team; technical detail the customer cannot act on.

---

## `Q1` · Quiz — 15 pts · due W77 Fri

10 questions: severity definitions, incident roles, escalation triggers, what makes a postmortem blameless and useful, status update timing.

---

## `P1` · Project — `incident-sim` · 30 pts · set W76 · due W78 Sun

**Goal:** portfolio artefact **#13** — a real incident, handled properly, documented.

**Setup:** the provided `opsboard-broken` image has a genuine fault (you don't know which; it's one of: a connection pool leak, a missing index after a data growth spike, a bad migration, or a memory leak in the AI path).

**Do this:**
1. **Timeline:** timestamps for detection → first action → mitigation → resolution. Real timestamps, not reconstructed later.
2. **Comms log:** every update you sent, at real intervals.
3. **Postmortem:** impact, timeline, root cause (5 whys, and the systemic cause), what went well, what didn't, action items.
4. **Action items:** 3, each with an owner, a date, and a way to verify it's done.
5. **The fix:** a PR that resolves the root cause, with a test that would have caught it.

**Submit:** `P1/TIMELINE.md`, `P1/POSTMORTEM.md`, `P1/comms/` , the fix PR link or diff, `P1/NOTES.md`.

**Rubric (30):** 8 detection-to-mitigation is fast and sensible · 7 root cause goes deeper than the symptom · 6 action items are specific and verifiable · 5 comms are timely and useful · 4 the test would actually have caught it.

---

## `E1` · Exam — 15 pts · due W78 Sun

45 min, live: a broken service and a "customer" (a script or a person) sending messages. You must triage, send two updates, and state the next step. Recorded or observed.

**Rubric (15):** 6 triage is structured · 5 updates contain the five elements · 4 you did not guess out loud, you stated what you'd check.

---

## Passing note

The hardest graded behaviour is restraint: stating "I don't know yet, here's how I'll find out, next update at 14:30" instead of inventing a cause. That sentence is the whole course.
