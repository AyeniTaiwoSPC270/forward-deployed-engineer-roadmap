# FDE-340 · Answer Key

## `Q1` (15)

1. **(2)** Injection: untrusted input is interpreted as code/data (SQL, shell). XSS: untrusted input is executed as script in another user's browser. SSRF: the server is tricked into making a request to an internal address on the attacker's behalf.
2. **(2)** Direct object reference without an ownership check; the fix is authorising every resource access against the caller's scope.
3. **(1)** Because queries are still built by string concatenation, and an ORM only helps if you use it correctly.
4. **(1)** Removal does not undo exposure — the value is in someone's history, logs, or fork.
5. **(1)** The app user can read/write only the tables and operations it needs, not `DROP`, not every schema.
6. **(2)** Correct: React's default escaping of `{value}`, and sanitising any `dangerouslySetInnerHTML` with a maintained sanitiser. Apparent-only: escaping only on the client while the API stores raw HTML.
7. **(1)** It tells an attacker about your stack, schema, file paths and libraries, which is reconnaissance for free.
8. **(2)** Wait `base * 2^attempt` (capped) plus a random jitter; jitter prevents many clients retrying in sync and creating a thundering herd.
9. **(1)** On a 4xx (except 429 with `Retry-After`), or when the operation is not idempotent and has no idempotency key.
10. **(1)** Repeating it produces the same end state; closing twice must not error or double-fire side effects (notifications, audit entries).
11. **(1)** Protecting your own capacity, keeping latency predictable for everyone, and limiting the cost of a runaway client.
12. **(1)** Open bucket (critical, mass data exposure) > missing `httpOnly` (high, session theft via XSS) > stack trace (medium, information disclosure). Any defensible ranking with reasoning is acceptable.

---

## `E1` (20)

1. **(10, 2 each)** Must identify all five. Ranking must be justified, not alphabetical.
2. **(6, 3 each)** Fix must be correct and complete: parameterised query / force `user_id` into the query; ownership check before returning the object.
3. **(4)** One line each: who can exploit it, from where, and what they get.

**Total 20.** Below 14 → do not proceed to `FDE-350` without re-running the self-audit.
