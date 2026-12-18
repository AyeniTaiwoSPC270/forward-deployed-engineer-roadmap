# The pipeline as a product

> A CI pipeline has users, a latency budget, and a failure mode. Treat it like software, because it is.

The first pipeline a team writes is a list of commands in a YAML file. The pipeline they keep is a product: it tells you what failed, in language you can act on, within a time you will actually wait for.

The difference matters because a pipeline nobody waits for is a pipeline nobody trusts, and a pipeline nobody trusts is a pipeline people bypass.

## The only two numbers that matter

**Time to first signal.** How long until the developer knows whether the change is viable: lint and unit tests, ideally under two minutes. This is the number that determines whether people run things locally or push and pray.

**Pass rate on `main`.** The fraction of pipeline runs on the main branch that succeed. Below about 95%, developers learn to ignore red, and the gate stops gating. Above 99%, red means something.

A pipeline with a 20-minute runtime and a 70% pass rate is not a quality gate. It is a random number generator with a logo.

## Stages, ordered by cost

The order should be: cheapest and most likely to fail first.

```
lint + format check     ~20 s
type check              ~40 s
unit tests              ~90 s
integration tests       ~3 min
build artifact          ~2 min
security / dependency   ~1 min (parallel)
end-to-end smoke        ~3 min (after artifact)
deploy to staging       ~2 min
```

Lint first because a missing import fails in seconds and there is no reason to spend three minutes discovering it. Unit tests before integration because they are deterministic and fast. End-to-end after the artifact exists, because it should test what you will deploy, not what you built twice.

Parallelism is the main lever on wall-clock time: independent stages run concurrently, and a fan-out/fan-in graph beats a straight line. But only parallelise stages that do not share mutable state (a database, a port, a cache key).

:::box note "Fail fast, fail loud"

A stage that takes 8 minutes and fails 40% of the time for environmental reasons is worse than no stage: it trains the team to retry. If a stage cannot be made deterministic this month, quarantine it explicitly (allowed to fail, tracked with an owner) rather than letting it poison the required set.

:::

## What "green" must mean

A green pipeline should mean: this exact commit, built in a clean environment, passed every check we require, and produced an artifact we could deploy. Anything weaker and the badge is decoration.

Concretely, that requires:

- **Clean environment.** No cached `node_modules` from a previous run, no developer's global tools, no state left by the previous job.
- **Pinned tool versions.** The CI image's Python version is part of the build; a floating `3.x` means the build changes without a commit.
- **The same commands locally and in CI.** One `make test`, called by both. If CI has a command developers never run, CI is testing a different thing.
- **Artifacts, not rebuilds.** The thing you deploy is the thing CI tested: same hash, promoted from stage to stage.

## Caching, carefully

Caches are the difference between a 6-minute and a 90-second pipeline, and the source of the most confusing failures.

Cache **dependencies**, keyed on the lockfile hash. Do not cache **build outputs** across commits unless you understand the invalidation; a stale output is a bug that passes CI. Never cache anything containing secrets; caches are often readable by all branches.

The test for a cache key: if this key changes, is every cached byte invalid? If not, the key is wrong, and one day you will debug a failure that only happens on the runner.

## Pipeline as code, reviewed like code

The pipeline definition lives in the repository, changes through pull requests, and is reviewed by someone who understands the deployment. A pipeline change can deploy to production; it deserves the same scrutiny as application code, and more than most.

Two rules that prevent the common accidents:

1. **Never let a pull request from a fork run with secrets.** Most CI systems default to safe behaviour; verify yours.
2. **Production deployment is a separate, gated stage**, triggered by a tag or an explicit approval, not by "merge to main" unless you have rehearsed the rollback.

:::terminal
$ make lint        # same command CI runs
$ make test
$ act pull_request  # run the workflow locally (optional)
$ gh run list --limit 5
$ gh run view --log-failed
:::

## When the pipeline is slow

Measure before optimising: which stage dominates, and is it compute, I/O, or waiting? The usual answers, in order of payoff:

1. **Fan out tests** across runners by file or by timing data.
2. **Cache dependencies** keyed on the lockfile.
3. **Split the suite**: the fast subset on every push, the full suite on merge.
4. **Delete tests that test nothing**, and tests that duplicate an integration test.
5. **Fix the flaky test** instead of retrying the stage.

Do not start with a bigger runner. Buying your way out of a 20-minute pipeline hides the 18 minutes of work that should not exist.

:::practice
Find a public repository's CI configuration. Draw its stage graph, estimate the wall-clock time of each stage, and identify the longest chain. Then propose two changes that would halve the time to first signal, with the risk each introduces.
:::

:::resources
WATCH | The pipeline as a product — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+pipeline+product | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I know my pipeline's time to first signal.
- Lint and unit tests run before integration.
- The artifact deployed is the artifact tested.
- Cache keys are derived from lockfiles, not from hope.
- A flaky stage is quarantined with an owner, not retried silently.
:::
