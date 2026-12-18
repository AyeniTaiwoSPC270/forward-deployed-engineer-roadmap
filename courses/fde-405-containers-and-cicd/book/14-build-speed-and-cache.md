# 14 · Build speed, cache, and the pipeline people actually use

> A pipeline that takes 25 minutes is a pipeline people work around. Speed is not a luxury; it is how you keep the gate meaningful.

## Where the time goes

Measure before you change anything. A typical Rust or Node build spends its time roughly like this:

| Stage | Typical share | Cheap fix |
|---|---|---|
| dependency download | 20–50% | cache mount, remote cache |
| compile | 20–40% | cache mount, incremental build |
| test | 10–40% | parallelise, split slow tests |
| image export/push | 5–20% | smaller image, registry in-region |
| queue wait | variable | more runners, or better scheduling |

Add timestamps to each step, then look at the worst. A pipeline where nobody knows the breakdown cannot be improved, only argued about.

```yaml
- name: Build
  run: |
    start=$(date +%s)
    docker build -t app:ci .
    echo "build_seconds=$(( $(date +%s) - start ))" >> "$GITHUB_OUTPUT"
```

## Layers are local; CI is not

A laptop keeps the layer cache between builds. A fresh runner does not. That is why the same project builds in 20 seconds locally and 6 minutes in CI: every dependency is downloaded again, every layer rebuilt.

Two tools fix this:

**Cache mounts**, which persist package-manager caches inside one builder:

```dockerfile
RUN --mount=type=cache,target=/root/.cache/pip pip install --no-cache-dir -r requirements.txt
```

**A remote cache**, which lets a fresh runner reuse layers built earlier, on another machine:

```bash
docker buildx build \
  --cache-from type=registry,ref=registry.example.com/team/app:buildcache \
  --cache-to type=registry,ref=registry.example.com/team/app:buildcache,mode=max \
  --push -t registry.example.com/team/app:git-9f21c4e .
```

`mode=max` caches intermediate stages too, which is what makes a multi-stage build benefit. It costs registry storage; `mode=min` caches only the final image. Start with `min`, measure, move to `max` when the build stage is the slow part.

## What cannot be cached, and must be split

- **Tests.** A test run is not a layer unless its inputs are identical. Cache test *results* only for the same code and the same environment, and be suspicious of that.
- **Migrations.** Never cache a database migration step.
- **Deploys.** Caching a deploy is how you deploy nothing and believe you deployed.

Split the pipeline so the fast, deterministic checks run first and the slow ones later:

1. lint and type check (seconds) — fails fast on the cheap mistakes;
2. unit tests (a minute or two) — parallel across shards;
3. build image (with cache);
4. integration tests against the built image;
5. scan, SBOM;
6. deploy to staging;
7. smoke test;
8. manual gate, then production.

A developer whose typo fails in 15 seconds does not queue three PRs behind it.

## Parallelism, honestly

Two ways to spend money: faster machines, or more of them. Both help, in that order of simplicity. A monorepo build that runs four independent test shards can cut wall-clock time by 60% with no code change.

What parallelism costs you: flakiness becomes visible. Tests that share a database, a port, or a temp directory start failing intermittently the moment they run together. That is good news, discovered early, and it is the reason to fix test isolation before adding shards.

## Timing budgets, so speed does not drift

Set budgets and fail the build when they are exceeded:

| Budget | Number for a small team | Consequence when exceeded |
|---|---|---|
| full pipeline | under 15 minutes | someone starts skipping the gate |
| PR feedback | under 5 minutes | developers work on stale branches |
| deploy to staging | under 3 minutes | deploys become an event, not a habit |
| rollback | under 2 minutes | people fix forward under pressure |

The first three are conveniences; the fourth is a safety property. A rollback that takes 20 minutes is a rollback nobody chooses at 03:00.

## The speed audit

```bash
# where the time is, per step
gh run view --log <run-id> | grep -E "Completed|seconds" | head -40
# how often builds fail
gh run list --workflow build.yml --limit 50 --json conclusion | jq -r '.[].conclusion' | sort | uniq -c
# how long builds take
gh run list --workflow build.yml --limit 20 --json createdAt,updatedAt
```

Then answer: what is the mean and p95 duration, which step is the largest, what is the failure rate, and how often is a rerun needed without a code change? Four numbers, one change, measure again.

A pipeline with a 30% rerun rate has a flakiness problem that costs more than any cache optimisation. Fix that first.

## The temptation to over-engineer

Every optimisation is a thing that can break. Two rules:

1. **One change at a time, measured.** A pipeline refactor plus a cache addition plus a test split tells you nothing about which of the three helped.
2. **Keep a plain build path.** If the clever cache is down, the pipeline must still build correctly, just slower. A build that only works with the remote cache configured is a new single point of failure.

:::resources
WATCH | Docker buildx cache and remote cache | https://www.youtube.com/results?search_query=docker+buildx+registry+cache+mode+max+tutorial | 20 min; a fresh runner reusing layers
WATCH | Speeding up CI pipelines | https://www.youtube.com/results?search_query=speeding+up+ci+cd+pipeline+caching+parallel+tests | 25 min; where the time goes
READ | Cache storage backends | https://docs.docker.com/build/cache/backends/ | each backend, its cost and its limits
:::

:::practice "Cut a build in half, with a number"
1. Time a full build from a cold cache: remove images and cache, then build.
2. Add a cache mount for the package manager and a registry cache backend. Time it again on a fresh runner or with `--no-cache` cleared state.
3. Write three lines: original, new, and the one thing you would optimise next, with the reason.
:::

:::checklist
- I know my pipeline's p95 duration and its slowest step.
- A fresh runner reuses layers from a remote cache.
- PR feedback is under five minutes.
- Rollback is under two minutes and I have timed it.
:::
