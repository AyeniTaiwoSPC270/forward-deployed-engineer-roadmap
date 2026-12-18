# Feature flags and progressive delivery

> Deploying and releasing are different acts. Deployment puts code on a server; release exposes it to a user. Separating them turns a one-way door into a dial, and the dial is the difference between a risky Friday and a boring one.

## The distinction that changes everything

Without flags, deploy and release are the same event. The moment the new code is live, every user sees the new behaviour, and the only rollback is another deploy — which itself takes ten minutes and might fail.

With a flag, the code is deployed dark. Nothing changes for users. Then you release deliberately: to internal users, to 1%, to 10%, to everyone. If something is wrong, you turn the flag off in seconds without touching the build.

That separation is the whole idea. Everything else — the flag service, the targeting rules, the audit log — is machinery in service of it.

## The four kinds of flag

They have different lifetimes, and confusing them is why flag debt accumulates.

**Release flags** hide unfinished work. They live days or weeks and must be removed once the feature is fully released.

**Experiment flags** split traffic to measure an effect. They live for the duration of the experiment, and their removal is part of the analysis.

**Operational flags** are kill switches for a dependency or a feature under load. They live indefinitely, and they should be few, documented, and tested.

**Permission flags** enable features for a plan or a customer. They are configuration, not release machinery, and they belong in the entitlement system rather than the flag tool.

A useful test: if nobody can say when a flag will be removed, it is probably a permission flag wearing the wrong hat.

## The mechanics

At the simplest, a flag is a boolean read from configuration:

```python
if flags.enabled("new_checkout", user_id=user.id):
    return new_checkout(cart)
return old_checkout(cart)
```

Three properties make this safe in practice.

**Evaluate consistently per user.** Hashing the user ID gives a stable bucket; a user who sees the new checkout must not flip back mid-flow. `bucket = hash(flag_name + user_id) % 100` is enough for percentage rollouts.

**Fail closed, with a cached default.** If the flag service is down, the application must decide within a timeout and continue. A flag lookup that blocks a request is an outage waiting for a bad day.

**Keep the check cheap and local.** Fetch the flag set at startup and refresh in the background, or use a local evaluation library. A network round trip per flag per request is a performance bug and a new failure mode.

```python
def enabled(name, user_id=None, default=False):
    rule = cache.get(name)
    if rule is None:
        return default
    if not rule.rollout:
        return False
    if user_id is None:
        return default
    return stable_bucket(name, user_id) < rule.rollout
```

## The rollout ladder

A release is a sequence of decisions, each of which can stop the process.

1. **Dark deploy.** Code is live, flag off. Verify the process is healthy and the old path still works.
2. **Internal users.** Employees or your own test accounts. Catches the obvious.
3. **One percent.** Real traffic, small blast radius. Watch error rate, latency, and the business metric for at least an hour.
4. **Ten percent.** If the metric moved in the wrong direction, this is where you see it with enough traffic to be sure.
5. **Fifty, then one hundred.** Each step is a chance to stop.
6. **Remove the flag.** Delete the dead branch and the old code path. This is part of the release, not a follow-up.

The steps are boring on purpose. The value is that each one bounds the damage and gives you a decision point with data.

## What to watch at each step

A rollout without measurement is a coin flip with extra steps. Three signals, in order of speed:

**Error rate and latency**, per version and per flag cohort. A spike means stop now; the cause can wait.

**The behaviour metric.** Did conversion, completion time or support tickets move? This needs enough traffic to distinguish a real effect from noise, which is why 1% is a smoke test and 10% is the first real measurement.

**The qualitative signal.** Support tickets, a customer message, a screenshot. Small rollouts often surface the bug that metrics miss, because a human notices what a dashboard does not.

Two traps. Comparing the flag cohort with everyone else is not a controlled experiment if the cohorts differ in other ways; that is why consistent bucketing and, where possible, random assignment matter. And watching only the happy path hides the failure: check the error logs for the new code path specifically, not just the aggregate.

## Rollback is a flag flip, not a deploy

This is the strongest argument for flags in a customer environment. When something goes wrong at 2 a.m., the on-call engineer can disable the feature without a build, without approval for a release, and without waiting for CI. The code stays deployed; the behaviour reverts.

The condition: the old path must still work. That is why flags are removed only after the new path is stable, and why the flag must guard a genuinely reversible change. A database migration that dropped a column is not reversible by a flag, so it needs its own expand-and-contract plan.

## Flag debt, and how to avoid it

Every flag is a branch, and every branch is a thing that can rot. After a year, a codebase with 200 flags has 200 untested combinations and a support matrix nobody can reason about.

Four rules keep it manageable.

**Name the owner and the expiry in the flag's metadata.** A flag without a removal date is permanent by accident.

**Remove the flag in the same pull request that completes the rollout**, or in a tracked follow-up within a week. The dead branch is not free: it confuses readers and hides bugs.

**Limit nesting.** Two nested flags produce four states; three produce eight. Most of them are never tested and some are incoherent.

**Audit quarterly.** List flags older than 90 days, find the owner, and decide: remove, promote to a permission, or keep with a new reason. The audit takes an hour and prevents the entropy.

## Flags in an FDE context

Customer environments make flags more valuable and more dangerous.

More valuable, because you often cannot deploy on the customer's schedule. A flag lets the code ship with their change window and the behaviour turn on when they are ready — or when the training session happens.

More dangerous, because flags are configuration, and configuration is per customer. A flag enabled for one tenant and not another is a support burden and a security question: who can flip it, is it audited, and can a customer see a feature they did not pay for?

The minimum: an audit log of every change with who and when, a per-tenant evaluation path, and a documented list of which flags are customer-visible. Treat the flag console as production access, because it is.

:::practice "Ship something dark"
1. Add a flag around a small behaviour change in a project you own. Deploy it off; verify nothing changed.
2. Turn it on for your own user ID only. Verify the new path, then the old path by turning it off.
3. Implement percentage rollout with a stable hash of user ID. Confirm the same user always gets the same bucket.
4. Simulate the flag service being down. Confirm the app still serves requests with the default.
5. Run the ladder on a low-traffic endpoint: 1%, 10%, 100%, watching error rate at each step.
6. Remove the flag and the dead code in a follow-up commit. Note how much code disappeared.
:::

:::resources
WATCH | Feature flags and progressive delivery — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+feature+flags+progressive+delivery | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I separate deploy from release, and rollback is a flag flip where possible.
- Every flag has an owner, a removal date and a documented default.
- I watch error rate and the behaviour metric at each step of a rollout.
:::
