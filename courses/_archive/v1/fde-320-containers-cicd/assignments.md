# FDE-320 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-320/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include the **image size and build time** before and after your changes, with the command you measured them with.

🧪 Checked automatically:

```bash
docker build -t fde320-test . && python -m pytest tests/ -v
```

---

## `A1` · Assignment — A Dockerfile worth shipping · 20 pts · set W58 · due W59 Sun

**Do this:** containerise `opsboard-api`:

1. Multi-stage build (builder installs deps; runtime is minimal).
2. `python:3.12-slim` or better; base image pinned by digest.
3. Non-root user, created in the image.
4. `.dockerignore` that excludes `.git`, `.venv`, `__pycache__`, tests data, `.env`.
5. `HEALTHCHECK` hitting the app's health endpoint.
6. No secrets in any layer (check with `docker history`).
7. Dependency install cached correctly — a code-only change must not reinstall packages.
8. Final size **<300 MB** (slim) and a cold rebuild that works offline from the lockfile where possible.

**Submit:** `A1/Dockerfile`, `A1/.dockerignore`, `A1/SIZES.md` (naive → final: size, build time, and which change bought which saving), `A1/NOTES.md`.

**Rubric (20):** 7 correctness (multi-stage, non-root, healthcheck) · 5 size and cache behaviour · 4 adversarial hygiene (no secrets, no `latest`, no root) · 2 rebuild is reproducible · 2 `SIZES.md` + `NOTES.md`.

**Penalties:** `latest` tag (-2), running as root (-4), `COPY . .` before dependency install (-2).

---

## `L1` · Lab — Compose stack from broken state, 75 min · 10 pts · set W59 · due W60 Fri

**Scenario:** provided `compose.yaml` has 5 deliberate faults — wrong service name in a URL, a missing healthcheck dependency, a volume that wipes the DB on restart, an env var that never reaches the container, and a port clash.

**Do this:** get `docker compose up` to a healthy state where the web app can create and read a ticket, then fix each fault and note the symptom it produced.

**Submit:** the fixed `compose.yaml`, `L1/FAULTS.md` (fault → symptom → fix, 5 rows), `L1/NOTES.md`.

**Rubric (10):** 5 stack healthy · 4 fault table accurate · 1 nothing fixed by "restart until it works".

---

## `A2` · Assignment — A CI pipeline that gates · 20 pts · set W60 · due W61 Sun

**Do this:** `.github/workflows/ci.yml` with:

1. **Jobs:** `lint` (ruff/eslint), `typecheck` (mypy/tsc), `test` (pytest/vitest), `build` (image), `publish` (only on tags/main).
2. **Caching:** pip/npm cache keyed on lockfile.
3. **Matrix:** at least Python 3.11 + 3.12 (or Node 20 + 22).
4. **Secrets:** registry token from `secrets.*`, never echoed; use `GITHUB_TOKEN` where possible.
5. **Gating:** `build` depends on `test`; `publish` only runs if everything passed.
6. **Artifacts:** test report uploaded on failure.
7. **A demonstration commit** in `A2/EVIDENCE.md`: a link/screenshot of a red run caused by a deliberate failing test, and the green run after the revert.

**Submit:** the workflow file(s), `A2/EVIDENCE.md`, `A2/NOTES.md`.

**Rubric (20):** 7 jobs correct and gating · 5 caching and matrix work · 4 secrets handled safely · 2 evidence of a real red→green cycle · 2 notes.

**Anti-patterns:** `|| true`, `continue-on-error` on tests, secrets in `env:` at workflow scope, `pull_request_target` with checkout of untrusted code.

---

## `Q1` · Quiz — 10 pts · due W61 Fri

10 questions: layer caching invalidation, volumes vs bind mounts, exit code 137 vs 1, `depends_on` with healthcheck, why `docker exec` beats `ssh`, secret handling in CI.

---

## `E1` · Exam — 15 pts · due W62 Fri

60 min: a broken Dockerfile (4 faults) and a failing CI log (2 faults). Fix the Dockerfile, explain each CI failure, and write the corrected pipeline step.

**Rubric (15):** 8 Dockerfile fixes · 4 CI diagnosis · 3 explanations name the mechanism, not the symptom.

---

## `P1` · Project — `opsboard` containerised + released · 25 pts · set W58 · due W62 Sun

**Goal:** portfolio artefact **#10** — one command, whole product.

**Deliverables:**
1. `compose.yaml` — `api`, `web`, `db`, with healthchecks, no hardcoded secrets, named volumes.
2. Separate dev and prod compose files (prod: no bind mounts, restart policies, resource limits).
3. `Makefile` or task runner: `make up`, `make down`, `make test`, `make logs`, `make reset-db`.
4. CI publishes `ghcr.io/<you>/opsboard-api:<tag>` and `-web:<tag>` on `v*` tags.
5. `docs/CONTAINERS.md` — image sizes, what each service does, how to debug a crashed container.
6. `README` section: "run the whole product in one command", tested on a clean machine.

**Submit:** the repo, `P1/NOTES.md`.

**Rubric (25):** 9 stack works from clean clone in one command · 6 image quality (size, non-root, healthchecks) · 5 CI publishing with correct tags · 3 debugging docs · 2 notes.

---

## Passing note

"Works on a clean machine" is verified literally: clone to a fresh directory (or a container), run the documented command, and record it. If a step is missing from the README, it is missing from the product.
