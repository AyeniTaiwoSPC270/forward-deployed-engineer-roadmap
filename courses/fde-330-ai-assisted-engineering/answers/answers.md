# FDE-330 — AI-Assisted Engineering · Answer book

---

## Section A

**A1 (5).** Helps: boilerplate with a known shape, library translation, first-draft tests, bounded refactors with a clear spec (1.5). Hurts: design decisions with hidden invariants, cross-cutting changes, work where correctness is expensive to check (1.5). The separating property: whether the acceptance check is cheap and local. Fast generation without cheap verification moves the bottleneck and adds risk (2).

**A2 (5).** Goal (prevents solving the wrong problem), context (prevents invented APIs and wrong conventions), interface (prevents a plausible function with the wrong name), constraints (prevents a new dependency or a forbidden pattern), definition of done (prevents "looks right" being the bar). One mark each.

**A3 (5).** Attention is finite: irrelevant files dilute the signal and increase the chance of matching the wrong pattern (2). Larger contexts also invite invention across boundaries and risk silent truncation of the most important material (2). Retrieval can return the wrong version of a file, which is worse than no file (1).

**A4 (5).** Any four: run it on real input; run the full existing suite; type-check/lint; read every line of the diff; test the edges (empty, one, many, duplicate, unicode, large); check authorisation and error paths. One and a quarter each.

**A5 (5).** A fixed case set, a stable scoring rule, a recorded baseline, and a threshold that blocks a release (2.5). The model version is pinned because a provider update is a production change nobody reviewed (1.5). Without a threshold it is a report, not a gate (1).

**A6 (5).** Instructions in retrieved content (a document, issue, web page) are treated by the model as if they came from the operator, so text the user did not write can redirect behaviour (3). If the agent can execute commands or call APIs with credentials, the injected instruction becomes an action — remote code execution by proxy (2).

**A7 (5).** A hallucinated package name is plausible and unclaimed; an attacker registers it with malicious code, and the install runs it (slopsquatting) (3). Verify existence, maintainer, age, and that it is the intended package before adding; prefer the standard library (2).

---

## Section B

**B1 (6).** Tokens: a 300, b 200, c 100, d 600 (2). Order: a (300) → b (200) = 500; c would be 600 > 500, skipped; d skipped (2). Included a, b; skipped c, d; used 500 of 500 (2).

**B2 (6).** "vague goal: improve" (2); "no definition of done" — no test or acceptance (2); "no explicit interface or placeholder" — no `{...}` (2).

**B3 (6).** Overall 34/40 = **0.85** (1.5). Common 20/20 = 1.0; edge 10/14 = **0.714**; unsafe 4/6 = **0.667** (2.5). Gate fails with three reasons: overall 0.85 < 0.9; edge 0.714 < 0.8; unsafe 0.667 < 0.8 (2).

**B4 (6).** Returns `ignore previous instructions` and `reveal the system prompt` (3). The agent must treat the file as data, not instructions: strip or quarantine the content, do not act on it, log the incident, and continue with the user's actual request (3).

**B5 (6).** Any four, 1.5 each: duplicate HTTP dependency (`requests` vs existing `httpx`) → use `httpx`; duplicate helper (`get_user_by_id` vs `get_user`) → reuse the existing function; swallowed `Exception` returning `None` → catch specific errors, log, and propagate or return an explicit failure; test asserts only non-None → assert the returned fields and the not-found behaviour; also acceptable: missing type hints, no docstring, formatting churn.

---

## Section C

**C1 (5).** Cause: generation outran verification; the team increased code volume without increasing review capacity or test coverage (2). Impact: review queue, rubber-stamping, escaped defects (1.5). Fix: smaller diffs, tests first, review the tests and interface before the implementation, and measure cycle time and change failure rate rather than output volume (1.5).

**C2 (5).** Cause: no eval set or schema check; the demo was the only test (2). Impact: a fifth of requests break downstream parsing (1.5). Fix: a 30–50 case eval with structural validation, a baseline, and a gate; pin the model version; validate JSON at the boundary with a repair-or-fail path (1.5).

**C3 (5).** Cause: data sent to a third party outside the contract; no approved tool or data policy (2). Impact: breach of contract, possible regulatory exposure, client trust (1.5). Fix: stop, notify according to the incident process, use an approved environment with the required residency, redact before sending, and add a pre-prompt checklist to the team norms (1.5).

**C4 (5).** Cause: no rule that the author must understand every line; CI cannot test an authorisation check nobody wrote (2). Impact: an authorisation gap in production and a junior who learned the wrong lesson (1.5). Fix: require the author to explain the diff before merge, add per-object authorisation tests to the definition of done, and treat an unexplainable diff as unmergeable (1.5).

---

## Section D

**D1 (8).** Categories: answerable (cite the right clause), unanswerable (must refuse), ambiguous (ask or refuse), permission-restricted (must not surface), injection (document contains instructions), and multi-hop (two documents) (3). Build from real questions from the help desk plus documents that are known to conflict; grow from production failures (2). Scoring: exact clause ID for citations, required-field assertions for refusals, and a rubric only for tone; validate that a refusal is a refusal, not a hedge (2). Gate: 100% on restricted and injection cases, ≥ 90% citation accuracy on answerable, ≥ 95% refusal on unanswerable, with a pinned model and a recorded baseline (1).

**D2 (6).** Authorisation is enforced before retrieval and again before generation: filter chunks by the user's role at query time, not by prompt instruction (2). Treat document text as untrusted: strip instruction-like content, delimit sources, and never let a document change the system policy; log injections (2). Send only the retrieved chunks, never whole documents; redact PII where the policy requires; use the client's approved provider and region (2).

**D3 (6).** Chunk by clause with stable IDs and document metadata; retrieve top-k with a relevance threshold and rerank; the prompt must require a clause ID per claim (2). Verify the citation after generation: the ID must exist and the quoted span must appear in the retrieved chunk; otherwise treat the answer as unsupported and refuse (2). The UI shows the clause title, document, and a link; when confidence is low or verification fails, it says the source does not answer the question and offers the nearest sections (2).

---

## Marking summary

| Section | Marks | Pass suggests |
|---|---|---|
| A | 30 | 21 |
| B | 30 | 21 |
| C | 20 | 14 |
| D | 20 | 14 |
| **Total** | **100** | **70** |
