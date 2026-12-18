# FDE-340 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-340/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **the evidence for every finding**: a request/response, a line number, or a command output. "Looks vulnerable" scores zero.

**Integrity rule:** only attack your own systems and the provided containers. Testing a service you do not own, even "just to check", is a course failure regardless of marks.

---

## `A1` · Assignment — Self-audit · 20 pts · set W68 · due W69 Sun

**Do this:** run 10 checks against `opsboard` and record evidence for each:

| # | Check |
|---|---|
| 1 | Can user A read user B's ticket by changing the ID? |
| 2 | Does any endpoint leak stack traces or SQL on error? |
| 3 | Are secrets anywhere in the repo or the image layers? |
| 4 | Do dependencies have known CVEs? (`pip-audit`, `npm audit`) |
| 5 | Are security headers present? (CSP, HSTS, X-Content-Type-Options) |
| 6 | Is there any rate limiting on login? |
| 7 | Are passwords and tokens absent from logs? |
| 8 | Is input validated server-side (not just in the form)? |
| 9 | Is CORS restricted, or `*` with credentials? |
| 10 | Does the DB user have more privileges than it needs? |

For each: **result** (pass/fail), **evidence**, **severity**, **fix** (with the commit that fixes it, if you fixed it).

**Submit:** `A1/AUDIT.md` (the 10-row table), `A1/NOTES.md`.

**Rubric (20):** 8 checks are real and evidenced · 5 severity judgements are sane · 4 fixes are correct where applied · 3 notes.

---

## `A2` · Assignment — Reliability pass · 20 pts · set W69 · due W70 Sun

**Do this,** each with a test that proves it:
1. **Timeouts** on every outbound call (DB, HTTP, LLM) — no unbounded waits.
2. **Retries with exponential backoff + jitter** on transient failures only; never on 4xx.
3. **Idempotency:** closing a ticket twice is safe; document the mechanism (idempotency key or state check).
4. **Rate limiting** on write endpoints and login, with a 429 and `Retry-After`.
5. **Graceful degradation:** if the AI feature is unavailable, the ticket page still works and says so.
6. **Bulkhead:** one slow dependency cannot exhaust the whole worker pool.

**Submit:** the code + tests, `A2/RELIABILITY.md` (each mechanism → the test that proves it → what happens without it), `A2/NOTES.md`.

**Rubric (20):** 7 mechanisms correctly implemented · 7 tests actually prove the behaviour (not just call it) · 3 degradation is visible to the user · 3 notes.

**Trap:** a retry test that only asserts "it retried" without checking it stopped after N attempts and did not retry a 400.

---

## `Q1` · Quiz — 15 pts · due W70 Fri

12 questions: injection vs XSS vs SSRF, authn vs authz, IDOR, secret rotation, retry storms, idempotency keys, why 5xx should not be retried blindly.

---

## `P1` · Project — `opsboard-security-review.md` · 25 pts · set W68 · due W71 Sun

**Goal:** portfolio artefact **#12** — a written review you could hand a customer's security team.

**Deliverables:**
1. **Threat model:** data-flow diagram with trust boundaries, and a STRIDE-lite table (asset → threat → mitigation → residual risk).
2. **Findings table:** ID, title, severity (Critical/High/Medium/Low), evidence, affected component, remediation, status (fixed / accepted / deferred).
3. **Remediation log:** what you fixed, the commit, the verification.
4. **Residual risk statement:** what is still exposed and why you accepted it.
5. **One-page executive summary** for a non-technical reader.

**Requirements:** minimum 8 findings, at least 2 High; every "fixed" has a verification step; no finding is "use a WAF" without specifics.

**Submit:** `P1/SECURITY-REVIEW.md` + diagram, `P1/NOTES.md`.

**Rubric (25):** 8 threat model is specific to this system · 7 findings are real and evidenced · 6 remediations verified · 2 executive summary is readable by a non-engineer · 2 notes.

---

## `E1` · Exam — 20 pts · due W71 Fri

60 min: a 200-line vulnerable service is provided. Find 5 issues, rank them, and write the fix (code or precise instruction) for the top 2.

**Seeded issues:** SQL string interpolation, missing ownership check, secret in a config default, `pickle.loads` on user input, verbose error returned to the client.

**Rubric (20):** 10 five issues found · 6 ranking justified by exploitability × impact · 4 fixes are correct and complete.

---

## Passing note

The single most valuable habit from this course: before you show a customer anything, spend ten minutes trying to break your own work. It changes what you build, not just what you fix.
