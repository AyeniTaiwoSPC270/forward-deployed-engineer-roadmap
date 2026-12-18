# Release and rollback

> Every release is an experiment. The only question is whether you can stop it.

Deploying is not the same as releasing. Deploying puts code on a server; releasing exposes it to users. Separating the two is what makes a Friday afternoon deploy boring, which is the highest compliment a deployment can receive.

## The three switches

Modern delivery has three independent controls, and confusing them is the source of most release pain.

| Control | Question | Reversible by |
|---|---|---|
| Deploy | is the code on the machines? | redeploy previous artifact |
| Release | can users see the change? | flip a flag |
| Migrate | has the data changed shape? | usually nothing |

The last row is the important one: code is reversible, data is not. A migration that drops a column cannot be undone by redeploying the previous version. This is why migrations get their own discipline — expand, migrate, contract — and why a release plan has to name the data step explicitly.

## A release plan, in nine lines

Before any production release, you should be able to write:

1. **Artifact**: version and digest being deployed.
2. **Change**: one paragraph, in user terms.
3. **Risk**: what is most likely to break, and the metric that would show it.
4. **Migration**: what happens to existing data, and whether it can be undone.
5. **Flag**: the switch that turns it off, and who can flip it.
6. **Watch**: the dashboard, the log query, the alert.
7. **Window**: when, and who is around.
8. **Rollback**: the exact command, and the state you return to.
9. **Owner**: one name.

If a line is blank, the release is not ready. Nine lines take ten minutes and replace an hour of incident improvisation.

## Deploy strategies

**Recreate.** Stop the old, start the new. Downtime, simple, fine for internal tools.

**Rolling.** Replace instances in batches; old and new coexist briefly. Requires the API and schema to tolerate both versions — the compatibility rule.

**Blue/green.** Stand up the new environment, switch traffic, keep the old warm for rollback. Fast rollback; double the infrastructure cost during the switch.

**Canary.** Send 1–5% of traffic to the new version, watch error rate and latency, then ramp. Catches failures that tests cannot, at the cost of complexity and a longer release.

Whichever you use, the compatibility rule applies: **during a rolling or canary release, two versions of your code talk to the same database and each other.** Additive schema changes only; read both old and new fields; never assume the other service is on your version.

:::box note "The rollback you have not rehearsed"

A rollback procedure that has never been executed is a hypothesis. Rehearse it in staging at least once per release cycle, including the database step. The first execution should not be during an incident, with the client watching.

:::

## Rollback versus roll-forward

When a release misbehaves, two options compete:

**Roll back** restores a known state quickly. It is almost always right when the change is isolated, the artifact is available, and no irreversible migration has run.

**Roll forward** fixes the problem with a new release. It is right when the rollback would lose data, or when the old version cannot run against the new schema, or when the bug is small and the fix is obvious.

The decision rule: **if you cannot state the state you return to, you cannot roll back.** Know before you deploy whether the previous artifact is still deployable against the current database.

## Versioning a service

For a deployed service, the version is a promise of traceability: every log line, metric, and error report can be tied to a build. Tag `v2.3.1`, write the tag into the artifact's metadata, and expose it at `/version` so that "what is running?" is a request, not a meeting.

For anything another team consumes, semantic versioning is a contract. Breaking a consumer's build with a patch release destroys trust faster than any outage.

## Release notes are for humans

A changelog generated from commit titles is a list of implementation details. A release note says what changed for the user, what they need to do, and what is now deprecated.

```
## 2.3.0 — 2027-05-18
### Added
- Saved cards at checkout (opt-in per merchant).
### Changed
- Refund confirmation emails now include the original charge date.
### Deprecated
- `POST /v1/charges` without an idempotency key; will be required from 2.4.
```

Three sections, no adjectives, a date. The deprecation line is the one that saves someone a week.

:::terminal
$ kubectl set image deploy/api api=registry/app:2.3.0
$ kubectl rollout status deploy/api --timeout=5m
$ kubectl rollout undo deploy/api        # the rehearsed command

$ curl -s https://api.example.com/version
{"version":"2.3.0","commit":"9b7e2d4","built":"2027-05-17T21:04:11Z"}
:::

## The Friday rule

"Never deploy on Friday" is a proxy for a real constraint: deploy only when the people who can diagnose a failure are available. If your rollback is one command and your monitoring is good, Friday is fine. If neither is true, the day is irrelevant — Tuesday will hurt just as much.

Fix the constraint, not the calendar.

:::practice
Write a nine-line release plan for a change you have made, including the exact rollback command. Then rehearse the rollback in a test environment and time it. If it takes more than five minutes, find out which step is manual.
:::

:::resources
WATCH | Release and rollback — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+release+rollback | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the artifact and digest of the current release.
- My last release had a flag or a rehearsed rollback.
- Migrations are additive and reversible, or explicitly one-way.
- I know what `/version` returns in production.
- I have written release notes a user could understand.
:::
