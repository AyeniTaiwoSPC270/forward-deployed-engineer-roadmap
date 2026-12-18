# Commits, branches, history

> History is the only documentation of intent that cannot drift, because it is written at the moment of the decision.

A commit message is read far more often than it is written: by `git blame` at 3 a.m., by the person bisecting a regression, by the reviewer of the next change, by you in a year. It costs ninety seconds to write well and saves hours each time it is read.

## The anatomy of a good commit

```
fix(charge): reject negative totals before calling the gateway

A refund applied twice produced a negative subtotal, which the payment
gateway rejected with a 422 that surfaced to the user as "card declined".
Now the charge endpoint raises InvalidTotal (400) before the gateway call.

Verified with test_charge_rejects_negative_total; the regression is in
the linked incident FDE-1142.

Refs: FDE-1142
```

Four parts:

1. **Subject**: imperative mood, under ~72 characters, scoped. "fix(charge): reject negative totals" tells you what changed before the body.
2. **Why**: the behaviour that was wrong, the condition that triggered it, the consequence. Not "fix bug".
3. **What changed**: one or two sentences, only where the diff is not obvious.
4. **Evidence**: the test that pins it, the ticket, the incident. A commit that claims a fix and does not name its test is a claim.

The imperative mood ("reject", not "rejected" or "rejects") is not pedantry: it completes the sentence "If applied, this commit will…", which is exactly the question a reader has.

## Commits as a sequence

A branch's commits should each be coherent: the code compiles, the tests pass, and the change could be reverted alone. This is not always achievable in the moment, but it is achievable before you request review, by interactive rebase:

- squash the "fix typo" and "actually fix typo" into the commit they fix;
- split the commit that does two things;
- reword the message that says "wip".

The result is a history where `git log --oneline` reads as a list of decisions, and `git bisect` lands on a commit whose message explains itself.

:::box warn "Do not rewrite shared history"

Rebase and amend are for commits that exist only on your branch. Once a commit is on a shared branch that others may have pulled, rewriting it forces them to recover. If you must, coordinate first — or revert instead.

:::

## Branches: the shape

Two shapes dominate.

**Trunk-based.** `main` plus short-lived branches, merged within a day or two. Chosen by teams that deploy frequently, because it is the only shape that keeps integration continuous.

**GitHub flow / PR branches.** Effectively trunk-based with mandatory review. The branch is a review container, not a development home.

The shape to avoid is **long-lived environment branches** (`develop`, `release/2.3`, `staging`) that drift from each other. Each branch is a parallel history; merging between them is a recurring source of "fixed in one, missing in another" bugs. Environment differences belong in configuration, not in branches.

## Tags are for releases, not for hope

A tag is an immutable name for a commit. `v2.3.0` should mean: this exact tree was built, tested, and deployed. If a tag can move, it means nothing; if a release is built from an untagged commit, reproducing it a month later becomes archaeology.

Semantic versioning gives the number meaning for libraries and APIs:

| Change | Version | Example |
|---|---|---|
| backwards-incompatible | major | `1.4.2 → 2.0.0` |
| backwards-compatible feature | minor | `2.0.0 → 2.1.0` |
| backwards-compatible fix | patch | `2.1.0 → 2.1.1` |

For a deployed service, the tag is mostly an identifier; for anything another team consumes, the number is a contract. Get it wrong once — ship a breaking change as a patch — and every consumer's lockfile lies.

## Signed, linear, or neither

Three choices teams argue about, briefly resolved:

- **Linear history** (rebase before merge) makes `git bisect` and `git log` simple; it loses the "these commits were developed together" grouping. Fine for most teams.
- **Merge commits** preserve grouping and the pull request boundary; history is a graph. Fine, if your tooling handles it.
- **Signed commits** prove authorship if your threat model includes a compromised developer account. Rarely the highest-value control; do it if compliance asks.

Pick one, write it in `CONTRIBUTING.md`, and stop arguing. The cost of inconsistency is higher than the cost of either choice.

:::terminal
$ git log --oneline -5
9b7e2d4 refactor(pricing): extract floor-division helper
3f2a1c1 test(pricing): pin member discount on inexact totals
a41d09e fix(charge): reject negative totals before gateway call
77c1b02 docs(adr): record the cents-only money decision
1f0e8aa chore(ci): cache pip downloads between runs

$ git show --stat a41d09e
:::

## The commit you will wish you had written

Six months from now, someone will run `git blame` on the line that caused an outage. They will see your name and a hash. What they read next determines whether they understand the system or interrupt you.

Write for that person. They are tired, they are under pressure, and they are you.

:::practice
Take any repository you have worked in. Find a commit whose message is unhelpful. Rewrite it as if it were the only explanation of the change: subject, why, what, evidence. Do not change the code.
:::

:::resources
WATCH | Commits, branches, history — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+commits+branches+history | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- My last commit subject is imperative and scoped.
- My last commit body says why, not just what.
- My branch history would survive `git bisect`.
- I know my team's merge strategy, and it is written down.
- My last release has an immutable tag.
:::
