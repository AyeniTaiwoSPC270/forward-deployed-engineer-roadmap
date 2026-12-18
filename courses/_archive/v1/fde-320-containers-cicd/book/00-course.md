# Containers & CI/CD

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2.5 (60 hours) |
| **Weeks** | 58–62 · 27 Dec 2027 – 30 Jan 2028 |
| **Prerequisites** | FDE-310 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

"This works on my machine" is the single most expensive sentence in customer delivery. Containers answer it, and CI answers "did it still work after the change" — the two questions that decide whether you can push to a customer's environment on a Friday. Both are also the prerequisite for everything in Semester 4.

## Learning outcomes

1. Write a Dockerfile that builds a small, reproducible image (multi-stage, pinned, non-root).
2. Run a multi-service stack with Compose: app + Postgres + env wiring.
3. Explain image layers, build cache and why your image is 1.2 GB.
4. Build a CI pipeline that lints, type-checks, tests, builds and publishes on every push.
5. Manage secrets in CI without printing them, and gate deploys on tests.
6. Debug a container that starts then dies (`logs`, `exec`, `inspect`, exit codes).

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **58** | Docker fundamentals: images, layers, volumes, networks | Docker **Get Started** + "Docker Curriculum" · TechWorld with Nana Docker course (free on YouTube) | — |
| **59** | Dockerfile craft, multi-stage builds, non-root, `.dockerignore` | Docker **Best practices for Dockerfiles** docs | `A1` |
| **60** | Compose: multi-service, env files, healthchecks, depends_on | Docker Compose docs | `L1` |
| **61** | GitHub Actions: workflow syntax, caching, matrix, secrets, gating | GitHub Actions docs "Quickstart" + "Workflow syntax" | `A2`, `Q1` |
| **62** | Publish, tag, deploy; build week | GitHub Container Registry docs · "Docker image tagging best practices" | `E1`, `P1` |

**Deload week:** week 60 (6 hours).

## Method

- **Containerise the app, not the repo.** If `docker build` copies `.git` or `node_modules`, the `.dockerignore` is wrong.
- **Pin the base image by digest** once you have something that works.
- **CI must be boring.** If a pipeline takes 20 minutes, you will stop running it, and then it is worse than nothing.
- **Reproduce the failure locally before fixing it in CI.** `docker run` the exact image tag.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W59 | W59 Sun | Dockerfile for `opsboard-api`: multi-stage, non-root, <300 MB, healthcheck |
| `L1` | Lab | 10 | W60 | W60 Fri | Timed 75-min: bring up API + Postgres + web with Compose from a broken starting point |
| `A2` | Assignment | 20 | W61 | W61 Sun | Full CI workflow: lint + typecheck + tests + build + push, with a failing-test demonstration |
| `Q1` | Quiz | 10 | W61 | W61 Fri | 10 questions: layers, cache, volumes, exit codes, secrets |
| `E1` | Exam | 15 | W62 | W62 Fri | 60 min: given a broken Dockerfile + failing pipeline, fix both and explain the cause |
| `P1` | Project | 25 | W58 | W62 Sun | **`opsboard` containerised + released** — Compose stack, CI publishing tagged images, one-command local start |
| | | **100** | | | |

## Auto-graded tests

```bash
docker build -t opsboard-test . && python -m pytest tests/ -v
```

The suite inspects the built image (user is non-root, size limit, healthcheck present, no secrets in layers) and parses `.github/workflows/*.yml` for required jobs and gating.

## Passing criteria

- ≥70/100, **and**
- `docker compose up` brings the full stack to a healthy state on a clean machine, **and**
- image runs as non-root (a `docker inspect` check), **and**
- no secret value appears in any workflow file or image layer.

## Portfolio artefact

**`opsboard`** now starts with one command and ships through CI. This is the difference between a project and a product, and it is visible in the repo itself — which is where reviewers look first.

## Next

`FDE-330 Infrastructure as Code & Observability` — week 63.
