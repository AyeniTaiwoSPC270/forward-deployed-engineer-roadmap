# Small changes, trunk-based

> The unit of risk is not the feature. It is the merge.

A feature that takes three weeks is not risky because it is big. It is risky because for three weeks it exists somewhere other than the main line, diverging from everyone else's work, accumulating conflicts, and hiding integration problems until the worst possible moment.

Trunk-based development is the discipline of keeping the main branch releasable at all times, and integrating every change into it within a day or two. It is not a tool; it is a size constraint enforced by habit.

## Why long-lived branches fail

A branch open for two weeks has three costs that compound:

**Merge pain grows superlinearly.** Two branches touching the same files conflict in ways that require a human to reconstruct intent. The longer the branch, the more of the merge is interpretation rather than resolution.

**Integration is deferred, not avoided.** The feature is tested against a snapshot of `main` from two weeks ago. The bugs that appear when it meets today's `main` are discovered by whoever merges, usually under time pressure.

**Review becomes all-or-nothing.** A 2,000-line pull request cannot be reviewed properly, so it is approved on trust. Large changes get *less* scrutiny per line, not more.

The alternative is not "no branches". It is branches that live for hours or a day, each one a complete, deployable slice.

## What "small" means concretely

Small is not a line count, but the line count is a symptom. A change is small when:

- it does one thing, and the description can name that thing in one sentence;
- it can be deployed on its own without breaking the product (feature flags count);
- a reviewer can hold the whole change in their head;
- reverting it undoes exactly one decision.

A 600-line change that deletes a vendored dependency and replaces it with a 20-line function can be small in this sense if it is mechanical and well-described. A 40-line change that alters a pricing rule, a schema, and a timeout is three changes.

:::box note "The refactor-first pattern"

When a feature needs a refactor, ship the refactor first as its own pull request, with tests passing and no behaviour change. Then ship the feature. Two small reviews beat one large one, and the refactor is reversible independently.

:::

## Slicing a feature

The hard skill is cutting a feature vertically so each slice is deployable. Consider "customers can pay with a saved card".

A bad slice is "backend first": a schema change, an endpoint, an SDK integration, and no way to exercise any of it until the front end arrives three weeks later.

Good slices, each deployable:

1. **Schema and read path.** Add the table and a read-only endpoint; nothing writes yet. Deploy. No user-visible change.
2. **Write path behind a flag.** Save a card from the API; the flag is off for everyone.
3. **Front end behind the same flag.** Internal users only.
4. **Enable for 5% of traffic**, watch the failure rate.
5. **Enable for all**, delete the flag in a follow-up.

Each slice is small, reviewable, reversible, and observable. The feature flag is not a hack here; it is what turns a deployment into a decision you can take back.

## The flag is a debt, not a home

Feature flags let you merge unfinished work safely. They also accumulate. A flag that has been at 100% for six months is dead code with a branch in it, and every future reader pays for it.

Rule: every flag has an owner and a removal date in its description. The follow-up pull request that deletes the flag is part of the feature, not optional cleanup. If a flag is still needed after a month, it is a configuration option, not a flag — name it accordingly.

## Continuous integration means what it says

"CI" is often used to mean "a pipeline runs on pull requests". The original meaning is stronger: everyone integrates into `main` at least daily, and `main` is always green.

The consequences are practical:

- **No red main.** If `main` is red, the next person cannot tell whether their failure is theirs. Fix or revert within the hour; revert is usually faster.
- **Tests must be fast enough to run on every integration.** A 40-minute suite makes daily integration impossible in practice, which is why pipeline speed is an engineering requirement, not a convenience.
- **The build is the only way in.** No direct pushes, no "just this once". Exceptions become the norm within a month.

:::terminal
$ git switch -c charge-saved-card-read
# ... small change ...
$ git push -u origin HEAD
$ gh pr create --fill
# review, green pipeline, merge within a day

$ git switch main && git pull
$ git switch -c charge-saved-card-write
:::

## When you cannot go small

Some changes are genuinely atomic: a framework upgrade, a database engine migration, a protocol change across three services. These are the exceptions that need a different discipline:

- **Rehearse** on a copy of production data.
- **Expand and contract**: add the new thing alongside the old, migrate readers, then remove the old. Never change a shared interface in one step.
- **Ship behind a switch**, and know exactly how to flip it back.
- **Write the rollback plan before the change**, not during the incident.

The existence of a rehearsed exception is what lets you insist on small changes everywhere else.

:::practice
Take a feature you have built (or one from the course). Cut it into slices, each deployable on its own, each reversible. For each slice, write the one sentence a reviewer would need to approve it. If a slice needs another slice to be meaningful, it is not a slice.
:::

:::resources
WATCH | Small changes, trunk-based — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+small+changes+trunk+based | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- My last branch lived less than two days.
- My last pull request did one thing.
- I have reverted something instead of debugging it on main.
- I know how to slice my current work into deployable pieces.
- I have deleted a feature flag this month, or scheduled it.
:::
