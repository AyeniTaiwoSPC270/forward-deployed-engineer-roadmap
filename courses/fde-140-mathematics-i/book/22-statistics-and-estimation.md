# Estimation, uncertainty, and experiments

> A number without an interval is a guess wearing a suit. Statistics is the discipline of saying how wrong you might be, and it is the only defence against shipping a change because the graph went up.

## From sample to population

You measure 200 requests and get a mean latency of 180 ms. The population — every request the service will ever serve — has some true mean µ. Your sample mean is an **estimate**. The question statistics answers: how far off is it likely to be?

Two properties of a good estimator: **unbiased** (its expectation equals the truth) and **efficient** (it has low variance). The sample mean is both, for the mean. The sample maximum is biased low, which matters when you report "worst case" from a sample.

## Standard error, and the √n rule

The standard error of the mean is

```
SE = σ / √n
```

where σ is the population standard deviation, estimated by the sample standard deviation s. This is the most useful formula in applied statistics, because it tells you what more data buys: **quadruple the sample to halve the uncertainty**. It also tells you when more data is pointless: if SE is already 1 ms and your decision threshold is 50 ms, you are done.

```python
import math, statistics
def mean_ci(xs, z=1.96):
    n = len(xs)
    m = statistics.mean(xs)
    se = statistics.stdev(xs) / math.sqrt(n)
    return m - z * se, m + z * se
```

The `1.96` is the normal 97.5th percentile, giving a 95% interval. For small samples, use the t distribution instead; at n = 200 the difference is negligible, at n = 5 it is not.

## What a confidence interval means

A 95% confidence interval does **not** mean "there is a 95% chance the true value is in this interval". The true value is fixed; the interval is random, because it depends on the sample. The correct statement: if you repeated the experiment many times, 95% of the intervals you built this way would contain the truth.

That distinction sounds pedantic until you use it to decide. The practical reading is fine — the interval is a plausible range — but the guarantee is about the procedure, and it is why you cannot say "95% probability the treatment works" from a confidence interval alone.

## Hypothesis testing, in the shape you will use it

The ritual: a null hypothesis (no effect), a test statistic, a p-value, a threshold.

The **p-value** is the probability of seeing data at least this extreme if the null were true. It is not the probability the null is true, and it is not the probability you are wrong.

The threshold (α = 0.05) is a convention, not a law. With 20 comparisons, you expect one false positive at α = 0.05 even when nothing is happening. That is why dashboards with fifty metrics produce a "significant" result every time someone looks, and why multiple-comparison correction exists.

The useful complement to a p-value is an **effect size** with an interval. "Conversion improved by 0.4 percentage points, 95% CI [0.1, 0.7]" tells a decision-maker what they need. "p = 0.03" does not.

## Power, and the test you should have run first

**Power** is the probability of detecting an effect that is really there. It depends on the effect size, the variance, the sample size, and α. A underpowered test is worse than no test: it costs money, it often produces a null result that gets misread as "no effect", and it occasionally produces a false positive that ships.

Before running an experiment, compute the sample size needed to detect the smallest effect you care about. For a proportion:

```
n ≈ 16 σ² / Δ²        (rule of thumb for 80% power, α = 0.05)
```

If the answer is 40,000 users per arm and you have 2,000, the experiment cannot answer the question. Decide that before the launch, not after.

## A/B tests, and the six ways they mislead

**1. Peeking.** Checking the result daily and stopping when p < 0.05 inflates the false-positive rate dramatically. Fix the sample size and the duration in advance, or use a method designed for sequential testing.

**2. Assignment leakage.** Users in both arms, or a shared cache serving the old page. Verify assignment with a query, not a hope.

**3. Novelty effect.** New things get clicked. Run long enough for the effect to settle, and check whether it decays.

**4. Metric substitution.** Optimising clicks when the goal is revenue. Choose the metric that would still matter if it improved alone.

**5. Segment surprises.** An overall flat result can hide a win in one segment and a loss in another. Pre-register the segments you will examine, or you will find one by chance.

**6. Interference.** Two users in different arms affect each other through a shared market, a shared inventory, or a social graph. Standard tests assume independence, and marketplaces violate it.

None of these is exotic. All of them are the reason a "statistically significant" result can fail to reproduce next quarter.

## Observational data, and the word "because"

Experiments randomise, which is what makes causal claims possible. Observational data does not, and the gap is confounding: a third variable that moves both the input and the output.

Users who use feature X churn less. Does X cause retention, or do engaged users both use X and stay? Without randomisation, you cannot separate them. The tools — matching, regression adjustment, instrumental variables, difference-in-differences — all try to reconstruct a comparison that randomisation would have given you for free. They are useful and they are fragile.

For an FDE, the practical rule: when a customer says "the new dashboard increased adoption", ask how users were assigned to it. The answer determines whether you have a finding or a story.

## Reporting numbers people can act on

Five rules that make a report trustworthy.

**Give the count.** "p95 latency is 240 ms (n = 12,480 over 24 h)" beats "p95 is 240 ms".

**Give the interval.** Especially for a difference or an estimate from a sample.

**Name the comparison.** "Up 12% week over week" needs last week's absolute number, not just the percentage.

**Separate measurement from interpretation.** The data says conversion fell 0.3 points; the interpretation is that the new checkout confused users. Keep them in different sentences.

**Show the denominator.** "40% of users hit the error" means something different at 50 users and 50,000. And check the denominator for survivorship: users who never loaded the page are not in your analytics.

## The one-page toolkit

For most engineering decisions you need: the mean and standard deviation, a confidence interval, a sample size calculation, and a chart that shows the distribution rather than a single bar. Add a two-proportion test for A/B results, and you have 95% of what the job requires.

The remaining 5% — regression, hierarchical models, causal inference — is real and worth learning later. It is not worth using badly now.

:::practice "Put intervals on three numbers"
1. Measure the latency of 200 requests to a service you control. Report mean, standard deviation, and a 95% confidence interval.
2. Compute how many samples you would need to halve that interval. Verify empirically with a second run.
3. Compute the sample size for an A/B test detecting a move from 5% to 5.5% conversion at 80% power. Compare with your actual traffic.
4. Take a p-value from any published claim you can find. Write down the effect size and the interval. Is the claim actionable?
5. Simulate 20 A/B tests with no real effect and α = 0.05. Count how many come out "significant". Explain the result.
6. Rewrite one metric report you have produced to include n, an interval, and the comparison baseline.
:::

:::resources
WATCH | Estimation, uncertainty, and experiments — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+estimation+uncertainty+experiments | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I attach n and an interval to every estimate I report.
- I compute the sample size before running a test, not after.
- I distinguish an experiment from an observational comparison when I make a causal claim.
:::
