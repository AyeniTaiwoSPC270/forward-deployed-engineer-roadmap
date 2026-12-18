# FDE-230 · Quizzes & Exam

**Rules:** 20 min each, closed book, no AI. Docs allowed for `E1`; no AI. Key in `quiz-key.md`.

## `Q1` · HTTP and validation · 8 pts · W42

8 questions · 1 pt each.

1. Which status code for: created, no content, bad request body, validation failure, not found, conflict?
2. Why should `PATCH` accept a model where every field is optional?
3. What is the difference between a request model and a response model, and why keep them separate?
4. What does FastAPI generate from your type hints, and where can the user see it?
5. `422` vs `400` in FastAPI — which do you get from a Pydantic failure, and should you remap it?
6. Why is `GET /tickets/{id}` with a non-existent id a `404` rather than an empty `200`?
7. What does a dependency (`Depends`) give you that a helper function call does not?
8. Why must a `DELETE` be idempotent, and what does that mean for a second call?

## `Q2` · Auth and security · 8 pts · W43

8 questions · 1 pt each.

1. Why never store a password in plaintext, and what replaces it?
2. Why is bcrypt/argon2 preferred over SHA-256 for passwords?
3. What does a JWT contain, and what must never be in it?
4. Access token vs refresh token — one line each.
5. `401` vs `403` in an API, with an example of each from your own service.
6. What is IDOR, and what single check prevents it?
7. Why should an authorisation failure return `404` sometimes instead of `403`?
8. Where does the JWT secret live, and what happens if it leaks?

## `E1` · Exam · 15 pts · W44 Fri

75 minutes. Implement one endpoint to this spec, against a hidden test suite:

```
POST /tickets/{id}/close
Auth: required (agent or admin)
Body: { "resolution": string, 1..500 }
Rules:
  - 404 if the ticket does not exist or the caller cannot see it
  - 409 if already closed
  - 403 if the caller is an agent who does not own it
  - on success: status -> closed, closed_at set, audit row written
  - returns 200 with the updated ticket
```

Plus a 5-line design note: your error contract and why.
