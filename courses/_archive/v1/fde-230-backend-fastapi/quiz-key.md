# FDE-230 · Answer Key

## `Q1` (8 × 1)

1. `201`, `204`, `400`, `422`, `404`, `409`.
2. A PATCH carries only the fields being changed; requiring all fields makes it a PUT and forces clients to send data they don't have.
3. The request model accepts untrusted input and excludes server-controlled fields (id, timestamps); the response model controls what is exposed (never the password hash). Separation prevents mass-assignment.
4. An OpenAPI schema, served at `/docs` (Swagger UI) and `/openapi.json`.
5. `422` (Unprocessable Entity). Keep it for schema violations, and use `400` for semantic errors you raise yourself — as long as you're consistent and document it.
6. A missing resource is an error; `200 []` hides the error and makes clients guess.
7. Reuse and composition: dependencies can be nested, can themselves depend on the request, and are testable overridable units. A helper is just a call you have to repeat.
8. Repeating it must not change the outcome; a second call should return `204` (or `404`), not an error — so a retried request is safe.

## `Q2` (8 × 1)

1. A breach exposes every user's password, and users reuse them. Store a salted, slow hash (bcrypt/argon2).
2. They are deliberately slow and memory-hard, making offline brute force expensive; SHA-256 is fast, which helps the attacker.
3. Claims (subject, expiry, roles) and a signature. Never put secrets, passwords, or sensitive personal data — the payload is base64, not encrypted.
4. Access: short-lived, sent with each request. Refresh: long-lived, stored securely, exchanged for a new access token.
5. `401` = no or invalid credentials (no token). `403` = valid identity, insufficient rights (agent closing another agent's ticket).
6. Insecure Direct Object Reference: using an id from the request without checking ownership. The check is "does this resource belong to the caller's scope?" on every access.
7. To avoid confirming that a resource exists to someone not allowed to see it (information leak).
8. In an environment variable or secret manager, never in the repo. If it leaks, anyone can mint valid tokens — rotate immediately and invalidate existing sessions.

---

## `E1` (15)

Award: 12 for the hidden tests (each rule 2–3 points), 3 for the design note naming the error contract.

Key behaviours the tests check: auth required; 404 for missing or invisible; 409 when already closed; 403 for a non-owning agent; success sets status, `closed_at`, audit row, returns 200 with the ticket; validation rejects an empty or >500-character resolution with 422.

**Total 15.** Below 10 → rewrite `A2` and re-run the auth tests before `A3`.
