# Deciding under uncertainty

> The last chapter of the book is the one the others exist for: given a model, some noise, and consequences that are not symmetric, what should you do?

## Expected value, and its limits

The expected value of a choice is the sum of outcomes weighted by probability:

```
EV = Σ p_i · value_i
```

If a change has a 60% chance of saving $100k and a 40% chance of costing $50k, EV = 0.6 × 100 − 0.4 × 50 = $40k. Positive; take it.

The arithmetic is trivial. Three things make it hard in practice.

**The probabilities are estimates.** A decision that is robust to a 10-point error in p is worth more than one that needs p to two decimals.

**The values are not linear.** Losing $50k may matter more than gaining $100k, depending on the size of the company and the person's exposure.

**The option set is incomplete.** The best choice is often one you did not list, and EV analysis never suggests it.

## Utility, and why expected money is not enough

A utility function maps outcomes to how much you care. Concave utility means risk-averse: the second $100k is worth less than the first, so a sure $50k can beat a 50% shot at $120k.

```python
import math

def log_utility(wealth, gain):
    return math.log(wealth + gain)
```

This is why insurance exists and why companies buy redundancy that has negative EV on paper: the loss it prevents is one the business cannot absorb.

For engineering decisions, the practical version is: **asymmetric downside dominates**. A migration with a 5% chance of a week-long outage is not evaluated by its average; it is evaluated by whether the organisation survives the 5%. Kill criteria, rollbacks and staged rollouts are how you cap the downside so the EV comparison becomes meaningful again.

## The value of information

Before measuring something, ask what you would do with each possible answer. If both answers lead to the same action, the measurement is worthless — a common finding when a team wants "more data" instead of a decision.

The expected value of perfect information:

```
EVPI = E[best outcome with information] − best expected outcome without
```

If a test can tell you whether a $200k migration is needed, and you estimate a 50/50 chance, and knowing would let you avoid it half the time, the information is worth up to $100k. That is the budget for investigating.

Cheap information first: logs, existing dashboards, a five-minute query. Expensive second: an experiment, a prototype, a consultant. Never buy expensive information before reading the cheap information you already have.

## Decision rules when probabilities are unknown

Sometimes you cannot estimate p, only the range. Four rules, each with a different attitude.

**Maximin**: choose the option whose worst case is best. Pessimistic; right for safety-critical choices.

**Maximax**: choose the option with the best possible outcome. Optimistic; right when the downside is capped and cheap.

**Minimax regret**: minimise the maximum regret relative to the best choice in hindsight. Balances the two, and is the rule most people actually want.

**Laplace**: treat outcomes as equally likely and maximise the average. Defensible when you genuinely have no information.

The point is not to pick one rule forever, but to notice which one you are using and say so. "We chose the slower migration because its worst case is a one-hour rollback" is a maximin argument, and it is a good one when stated.

## Reversible and irreversible decisions

The most useful classification in engineering management.

**Two-way doors** are reversible: a config change, a feature flag, a library swap. Decide quickly, delegate, accept an error rate. The cost of deliberation exceeds the cost of being wrong.

**One-way doors** are irreversible: a public API contract, a data format written to disk, a schema migration on a large table, a vendor with a multi-year contract. Decide slowly, get review, and write the reasoning down.

Most teams invert this: they agonise over library choices and casually change a public API. Sorting decisions into the two categories takes five minutes and fixes the allocation of attention.

## Uncertainty in the estimate itself

Any number you present is an estimate with a range. Presenting a point estimate invites a commitment to it, and the commitment will be wrong.

Three habits.

**Give a range and a confidence**: "8–12 weeks, 80% confident". The width is information, not weakness.

**Name the biggest uncertainty** and how you would reduce it. That converts a range into a plan.

**Use reference classes**: how long did the last three similar projects take? Base rates beat optimism, and the optimism bias is the most reliably documented bias in project estimation.

```python
def with_range(point, low_factor=0.6, high_factor=1.8):
    return (point * low_factor, point * high_factor)
```

Multiplying a point estimate by 0.6 and 1.8 is crude and dramatically better calibrated than the point estimate alone.

## A worked decision

Should we re-platform the ingestion pipeline? Options: keep it, patch it, rewrite it.

| Option | Cost | P(success) | Outcome if success | Outcome if failure |
|---|---|---|---|---|
| Keep | 0 | 1.0 | Status quo, $0 | — |
| Patch | $40k | 0.8 | $150k saved over 2 years | $40k spent, still slow |
| Rewrite | $220k | 0.55 | $400k saved | $220k spent, no gain |

EV: keep = 0; patch = 0.8 × 150 − 40 = $80k; rewrite = 0.55 × 400 − 220 = $0k.

Patch wins on EV and has a bounded downside. The rewrite's upside is larger but it is roughly break-even and it consumes the team for a quarter. The recommendation is patch, with a review in six months — and the reasoning is written down, so the decision can be revisited when the numbers change.

That is the whole method: enumerate, estimate, weight, compare, and record the assumptions so the decision is auditable.

:::practice "Make one decision formally"
1. Take a real decision you face. List at least three options, including "do nothing".
2. For each, write cost, probability of success, and the outcome under success and failure.
3. Compute EV. Then compute the worst case and the regret for each.
4. Classify the decision as reversible or irreversible and say whether your process matched.
5. Compute what information would be worth, and whether it is cheaper than deciding now.
6. Write a five-line decision record with the assumptions and the review date.
:::

:::resources
WATCH | Deciding under uncertainty — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+deciding+under+uncertainty | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I compare at least three options, including doing nothing.
- I state whether I am maximising EV or protecting against the downside, and why.
- Every significant decision gets a short written record with assumptions and a review date.
:::
