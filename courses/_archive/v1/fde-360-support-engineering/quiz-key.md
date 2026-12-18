# FDE-360 · Answer Key

## `Q1` (15)

1. **(2)** S1 total outage or data loss for all users (API 503 for every customer); S2 major feature down for many (AI summaries fail for one tenant); S3 degraded or workaround exists (slow exports); S4 cosmetic or single-user (one user's avatar). Labels may differ — the *consistency* is what is marked.
2. **(1)** Declare it — name an incident lead (you, if alone) and start a timeline.
3. **(2)** What is affected; what you know; what you don't know; what you're doing; when the next update is. (Four required; five acceptable.)
4. **(1)** Every 15–30 minutes; if nothing has changed, say exactly that and when the next update will be — silence reads as incompetence.
5. **(2)** Restore service first (rollback, failover, disable the feature), then find the cause. Wrong when the mitigation would destroy evidence of data corruption, or when the "fix" would make data worse.
6. **(1)** Blameless: no individuals at fault, systems and decisions examined. Useful: specific, dated, owned action items and a root cause deeper than the symptom.
7. **(2)** The second — it is specific, verifiable, and tied to a real failure. "Improve monitoring" has no owner, no date, and no definition of done.
8. **(1)** "I don't know yet — I've ruled out X and Y; I'm checking Z; next update at HH:MM."
9. **(1)** When it exceeds your authority or knowledge, when it affects more customers than you can assess, or when a fix needs a change you're not allowed to make — escalate to the on-call lead/owner, early rather than late.
10. **(2)** "What number did you expect, and what does it show?" and "when did it last look right?" — both turn a vague claim into a falsifiable one.

---

## `E1` (15)

1. **(6)** 2 for a defensible severity, 2 for two distinct hypotheses, 2 for cheap first checks.
2. **(5)** 2.5 each: all elements present and timed; no guessing presented as fact.
3. **(4)** 2 for a concrete next step, 2 for naming what you don't know.

**Total 15.** Below 11 → redo `A2` with a recorded read-aloud check.

## Semester 3 exit gate

Log all six courses; any course below 70 triggers the repair protocol in `ACADEMIC-POLICY.md` §9.
