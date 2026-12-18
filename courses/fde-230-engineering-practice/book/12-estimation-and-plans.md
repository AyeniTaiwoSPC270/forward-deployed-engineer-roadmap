# Estimation, and the shape of a plan

> An estimate is not a prediction. It is a statement about uncertainty, made so that someone else can decide something. Treating it as a promise is how engineers learn to pad, and padding is how organisations lose the ability to plan.

## What an estimate is for

Three different questions get called "an estimate", and they need different answers.

**"When will this be done?"** A forecast, with a range, for a decision about a date. The honest answer is a distribution: 80% confident by the 14th, 50% by the 9th.

**"Should we do this at all?"** A sizing question. Order of magnitude is enough: days, weeks, months, or a quarter. Precision here is waste.

**"What should we do first?"** A comparison. Relative sizing — this is bigger than that — is more reliable than absolute numbers and is all the ordering needs.

Most estimation dysfunction comes from answering the first question with the confidence of the second. If the decision only needs a rough size, say "about three weeks of one person", not "17 days".

## Why estimates are wrong

Four mechanisms, and naming them makes you better at estimating.

**The planning fallacy.** People estimate the best case, ignoring the distribution of past similar work. The fix is to estimate from reference cases: "this is like the export feature, which took eleven days", not from an imagined clean run.

**Unknowns discovered late.** The work looks like a two-day change until the schema turns out to have three representations of the same entity. This is not bad luck; it is the normal shape of software. The response is to schedule the discovery first.

**Coordination cost.** A one-day change that needs a review, a security approval, a migration window and a customer notification is not a one-day change. Count the waiting, not just the typing.

**Scope creep by generosity.** "While we're in there" adds 20% per request, and nobody records it. The fix is an explicit out-of-scope list in the plan.

## The cone of uncertainty

At the start of a project, the range of possible outcomes is enormous: a factor of four either way is normal. As work proceeds, the range narrows, but only if you actually learn something — a prototype, a spike, a conversation with the person who owns the data.

| Stage | Typical range |
|---|---|
| Idea | 0.25× to 4× |
| After a spike | 0.5× to 2× |
| After the first slice ships | 0.8× to 1.25× |
| During the last 20% | ±10% |

The practical consequence: **do not commit to a date at the wide end**. Commit to a date after the spike, or commit to a date with a range and a named decision point. "We will know by the 20th whether the 3-week date holds; here is what we will have learned" is a plan. "Three weeks" on day one is a coin flip wearing a schedule.

## Decomposition that helps

A task list of "build the API" predicts nothing. Decomposition helps when each item is:

- **Small**: a day or less, so the error is contained.
- **Verifiable**: it has a definition of done someone else can check.
- **Independent enough** that finishing order is flexible.
- **Uncertainty-flagged**: mark the two items you genuinely do not understand.

A useful format for each slice: what changes, how it is tested, and what could make it take twice as long. That third column is the estimate's error bar, written down.

```text
Slice: CSV export of orders
Changes: new endpoint, query, streaming writer
Done when: 10k rows exports in under 3 s, covered by an integration test
Risk: orders table has no index on created_at; may need a migration
Size: 1 day (2 if the index is missing and the table is locked)
```

That is estimable, reviewable and honest. "Export feature: 3 days" is none of those.

## Reference class forecasting

The most reliable technique available to a working engineer: find the last three things that felt similar, and use their actual durations.

```text
Feature              Estimated   Actual
User settings page       3 d       6 d
Bulk import              2 d       5 d
Email templates          1 d       4 d
```

The pattern is not that you are slow. It is that you systematically underestimate by roughly 2×, which is the single most useful fact about your own estimating. Adjust the next estimate by the ratio you have measured, and say that you did.

This requires a log. Keep one line per item: what, estimated, actual, what surprised you. After ten entries you have a personal correction factor, which is worth more than any estimation methodology.

## Communicating the plan

A plan that people can act on has five parts.

1. **The outcome**, in the customer's words: "the finance team can close the month without exporting to Excel".
2. **The slices**, in order, each with a definition of done.
3. **The date range**, with the confidence level and what would change it.
4. **The dependencies and the waiting**, named: approvals, data access, another team's release.
5. **The out-of-scope list**, explicit, so nobody assumes.

The out-of-scope list is the part engineers skip and the part that prevents the most conflict. "Not in this phase: historical backfill, mobile layout, SSO" turns a difficult conversation into a scheduled one.

## When the estimate is wrong

It will be. The professional response is early and specific: "The migration is more complex than we thought; the date moves from the 14th to the 21st, and here is what we found." Late and vague — "it's taking longer" — destroys trust faster than the delay itself.

Two rules. **Report the moment the range changes**, not when the date passes. And **separate the new information from the new work**: "we discovered a second data source" is different from "we added a feature", and the person deciding needs to know which.

## Estimation under a fixed date

Sometimes the date is fixed: a conference demo, a contractual milestone. Then the variable is scope, not time. The professional move is to make that explicit and negotiate the cut line.

"To hit the 14th, we can ship the import with manual mapping and no preview. The preview moves to the following sprint. Which do you want?" That is a plan with a decision in it. Silently working weekends to preserve a scope that was never agreed is how good engineers burn out.

## The one-paragraph version

Estimate in ranges, from reference cases, with the uncertainties named. Estimate small things, and keep a log of estimated versus actual. Never commit to a precise date before the spike. When the range moves, say so the day it moves. And when the date is fixed, trade scope openly rather than hiding the trade in overtime.

:::practice "Estimate something you have already done"
1. Pick three tasks you completed in the last month. Write what you would have estimated before starting, then the actual.
2. Compute your personal ratio (actual ÷ estimate). Write it down as your correction factor.
3. Break one upcoming task into slices of a day or less, each with a definition of done and a risk.
4. Write the five-part plan for it: outcome, slices, range, dependencies, out-of-scope.
5. Give the plan to someone else and ask them to find the assumption you did not state.
6. When the task finishes, record the actual and the surprise. Add it to the log.
:::

:::resources
WATCH | Estimation, and the shape of a plan — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+estimation+shape+plan | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I give ranges with confidence, not single dates.
- My estimates come from reference cases and a personal correction factor.
- Every plan names its out-of-scope list and its dependencies.
:::
