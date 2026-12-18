# README, ADR, runbook

> Documentation is read under pressure. Write it for the person who has five minutes and no context.

Four documents carry almost all the value: the README, the architecture decision record, the runbook, and the changelog. Each answers a question someone will ask when you are not available.

## The README

The README answers, in order: what is this, how do I run it, how do I test it, how does it deploy, where do I ask for help. Anything else is optional.

A README that works has these sections:

```
# Project name — one sentence on what it does

## Quick start
prerequisites, three commands, the URL it serves

## Configuration
every environment variable, its purpose, its default, whether it is secret

## Tests
how to run them, how long they take, what they do not cover

## Deploy
one command or one link, and the rollback

## Architecture
a diagram or a paragraph, and links to the ADRs

## Troubleshooting
the three failures people actually hit, with the fix
```

The quick start is the part that is always wrong. Test it by cloning into a fresh directory and following it literally; you will find a missing step within ten minutes. Do this every time dependencies change.

:::box note "The five-minute clone test"

A new engineer should be able to clone, configure, run, and see the app working within five minutes, using only the README. If they cannot, every future engineer pays that cost again.

:::

## The architecture decision record

An ADR is a short document recording a decision that was hard to reverse, the alternatives considered, and why this one won. It is not a design document; it is a decision log.

Structure:

```
# 7. Money is stored as integer cents

Date: 2027-05-12
Status: Accepted

## Context
We store prices as floats. Rounding differs across platforms and we have
seen totals off by one cent.

## Decision
All monetary amounts are integer cents, in code and in the database.
Formatting happens at the boundary.

## Consequences
No floating point in money paths. All existing columns must be migrated.
External APIs that use decimal strings are converted at the adapter.
```

Three sections, one page. The value is in the "Consequences" section, which is where most decision documents stop and most future confusion begins.

ADRs are numbered, immutable, and superseded rather than edited. When a decision changes, write ADR 12 that supersedes ADR 7. The history of why the system is shaped this way stays readable.

## The runbook

A runbook is a procedure for a specific situation, written for someone who is tired and does not know the system. It is not documentation of how the system works; it is a sequence of actions with expected results.

```
## Checkout error rate above 2%

1. Confirm the rate on the checkout dashboard (link).
2. Check the most recent deploy: `kubectl rollout history deploy/api`.
3. If a deploy happened in the last 30 minutes, roll back:
   `kubectl rollout undo deploy/api`
   Expected: error rate returns below 1% within 3 minutes.
4. If no deploy, check the payment provider status page (link).
5. If the provider is degraded, enable the queue-and-retry flag:
   `ff set payments.queue_retry true`
   Expected: errors become queued orders within 60 seconds.
6. If neither works, escalate to #payments-oncall and update the status page.

Do not restart the database.
```

Numbered steps, exact commands, expected results, and one explicit prohibition. The prohibition is often the most valuable line, because it stops the well-intentioned action that makes things worse.

## Documentation as a deliverable

On a client engagement, documentation is part of the product. Put it in the repository, version it with the code, and review it in pull requests. A wiki nobody updates is a rumour; a `docs/` directory with owners is a deliverable.

Two habits that keep docs alive:

1. **Change the doc in the same pull request as the code.** The moment a change is described as "documentation follow-up", it is lost.
2. **Date every document and name an owner.** Undated docs are assumed current until proven otherwise, usually at the worst time.

## What not to write

- A document that restates the code. If the reader wanted the code, they would read it.
- A process document nobody follows. Observe what people do, write that, or change the practice.
- A 40-page design doc for a 200-line change. Match the ceremony to the reversibility.

:::terminal
$ tree docs
docs/
  adr/
    0001-record-architecture-decisions.md
    0007-money-as-integer-cents.md
  runbooks/
    checkout-error-rate.md
    database-failover.md
  README.md
:::

:::practice
Take a project of yours with no README, or a bad one. Write the quick start by following it literally in a fresh clone, fixing every gap you hit. Then write one ADR for a decision embedded in that code.
:::

:::resources
WATCH | README, ADR, runbook — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+readme+adr+runbook | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I have followed a README literally in a fresh clone.
- My project has at least one ADR, with consequences.
- My runbook has exact commands and expected results.
- Docs change in the same pull request as the code.
- Every document has an owner and a date.
:::
