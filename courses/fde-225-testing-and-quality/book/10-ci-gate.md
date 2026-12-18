# The CI gate

> A required check that can be skipped is not a check. It is a suggestion with a green badge.

Everything before this chapter was about making tests worth running. This chapter is about making them run without a human deciding to, on a machine that starts clean, in an order nobody designed, and about what happens when they fail.

## The pipeline is a sequence of questions

A good CI pipeline answers cheaper questions first, so a failure costs seconds rather than minutes:

1. **Does it parse?** Lint and typecheck. Seconds. Catches typos, unused imports, and half the mistakes.
2. **Does the fast layer pass?** Unit tests, no I/O. Under a minute.
3. **Do the seams hold?** Integration tests, real database, local HTTP.
4. **Does the product work?** One end-to-end smoke test per critical journey.
5. **Is it strong enough?** Coverage of the diff, mutation on the diff, flake report.
6. **Can it be shipped?** Build the artifact, run the migration against a copy, scan dependencies.

The ordering is not aesthetic. A lint failure should never cost you a four-minute integration run to discover.

:::terminal
$ pytest -q tests/unit            # 1,204 passed in 6.2s
$ pytest -q tests/integration     # 87 passed in 41s
$ playwright test --grep @smoke   # 4 passed in 33s
$ diff-cover coverage.xml --fail-under=80
$ mutmut run --paths-to-mutate src/pricing
:::

## The contract of a red build

A red build is a promise: **the code on this branch is not known to be good, and it will not merge.** For the promise to hold:

- The check is required in branch protection, not advisory.
- It runs on the merge result, not just the branch tip. (Otherwise two green branches can merge into a red main.)
- It is not skippable by commit message, label, or "admin override" without a record.
- It fails for one reason at a time where possible, so the log points at the cause.

The temptation to override appears exactly when the build is noisy. Override once and the check becomes optional in everyone's mind. The correct response to a noisy gate is to fix or quarantine the noisy test — Chapter 9 — not to weaken the gate.

:::box warning "The `[skip ci]` culture"

A repository where `[skip ci]` appears weekly has a pipeline that costs more than it earns. Find out why people use it: too slow, too flaky, or irrelevant failures (docs-only changes triggering the full suite). All three are fixable. Ignoring them is not.

:::

## Time budget

CI time is developer attention. A merge should not wait twenty minutes for a check that could run in three.

- **Fast layer under 60 seconds.** If it is not, the tests are not unit tests (Chapter 2) or the runner is cold.
- **Whole pipeline under 10 minutes** for a typical change.
- **Parallelise by file**, not by test, with `pytest-xdist -n auto`. A suite of four hundred tests split across four workers finishes in a quarter of the time, provided the tests are isolated — which Chapter 6 made true.
- **Cache dependencies**, never test results. A cached green from a different commit is a lie.

## Artifacts: the evidence a failure leaves behind

When a test fails in CI, the developer cannot step through it. Whatever they need must be attached to the run:

- The full pytest output with `-vv` and `--tb=short`, not just the summary.
- The coverage XML, so diff-cover and reviewers can read it.
- Screenshots and traces for browser tests (`--trace on-first-retry`).
- The seed used by the randomiser, so the order can be replayed.
- For integration failures, the container logs and the SQL of the failing assertion.

A pipeline that says "exit code 1" and nothing else costs an hour of reproduction per failure. Artifacts cost a few megabytes.

## Reporting quality numbers without lying

Three numbers can go on a pull request: coverage of the diff, mutation survivors, flake rate. Present them as facts, not grades:

> Coverage of changed lines: 91% (3 lines uncovered in `pricing.py:44-46`).
> Mutation: 2 survivors, both in `retry_policy` (comparison at line 31).
> Flake rate last 7 days: 0.4% (2 tests, both quarantined).

This is useful. A single badge saying "B+" is not, because nobody can act on it.

:::practice "Read a real failure"

Find a public repository's failed CI run — most projects leave them visible. Read the log as if you had to fix it without local reproduction. Write down: which step failed, which test, what the message told you, and what was missing. That missing thing is what you should add to your own pipeline this week.

:::

:::checklist
- Are the cheap checks (lint, types, units) ordered before the expensive ones?
- Is the required check evaluated on the merge result?
- Is there an override path, and is it logged?
- Does a failed run attach enough evidence to diagnose without local reproduction?
:::

:::resources
WATCH | "CI/CD in 20 minutes" — a GitHub Actions walkthrough | https://www.youtube.com/results?search_query=github+actions+ci+python+pytest+workflow | build the pipeline alongside the video
READ | GitHub Actions docs, "Workflow syntax" | https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions | `concurrency` and `services` are the two sections to read
READ | "Continuous Integration" — Martin Fowler | https://martinfowler.com/articles/continuousIntegration.html | the original argument, still the best
:::
