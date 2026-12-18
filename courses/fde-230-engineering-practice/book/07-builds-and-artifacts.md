# Builds, caches, artifacts

> If you cannot rebuild last month's release from the repository, you do not have a release. You have a memory.

Reproducibility is the property that makes every other practice possible. A build that depends on what happened to be installed on a laptop cannot be tested reliably, deployed confidently, or debugged after the fact.

## The build contract

A build takes a commit and produces an artifact. For that to be reproducible, the inputs must be pinned:

- **The base image / runtime**, by digest or exact version — not `python:3`.
- **Dependencies**, by lockfile with hashes — not `>=` ranges resolved at build time.
- **Build tools** (compilers, bundlers), by version.
- **Environment variables that affect the output**, declared, not inherited.
- **The source**, by commit hash, not by branch name.

If two builds of the same commit can differ, one of these is unpinned, and you will discover which during an incident.

## Artifacts: one build, many environments

The central rule: **build once, promote the artifact**. The binary or image that ran in staging is the one that runs in production; it is not rebuilt from the same source.

Rebuilding per environment reintroduces every source of nondeterminism at the worst moment, and it means the thing you tested is not the thing you shipped. Promotion also makes the artifact the unit of release: it has a hash, a version, a signature, and a history.

An artifact should carry:

- a content digest (immutable identity);
- a version tag (human identity);
- the commit it was built from;
- the pipeline run that produced it;
- a bill of materials: the dependency versions inside it.

Without the digest, "which build is in production?" is answered by guesswork. With it, it is answered by a query.

:::box warn "The mutable tag"

`latest` is a name that moves. A deployment that pulls `latest` cannot be rolled back to "the previous `latest`", because that name now points at the new thing. Tag with the version or digest, and keep `latest` for humans reading documentation.

:::

## Configuration is not code, but it is versioned

The twelve-factor rule is blunt: configuration lives in the environment, not in the artifact. The same image runs in staging and production; only environment variables differ.

Two consequences people miss:

1. **Config changes are deployments.** Changing a timeout by environment variable changes behaviour as surely as a code change. It needs a record, a review, and a rollback.
2. **Config must be validated at startup.** A missing `DATABASE_URL` should fail immediately with a clear message, not at the first request with a stack trace from inside a driver.

Secrets are configuration with a higher bar: never in the artifact, never in the repository, injected at runtime from a secret store, and rotated on a schedule you can state.

## Hermetic builds and the network

A hermetic build uses only declared inputs and does not reach the network mid-build. Most builds are not fully hermetic, but the closer you get, the fewer "works on my machine" failures.

Practical steps:

- Vendor or cache all dependencies through a proxy you control.
- Pin the package index and verify hashes.
- Fail the build if a new dependency appears without a lockfile change.
- Record the exact command line.

The test: disable the network after dependency download. If the build still succeeds, it is close enough to hermetic to trust.

## Build times and the developer loop

Build time is a product decision. A five-minute build supports ten deploys a day; a forty-minute build supports one, and encourages batching — which reintroduces the risk that small changes were meant to remove.

The biggest wins are usually:

- incremental compilation with a correct cache;
- layer ordering in container builds (dependencies before source, so a source change does not reinstall packages);
- parallel test execution;
- removing steps that exist "just in case" and have not failed in a year.

:::terminal
$ docker build --build-arg COMMIT=$(git rev-parse HEAD) -t app:1.4.2 .
$ docker image inspect app:1.4.2 --format '{{.Id}}'
sha256:8f14e45fceea167a5a36dedd4bea2543...

$ docker run --rm app:1.4.2 python -c "import app; print(app.__version__)"
1.4.2
:::

## The supply chain

Every dependency is code you did not review, running with your permissions. A build should answer three questions:

1. **What is in the artifact?** An SBOM (software bill of materials) lists direct and transitive dependencies and versions.
2. **Is anything in it known-bad?** A dependency scanner against a vulnerability database, run on every build and on a schedule (new CVEs appear without a commit).
3. **Who could have changed it?** Lockfile hashes, signed artifacts, and pinned base images.

None of this is exotic. The first two are a YAML step and a lockfile; the third is a habit.

## What to do when the build is not reproducible

You will inherit this. The sequence that works:

1. Build the same commit twice in a clean environment; diff the artifacts. The differing files tell you which input is unpinned.
2. Pin that input. Repeat.
3. Add a CI job that builds twice and compares, so the property is enforced rather than hoped for.

It is unglamorous work, and it is the difference between a team that can deploy on Friday and a team that cannot.

:::practice
Take a project you can build. Write down every input its build depends on (runtime, dependencies, tools, env vars, source). For each, note whether it is pinned. Then build the same commit twice from clean and compare the artifact hashes.
:::

:::resources
WATCH | Builds, caches, artifacts — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+builds+caches+artifacts | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the artifact digest currently in production, or explain why not.
- Dependencies are locked with hashes.
- Configuration is validated at startup.
- The artifact is built once and promoted.
- I have seen an SBOM for a project I work on.
:::
