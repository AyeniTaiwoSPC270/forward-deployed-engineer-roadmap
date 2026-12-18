# Technical debt as a budget

> Debt is not a moral failing. It is a trade: something now in exchange for something later. The problem is that most teams take the loan without recording the interest rate.

## The four kinds of debt

The metaphor is useful only if you distinguish the types, because they have different costs and different fixes.

**Deliberate, prudent.** "We will ship the CSV export without pagination because the customer's dataset is 800 rows; we will add pagination when it grows." Documented, with a trigger. This is good engineering.

**Deliberate, reckless.** "No time to add tests, ship it." Also a choice, also a trade, but nobody wrote down the cost. The bill arrives as an incident.

**Inadvertent, prudent.** "Now that we understand the domain, this abstraction is wrong." You did the best you could; learning changed the answer. Normal and healthy.

**Inadvertent, reckless.** "We did not know that this library was unmaintained." Preventable with a little diligence, and expensive when discovered at the wrong moment.

The classification matters because the response differs. Deliberate prudent debt is managed. Deliberate reckless debt is a conversation about incentives. Inadvertent debt is a learning signal, and the fix is to make the learning cheaper next time.

## The interest, expressed in units engineers care about

Vague warnings about "maintainability" lose every argument with a deadline. Convert debt into things that are already on the roadmap.

**Lead time.** How long does a small change take? If adding a field takes two days because of three layered abstractions, the interest is paid on every feature.

**Change failure rate.** How often does a deploy break something? Untested paths and hidden coupling show up here.

**Incident cost.** Hours spent, customers affected, and the engineering hours diverted. A flaky deploy pipeline that fails once a day for ten minutes costs fifty hours a year before anyone counts the context switching.

**Onboarding time.** How long until a new engineer ships something? A codebase that takes three weeks to understand is charging rent to every hire.

**Compute and licences.** Sometimes literal money: an inefficient query, an over-provisioned cluster, a duplicate SaaS subscription.

Pick one or two, measure them before and after, and the conversation stops being about taste.

## Making the invisible visible

Debt is invisible by default: it lives in the heads of the people who have suffered it. Three lightweight practices make it discussable.

**A debt register** with five columns: what, where, cost, trigger, owner. Not a backlog of wishes; a list of known trades with an interest rate.

```text
What: orders endpoint does N+1 queries
Where: api/orders.py:88
Cost: p95 1.2s at 500 orders; will worsen linearly
Trigger: average order count per customer exceeds 20 (now 6)
Owner: payments team
```

**The "boy scout" rule, bounded.** Leave the code a little better than you found it, within the diff you are already touching. Not an unrequested refactor; a rename, a deleted dead branch, a test for the line you just changed.

**The 10% rule, if you can get it.** Reserve a fraction of each iteration for debt that has a named cost. Ten percent is small enough to defend and large enough to matter over a year.

## Paying it down, in the right order

Not all debt should be repaid, and the order matters.

**First: debt on the path you are about to change.** If you are adding a feature to the module with the tangled abstraction, fix enough of the abstraction to add the feature cleanly. You were going to touch it anyway; the marginal cost is small and the interest stops immediately.

**Second: debt that causes incidents.** Anything that has already paged someone, or that blocks rollback, or that makes the backup unverifiable. This is not optional; it is risk.

**Third: debt that slows every change.** The test suite that takes forty minutes, the build that fails randomly, the local setup that takes a day. These compound across the whole team.

**Last: debt that is merely ugly.** Inconsistent naming, an old pattern in a stable module, a TODO from three years ago. Real, low interest, and rarely worth a dedicated sprint.

The trap is treating the last category as urgent because it is visible, while the first two are invisible because everyone has adapted to them.

## Refactoring without a rewrite

The most expensive response to debt is the rewrite, and it is usually chosen for emotional reasons. The disciplined alternative is incremental change, protected by tests.

1. **Pin the behaviour** with tests, including the ugly edge cases. Characterisation tests, not aspirational ones.
2. **Introduce a seam**: an interface, a function boundary, a feature flag, so old and new can coexist.
3. **Move one caller at a time**, deploying between steps.
4. **Delete the old path** when the last caller is gone, in a separate commit that is easy to review.
5. **Remove the seam** if it was temporary. A seam left behind is new debt.

This is slower than a rewrite in the first week and dramatically faster by month three, because it never stops shipping.

## When the debt is not yours

As an FDE, you will inherit a customer's codebase and be asked to "clean it up". Resist the urge to repay someone else's loan with your time and their risk.

Ask three questions. What is the cost that they feel? Which change is coming that this debt will block? What is the smallest change that unblocks it?

Then propose the smallest change, with the evidence. A customer who hears "this will make your next release take two days instead of two weeks" funds the work. A customer who hears "the code is bad" hears an insult to their team.

And leave the register behind. A short document listing what you found, what it costs and what you did not fix is a gift. It lets their team make the trade with their own budget, which is exactly right.

## The honest position

Some debt is correct. A prototype that will be deleted should not be refactored. A migration path that will be removed in six months should not be perfected. A script that runs once should not have tests.

The question is never "is there debt?" It is: **do we know what we borrowed, what it costs, and when we will repay it?** A team that can answer that is healthy even with a messy codebase. A team that cannot is in trouble even when the code looks tidy.

:::practice "Price one piece of debt"
1. Find one piece of debt in a project you own. Write the register row: what, where, cost, trigger, owner.
2. Measure the cost in one unit: lead time for a small change, or p95 latency, or minutes of CI.
3. Pick the highest-interest item and fix only enough to unblock the next change. Record the before and after.
4. Add a characterisation test around a piece of behaviour before changing it. Confirm it passes on the old code.
5. Remove one dead branch or unused abstraction. Note how many lines disappeared and what got clearer.
6. Write a one-page debt summary for a codebase you did not write, with what you would not fix and why.
:::

:::resources
WATCH | Technical debt as a budget — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+technical+debt+budget | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the debt I have taken on, its cost, and its trigger for repayment.
- I fix debt on the path of the change I am already making, before debt that is merely ugly.
- I refactor incrementally behind tests, and I delete the old path.
:::
