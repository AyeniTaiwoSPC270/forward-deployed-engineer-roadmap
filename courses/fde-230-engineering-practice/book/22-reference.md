# Reference

Templates and checklists for the artefacts this course asks you to produce. Copy them, fill them in, keep them in the repository.

## Pull request template

```
## What

One paragraph: what changes for the user or the system.

## Why

The problem, the ticket, or the incident. Link it.

## How verified

The tests that pin the behaviour, plus anything run by hand.
Paste the command and the result.

## Risk and recovery

What is most likely to break, the metric to watch, the flag,
and the exact rollback.

## Checklist

- [ ] Self-reviewed the diff
- [ ] Tests added or updated
- [ ] No secrets, debug prints, or unrelated files
- [ ] Docs updated in this PR
```

## Commit message template

```
<type>(<scope>): <imperative summary, <= 72 chars>

Why this change is needed: the behaviour that was wrong, the condition,
the consequence. Wrap at 72.

How it was verified, and the ticket or incident reference.

Refs: FDE-000
```

Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`, `build`, `ci`.

## Release plan

```
Artifact:   app 2.3.0 (sha256:...)
Change:     saved cards at checkout, opt-in per merchant
Risk:       payment provider timeouts during tokenisation
Metric:     checkout error rate, p95 latency
Migration:  additive column; no backfill required
Flag:       payments.saved_cards (off by default)
Watch:      checkout dashboard, provider status page
Window:     Tue 10:00–12:00, two engineers available
Rollback:   kubectl rollout undo deploy/api; flag off
Owner:      name
```

## Incident timeline entry

```
14:05  Alert: checkout error rate 6% (threshold 2%)
14:07  Declared incident; IC assigned; comms assigned
14:09  Deploy at 14:02 identified as most recent change
14:11  Rollback started
14:14  Error rate 0.4%; monitoring
14:30  Incident closed; review scheduled
```

## Blameless review template

```
# Incident review — checkout errors, 18 May

## Impact
12% of checkout attempts failed for 9 minutes; ~140 orders.

## Timeline
(link or inline)

## Contributing factors
1. The release had no canary stage.
2. Tokenisation errors were not covered by a test.
3. The alert threshold was set at 5%, above the client's tolerance.

## What went well
Rollback was one command and took 2 minutes.

## Actions
| Action | Owner | Date | Type |
|---|---|---|---|
| Add canary stage | ... | ... | prevent |
| Test tokenisation failure | ... | ... | prevent |
| Lower alert threshold to 2% | ... | ... | detect |
```

## ADR template

```
# N. Title in the imperative

Date: YYYY-MM-DD
Status: Proposed | Accepted | Superseded by ADR-M

## Context
The forces at play: constraints, requirements, what we tried.

## Decision
What we will do, in one or two sentences.

## Consequences
What becomes easier, what becomes harder, what must be migrated,
what we are explicitly not doing.
```

## Runbook template

```
# <Alert or symptom>

## Symptoms
What the user or the dashboard shows.

## Impact
Who is affected and how badly.

## Steps
1. Verify: exact command or link. Expected result.
2. Mitigate: exact command. Expected result.
3. If not resolved: next check.
4. Escalate: channel, name, criteria.

## Do not
The action that makes it worse.

## Rollback
The exact command and the state it returns to.
```

## README checklist

- [ ] One sentence saying what this is
- [ ] Quick start: prerequisites and three commands
- [ ] Every environment variable, with default and secret flag
- [ ] How to run tests, and how long they take
- [ ] How to deploy, and how to roll back
- [ ] Architecture paragraph plus ADR links
- [ ] Three troubleshooting entries
- [ ] Tested by following it in a fresh clone

## Pipeline checklist

- [ ] Lint and unit tests under two minutes
- [ ] Stages ordered cheapest-first
- [ ] Dependencies cached on the lockfile hash
- [ ] Artifact built once, promoted, digest recorded
- [ ] Required checks cannot be skipped by commit message
- [ ] Flaky stages quarantined with an owner and a date
- [ ] Secrets unavailable to fork pull requests

## Review checklist

- [ ] Description names what, why, verification, recovery
- [ ] Diff under ~400 lines, or a reading guide
- [ ] Deleted lines examined
- [ ] New branches have tests
- [ ] No changed defaults, broad excepts, secrets, debug output
- [ ] Migrations are additive and reversible
- [ ] Callers of changed interfaces identified

## Glossary

**ADR** — architecture decision record; an immutable note recording a decision and its consequences.

**Artifact** — the built, immutable thing deployed; identified by digest.

**Canary** — a release to a small fraction of traffic before the rest.

**Expand and contract** — a migration pattern: add the new shape, migrate readers and writers, remove the old.

**Hermetic build** — a build that uses only declared inputs and does not reach the network.

**Incident commander** — the person who owns decisions and the timeline during an incident, and does not debug.

**Promotion** — moving the same artifact between environments without rebuilding.

**Runbook** — a numbered procedure for a specific operational situation, with expected results.

**SBOM** — software bill of materials; the dependency inventory of an artifact.

**Trunk-based development** — integrating small changes into the main branch at least daily.

:::resources
WATCH | Reference — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+reference | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
