# FDE-250 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-250/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **the commit hash or PR link** that the work lives at. Work that exists only on your laptop does not count as submitted in this course.

---

## `L1` · Lab — Git surgery under time, 40 min · 15 pts · set W50 · due W50 Wed

**Scenario:** you are handed a working directory with:
- 9 changed files, 3 of which are unrelated to each other,
- one file that must not be committed (contains a local path and a test token),
- a branch that is 4 commits behind `main`.

**Do this:**
1. Commit the 9 files as **4 logical commits** (group by concern), with conventional-commit messages.
2. Exclude the sensitive file and add it to `.gitignore`.
3. Rebase onto `main` without a merge commit.
4. Open a PR description: what, why, how to test, risk, rollback.

**Submit:** `L1/history.txt` (`git log --oneline --graph`), `L1/pr-description.md`.

**Rubric (15):** 7 commit grouping and messages · 3 sensitive file never committed (checked in history) · 3 rebase clean · 2 PR description is actionable.

---

## `A1` · Assignment — Test suite for an existing project · 25 pts · set W50 · due W51 Sun

**Do this:** take `opsboard-api` (or `linkcheck` if `FDE-120` is stronger) and add a test suite you would defend in review:

1. **Unit tests** for pure logic (validation, formatting, retry decisions).
2. **Integration tests** through the API surface (real test DB, no mocking of the framework).
3. **Fixtures** shared and named clearly; no fixture that hides a dependency.
4. **Parametrised tests** where the same behaviour has many inputs.
5. **One deliberately failing test you then fix** — document the bug it found.
6. Raise coverage where it matters (not to 100% everywhere): state your target and justify it.
7. `RATIONALE.md`: what you chose **not** to test and why (this matters as much as what you tested).

**Submit:** the test suite in the project, `A1/RATIONALE.md`, `A1/COVERAGE.md` (before/after), `A1/NOTES.md`.

**Rubric (25):** 8 unit test quality · 8 integration test quality · 4 fixtures and parametrisation · 3 the found bug is real and documented · 2 `RATIONALE.md` + `NOTES.md`.

---

## `Q1` · Quiz — 10 pts · due W51 Fri

10 questions: rebase vs merge, `git reflog` recovery, test pyramid, when to mock, flaky test causes, CI caching. In `quiz.md`.

---

## `E1` · Exam — 20 pts · due W52 Fri

60 min: you are given a pull request (diff + description + CI log with a failure). Write **5 review comments** and a verdict (approve / request changes), then state which single comment is the blocking one.

**Rubric (20):** 10 comments are specific and actionable (line-referenced, explain why) · 4 you caught the seeded bug · 3 verdict justified · 3 tone is direct without being hostile.

**Seeded bugs in the PR (choose to find what you can):** an unhandled `None`, a test that asserts on a mock rather than behaviour, a `try/except: pass`, a missing migration, and an unrelated reformat that hides the real change.

---

## `P1` · Project — `opsboard` v1.0 release · 30 pts · set W50 · due W52 Sun

**Goal:** portfolio artefact **#8** — one repository, one product, one release.

**Do this:** join the API and the web app into a single repo and ship v1.0:

```
opsboard/
  api/          # FDE-230 service
  web/          # FDE-220 front end
  docs/         # architecture, decisions, runbook
  .github/workflows/ci.yml
  .pre-commit-config.yaml
  CHANGELOG.md
  README.md
```

Requirements:
- **CI:** lint + typecheck + tests (both sides) + build, on every push, green.
- **pre-commit:** formatter, linter, secret scan. No commit bypasses it.
- **Versioning:** `v1.0.0` tag, `CHANGELOG.md` in Keep-a-Changelog format with a real "Added/Changed/Fixed" section.
- **README:** prerequisites, one-command run, how to test, where things live, a screenshot.
- **CONTRIBUTING:** branch naming, commit convention, review expectations.
- **`docs/decisions/`:** 5 ADRs (short: context, decision, consequences).

**Submit:** the repo, `P1/NOTES.md`.

**Rubric (30):** 8 CI green and actually gating · 6 repo structure and README accuracy · 5 changelog and release hygiene · 5 tests run from the repo root in one command · 3 pre-commit working · 3 ADRs + `NOTES.md`.

---

## Passing note

The `P1` "runs from README in under 10 minutes" rule is checked literally. Get someone else to try it and watch where they get stuck without helping — that list of stuck points is your fix list.
