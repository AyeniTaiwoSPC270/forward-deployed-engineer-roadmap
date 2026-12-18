# Estimation and intervals

> A number without an interval is an opinion with a decimal point.

## Estimators and their properties

An estimator is a rule for producing a guess from data. Three properties matter:

- **Unbiased**: E[θ̂] = θ. The sample mean is unbiased for the population mean; the sample variance with denominator n is biased (it divides by n instead of n − 1), which is why the corrected version exists.
- **Consistent**: θ̂ → θ as n → ∞. Unbiasedness is about the average over repeated samples; consistency is about what happens as data grows.
- **Efficient**: among unbiased estimators, the one with the smallest variance. The sample mean is efficient for the normal mean; it is a poor estimator for a heavy-tailed distribution's centre, where the median or a trimmed mean is better.

Mean squared error combines both: MSE = bias² + variance. A slightly biased estimator with much lower variance can beat an unbiased one — this is the entire argument for regularisation in regression.

## Confidence intervals for a mean

With known σ: X̄ ± z_{α/2} · σ/√n.

With unknown σ, use s and the t-distribution with n − 1 degrees of freedom: X̄ ± t_{α/2, n−1} · s/√n.

For a 95% interval, z = 1.96 (use 2 for mental arithmetic). The interval is symmetric around the estimate and shrinks as √n.

Interpretation, precisely: if we repeated the sampling procedure many times, about 95% of the intervals constructed this way would contain the true mean. It is not "there is a 95% probability that μ is in this interval" under frequentist assumptions — μ is fixed, the interval is random.

That distinction sounds academic until you compare two intervals and someone says "the true value is probably in the overlap".

## Confidence intervals for a proportion

For a proportion p̂ with n observations, the Wald interval is

p̂ ± z √(p̂(1 − p̂)/n).

It fails badly when p̂ is near 0 or 1 and n is small — exactly the case for error rates. The Wilson interval is better behaved and is what you should use for rates:

(p̂ + z²/(2n) ± z √(p̂(1 − p̂)/n + z²/(4n²))) / (1 + z²/n).

For a service with 0 errors in 1,000 requests, Wald gives 0 ± 0, which is obviously wrong; Wilson gives roughly [0, 0.0038]. "Zero observed" is not "zero possible".

## The bootstrap

When the statistic is not a mean, or the distribution is unknown, resample:

1. Draw n observations with replacement from the sample.
2. Compute the statistic on the resample.
3. Repeat 2,000–10,000 times.
4. Take the 2.5th and 97.5th percentiles as a 95% interval.

The bootstrap works because the empirical distribution approximates the population. It fails when the sample is tiny, when the statistic depends on extremes (the maximum), and when observations are dependent (time series) unless you use a block bootstrap.

It is the most useful statistical tool most engineers never learn, because it requires no distributional assumption and about fifteen lines of code.

:::box note "Overlapping intervals are not a test"

Two 95% confidence intervals that overlap do not imply no significant difference, and non-overlapping intervals are a conservative (not exact) signal. If the question is "is there a difference", compute the interval for the difference, not two intervals and a visual comparison.

:::

## Multiple comparisons

Test 20 independent hypotheses at α = 0.05 and the probability of at least one false positive is 1 − 0.95²⁰ ≈ 0.64. This is not bad luck; it is arithmetic.

If you look at 20 metrics after a release and pick the one that moved, you have not found an effect, you have found the maximum of 20 noise draws. Corrections (Bonferroni: divide α by the number of tests; Benjamini–Hochberg for false discovery rate) exist, but the better fix is to decide the metric before the release.

## What to report

For any estimate, report:

- the estimate itself, with units;
- the interval and the confidence level;
- n, and what an observation is;
- the method (normal, t, Wilson, bootstrap);
- any assumption you made and did not test.

Five lines. The interval is not decoration; it is the part that tells the reader whether the number can support the decision they are about to make.

:::practice
Take a dataset of at least 30 numbers (latencies, prices, anything). Compute the 95% interval for the mean three ways: z, t, and bootstrap. Compare the widths. Then compute the Wilson interval for the proportion above the median and compare it with the Wald interval.
:::

:::resources
WATCH | Estimation and intervals — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+estimation+intervals | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I distinguish standard deviation from standard error.
- I report intervals, not just point estimates.
- I use Wilson for proportions near 0 or 1.
- I know what a 95% interval actually means.
- I decide the metric before looking at twenty of them.
:::
