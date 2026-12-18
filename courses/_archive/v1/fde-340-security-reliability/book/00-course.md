# Security & Reliability Fundamentals

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2 (48 hours) |
| **Weeks** | 68–71 · 6–26 Mar 2028 |
| **Prerequisites** | FDE-330 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

An FDE walks into a customer's environment with a badge and a laptop and is trusted with their data. That trust is a technical obligation: you must know what an injection looks like before you ship one, and you must know how your service fails before the customer finds out. This course is deliberately short and mandatory — nothing here is optional polish.

## Learning outcomes

1. Name and demonstrate the OWASP Top 10 categories that apply to the apps you build.
2. Audit your own code for the four failure modes that cause most breaches: injection, broken authz, secret leakage, unsafe deserialisation.
3. Threat-model a feature in 20 minutes with a simple data-flow diagram.
4. Apply defence in depth: least privilege, rate limits, input validation, output encoding, no verbose errors.
5. Plan for failure: retries with backoff, idempotency, timeouts, graceful degradation.
6. Write a security review of someone else's small codebase and rank the findings.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **68** | OWASP Top 10; injection; XSS; authn vs authz | OWASP **Top 10** (owasp.org) · PortSwigger Web Security Academy (free labs) | — |
| **69** | Secrets, dependencies, supply chain, secure defaults | OWASP **Secrets Management Cheat Sheet** · `pip-audit` docs · GitHub "Security hardening" | `A1` |
| **70** | Reliability: timeouts, retries, idempotency, graceful failure, rate limits | Google SRE Book ch. 21–22 · AWS "Exponential Backoff and Jitter" | `A2`, `Q1` |
| **71** | Audit week: review + project + exam | OWASP **ASVS** (skim level 1) | `P1`, `E1` |

## Method

- **Break your own app.** Try to access another user's ticket. Try `' OR 1=1`. Try a 10 MB payload. Ten minutes of trying beats an hour of reading.
- **Deny by default.** Every new route starts requiring auth; you open specific ones deliberately.
- **Errors should say what the caller did wrong, never how the system works.** No stack traces to users, ever.
- **Rank findings by exploitability × impact**, not by how interesting they are.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W69 | W69 Sun | Self-audit of `opsboard`: 10 checks (authz, secrets, deps, headers, rate limits, logging of sensitive data) with evidence and a fix for each failing one |
| `A2` | Assignment | 20 | W70 | W70 Sun | Reliability pass: timeouts, retries with jitter, idempotent writes, rate limit, graceful degradation, with tests proving each |
| `Q1` | Quiz | 15 | W70 | W70 Fri | 12 questions: OWASP categories, authz bugs, secret handling, retry semantics |
| `P1` | Project | 25 | W68 | W71 Sun | **`opsboard-security-review.md`** — threat model (data-flow diagram + STRIDE-lite), findings table, remediation log, residual risk statement |
| `E1` | Exam | 20 | W71 | W71 Fri | 60 min: given a 200-line vulnerable service, find and rank 5 issues and write the fix for the top 2 |
| | | **100** | | | |

## Passing criteria

- ≥70/100, **and**
- every finding in `P1` has a severity, an evidence line and a status (fixed / accepted / deferred).
- **Integrity rule:** attack only your own systems and the provided containers. Testing anyone else's service without written permission is a course failure, independent of marks.

## Portfolio artefact

**`opsboard-security-review.md`** — a written security review with a remediation log. This is the artefact that lets you say, credibly, "I can be trusted inside your environment".

## Next

`FDE-350 Customer Deployment Lab I` — week 72.
