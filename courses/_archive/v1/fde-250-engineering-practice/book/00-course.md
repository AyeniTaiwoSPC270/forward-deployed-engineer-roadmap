# Engineering Practice: Git, Testing, Review

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 1.5 (36 hours) |
| **Weeks** | 50–52 · 25 Oct – 14 Nov 2027 |
| **Prerequisites** | FDE-110 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

The difference between a course project and professional work is not the code — it is the history, the tests, the review and the release. FDEs work inside customers' repos, on their branch conventions, with their reviewers. Three weeks to make your own work reviewable is three weeks well spent, and it is also the last course before deployments begin.

## Learning outcomes

1. Work on a feature branch with small, meaningful commits and a PR description a reviewer can act on.
2. Write tests at the right level (unit / integration) and know what *not* to test.
3. Review someone else's code and give feedback that is specific, kind and actionable.
4. Set up pre-commit hooks and CI that fail loudly on lint, types and tests.
5. Write a changelog and a version tag that mean something.
6. Structure a repo so a stranger can run it in one command.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **50** | Git workflow, PRs, commit hygiene, conventional commits | *Pro Git* ch. 5–6 · Conventional Commits spec | `L1` |
| **51** | Testing strategy, fixtures, coverage, flaky tests | pytest docs "Fixtures", "Parametrize" · Martin Fowler "Test Pyramid" | `A1`, `Q1` |
| **52** | CI, pre-commit, linting, releases, code review | GitHub Actions docs · Google "Code Review Developer Guide" | `E1`, `P1` |

## Method

- **Commit as if someone will `git blame` you in an incident review.** They will.
- **Review your own PR before asking anyone else.** Read the diff in the browser; you will find three things.
- **One concern per commit.** "Fix bug and reformat file" is two commits.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `L1` | Lab | 15 | W50 | W50 Wed | Timed 40-min: turn a messy working directory into 4 clean commits on a branch with a PR description |
| `A1` | Assignment | 25 | W51 | W51 Sun | Add a test suite to an existing project (≥15 tests across unit/integration, with a written rationale for what you chose not to test) |
| `Q1` | Quiz | 10 | W51 | W51 Fri | 10 questions: Git recovery, test design, CI failures |
| `E1` | Exam | 20 | W52 | W52 Fri | 60 min: review a provided PR — write 5 comments and a verdict |
| `P1` | Project | 30 | W50 | W52 Sun | **`opsboard` release v1.0** — monorepo joining API + web, CI green, pre-commit, changelog, tagged release, run instructions |
| | | **100** | | | |

## Passing criteria

- ≥70/100, **and**
- CI is green on a fresh clone, **and**
- `P1` runs from `README` instructions in under 10 minutes with no verbal help.

## Portfolio artefact

**`opsboard` v1.0** — the joined product. From here on, every course improves this one application instead of starting a new one, which is what makes a portfolio look like a career rather than a semester.

## Semester 2 exit gate

- [ ] Full-stack app running locally: typed React UI + FastAPI + Postgres
- [ ] ≥40 tests across the stack, CI green
- [ ] Auth working, secrets out of the repo
- [ ] API documented, README accurate
- [ ] One public release tagged
- [ ] Four portfolio repos total

Any box empty → one repair week before `FDE-310`.

## Next

`FDE-310 Linux, Networking & Cloud Foundations` — week 53.
