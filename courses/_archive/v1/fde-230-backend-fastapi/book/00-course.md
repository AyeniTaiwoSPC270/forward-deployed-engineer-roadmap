# Backend Engineering: FastAPI + REST

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 3.5 (84 hours) |
| **Weeks** | 39–45 · 16 Aug – 26 Sep 2027 |
| **Prerequisites** | FDE-120 · FDE-240 (intro module runs in W39–40) |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

This is the core skill of the job: a working service, a clean API, a real database, honest errors, and tests. FastAPI is the fastest path from "customer has a spreadsheet" to "customer has an endpoint", which is exactly the FDE motion. By week 45 **OpsBoard** is a real application, not a mock.

## Learning outcomes

1. Design a REST API with resources, status codes and predictable error shapes.
2. Model data with SQLAlchemy/SQLModel and manage schema changes with migrations.
3. Validate input with Pydantic and return structured, non-leaky errors.
4. Implement auth (session or JWT), hashed passwords, and per-resource authorisation.
5. Write tests for the API: happy path, validation failure, auth failure, not-found.
6. Document the API automatically and keep the docs true.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **39** | HTTP semantics, REST resources, project setup | FastAPI **Tutorial – User Guide** §First Steps → §Path Parameters · FDE-240 intro module | — |
| **40** | Pydantic models, validation, error handling | FastAPI §Query Parameters → §Body · Pydantic docs | — |
| **41** | Database: SQLModel/SQLAlchemy, relationships | FastAPI §SQL Databases · SQLModel docs | `A1` |
| **42** | Auth: passwords, tokens, dependencies | FastAPI §Security (OAuth2 password flow) | `Q1` |
| **43** | Testing APIs, fixtures, test database | pytest + `TestClient` docs · Full Stack Open Part 3 | `A2`, `Q2` |
| **44** | Migrations, pagination, background tasks, structure | Alembic tutorial · FastAPI §Bigger Applications | `A3`, `E1` |
| **45** | Build week — OpsBoard API | FastAPI deployment docs | `P1` |

**Deload week:** week 42 (6 hours).

## Method

- **Contract first.** Write the endpoint list and example request/response JSON *before* code. The contract is what the customer approves.
- **Every endpoint gets a test the same day.** Not at the end; the same day.
- **Errors are a feature.** Decide the error shape once (`{"error": {"code", "message", "field"}}`) and never deviate.
- **Read the framework source when confused.** FastAPI is small enough to read; guessing wastes hours.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 15 | W41 | W41 Sun | Tickets CRUD API with SQLModel + validation + 6 tests |
| `Q1` | Quiz | 8 | W42 | W42 Fri | 10 questions: status codes, Pydantic, dependencies |
| `A2` | Assignment | 15 | W43 | W43 Sun | Auth: register/login, hashed passwords, protected routes, 6 tests |
| `Q2` | Quiz | 8 | W43 | W43 Fri | 8 questions: auth flows, authorisation bugs, token handling |
| `A3` | Assignment | 14 | W44 | W44 Sun | Pagination + filtering + Alembic migration + background task |
| `E1` | Exam | 15 | W44 | W44 Fri | 75 min: build one endpoint to spec against a provided test suite |
| `P1` | Project | 25 | W39 | W45 Sun | **`opsboard-api`** — full ticket service: auth, roles, filters, migrations, OpenAPI docs, ≥25 tests |
| | | **100** | | | |

## Auto-graded tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

Tests use an in-memory SQLite database and never need network access. Coverage of `opsboard-api` is reported but **not** the mark — behaviour is.

## Passing criteria

- ≥70/100, **and**
- `pytest` green on a clean checkout, **and**
- OpenAPI docs at `/docs` accurately describe every endpoint, **and**
- no secret in the repo (grep for keys, tokens, passwords) — this is an automatic fail if violated.

## Portfolio artefact

**`opsboard-api`** — the single most important artefact before the capstone. It is the proof that you can ship a service: auth, database, tests, docs.

## Where this shows up later

FDE-320 containerises it, FDE-330 adds observability, FDE-340 audits it for security, FDE-410 pipes data into it, FDE-450 redeploys it for a customer.

## Next

`FDE-240 Databases & SQL` (depth block) — week 46.
