# FDE-230 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-230/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must state, for every endpoint you built: **the status codes it can return and why.** An endpoint without a stated error contract is not finished.

🧪 Run before submitting:

```bash
pip install -r requirements.txt && pytest tests/ -v
```

---

## `A1` · Assignment — Tickets CRUD · 15 pts · set W40 · due W41 Sun

**Do this:** a FastAPI service with SQLModel and SQLite:
- `GET /tickets` (list, no pagination yet), `GET /tickets/{id}`, `POST /tickets`, `PATCH /tickets/{id}`, `DELETE /tickets/{id}`.
- Pydantic models separate request from response (`TicketCreate`, `TicketUpdate`, `TicketRead`).
- Validation: title 1–120 chars, status in an enum, priority in an enum.
- Error shape fixed as `{"error": {"code", "message", "field"}}` for all 4xx.
- 6 tests: create, list, get-404, validation-422, patch-partial, delete-then-404.

**Submit:** the service, `A1/ERRORS.md` (endpoint → codes → when), `A1/NOTES.md`.

**Rubric (15):** 6 behaviour against tests · 4 request/response model separation · 3 error contract consistency · 2 `NOTES.md`/`ERRORS.md`.

---

## `Q1` · Quiz — 8 pts · due W42

10 questions: 200 vs 201 vs 204, 400 vs 422, 401 vs 403, idempotency of PUT/PATCH/DELETE, dependency injection basics, Pydantic coercion.

---

## `A2` · Assignment — Auth and authorisation · 15 pts · set W42 · due W43 Sun

**Do this:**
- `POST /auth/register` — email + password, hashed with `passlib[bcrypt]` (never stored in plaintext).
- `POST /auth/login` — returns a token (OAuth2 password flow).
- `GET /auth/me` — returns the current user.
- Tickets become owned: a user can only read/update/delete their own; an `admin` role can see all.
- A reusable `get_current_user` dependency and a `require_role("admin")` dependency.

**Tests (6 minimum):** register duplicate email → 409; login wrong password → 401; no token → 401; other user's ticket → 403 (or 404 — pick one and document it); admin can read all; password hash is not returned in any response.

**Submit:** the service, `A2/SECURITY-NOTES.md` (what you check, what you deliberately don't), `A2/NOTES.md`.

**Rubric (15):** 6 auth correctness · 5 authorisation correctness and consistency · 2 tests · 2 notes.

**Automatic zero on this assignment:** plaintext passwords, hardcoded secrets, or a token secret committed to the repo.

---

## `Q2` · Quiz — 8 pts · due W43

8 questions: password hashing, JWT vs session, token expiry, authorisation bugs (IDOR), why 403 vs 404 matters.

---

## `A3` · Assignment — Pagination, filtering, migrations · 14 pts · set W43 · due W44 Sun

**Do this:**
1. `GET /tickets?status=&assignee=&q=&page=&per_page=` — cursor or offset pagination (document which and why), max 100 per page.
2. Response includes `items`, `total`, `page`, `per_page` (or the cursor equivalent).
3. Index the columns you filter on; include a short note on which index serves which query.
4. Introduce Alembic and generate two migrations (initial schema, then add `closed_at`).
5. A background task on close: writes an audit row, with a test that it happens.

**Submit:** the service, `A3/QUERIES.md` (query → index → expected plan), `A3/NOTES.md`.

**Rubric (14):** 5 pagination/filter behaviour · 4 migrations are real and reversible · 3 index reasoning · 2 `NOTES.md`.

---

## `E1` · Exam — 15 pts · due W44 Fri

75 min: implement one endpoint to a written spec against a provided test suite you cannot see the internals of. You are judged only on the tests plus a 5-line design note.

**Rubric (15):** 12 tests pass · 3 design note explains your error contract.

---

## `P1` · Project — `opsboard-api` · 25 pts · set W39 · due W45 Sun

**Goal:** portfolio artefact **#6** — the service everything else in the programme sits on.

**Scope:**
- Auth (register/login/me), roles (`agent`, `admin`).
- Tickets CRUD with ownership rules.
- Filters, search, pagination, sorting.
- Comments on tickets (one-to-many).
- Audit log for status changes.
- Alembic migrations from empty → current.
- OpenAPI docs accurate; every endpoint has a summary and an example.
- **≥25 tests**, including validation, authz, pagination boundaries, and one concurrency-ish test (double-close → idempotent).
- `README.md`: run, test, migrate, and a request/response example per endpoint.

**Submit:** the project, `P1/README.md`, `P1/DECISIONS.md` (8 decisions with trade-offs), `P1/NOTES.md`.

**Rubric (25):** 8 functional completeness · 6 test quality and coverage of failure paths · 4 data model and migrations · 4 docs accuracy · 3 `DECISIONS.md` + `NOTES.md`.

---

## Passing note

`P1` is the artefact most likely to be opened in an interview. Two things get checked in the first 30 seconds: does `README` work verbatim, and does `/docs` open with sensible examples. Make both true.
