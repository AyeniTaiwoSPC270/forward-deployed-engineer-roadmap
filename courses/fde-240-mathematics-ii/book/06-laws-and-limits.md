# Large numbers and the central limit

> Two theorems explain why statistics works at all, and both are stated with conditions that production data routinely violates.

## The law of large numbers

The sample mean of n independent observations with finite mean μ converges to μ as n grows. Weak version: for any ε > 0, P(|X̄ₙ − μ| > ε) → 0.

This is what makes simulation useful: run the experiment enough times and the average settles. It is also what makes "we'll average over the month" reasonable — provided the process is stationary over the month, which is a much stronger assumption than independence.

The law says nothing about the rate. With heavy tails, convergence can be so slow that the sample mean is useless at realistic n. The Cauchy distribution has no finite mean at all; its sample mean does not converge, and a single enormous observation can dominate forever.

## The central limit theorem

For independent observations with finite mean μ and variance σ², the standardised sample mean converges in distribution to a standard normal:

(X̄ₙ − μ) / (σ/√n) → N(0, 1).

Equivalently, X̄ₙ is approximately N(μ, σ²/n) for large n.

Three things follow, and they are the backbone of the rest of this book:

1. **The standard error is σ/√n.** Precision improves with the square root of sample size: to halve the error, quadruple the sample.
2. **The sampling distribution is roughly normal**, regardless of the shape of the underlying data, which is why z-scores and t-tests work on non-normal data.
3. **The approximation is about the mean, not the data.** The individual observations are still skewed; only their average becomes normal.

:::box warn "Where the CLT fails"

- **Dependence.** Correlated observations reduce the effective n. A thousand requests during one outage are not a thousand independent samples.
- **Heavy tails.** If the variance is infinite or very large, convergence is slow or absent, and the normal approximation underestimates the probability of extremes.
- **Small n with skew.** For n = 10 from a strongly skewed distribution, the normal approximation can be badly wrong. This is why the t-distribution exists and why bootstrapping is often better.
- **The wrong quantity.** The CLT is about means. It says nothing about the maximum, the 99.9th percentile, or the probability of at least one failure.

:::

## Standard error in practice

If σ is unknown, estimate it with the sample standard deviation s and use s/√n. For small samples, use the t-distribution with n − 1 degrees of freedom instead of the normal; the difference matters below about 30 observations and matters a lot below 10.

The standard error is not the standard deviation. The standard deviation describes the spread of the data; the standard error describes the uncertainty of the mean. Reporting one as the other is one of the most common statistical errors in engineering write-ups.

## Sample size, backwards

If you want a confidence interval of half-width h for a mean, with estimated σ:

n ≈ (z σ / h)².

For a proportion near 0.5, the worst case:

n ≈ z² / (4 h²).

A ±3% interval at 95% confidence needs about 1,068 observations. A ±1% interval needs about 9,604. The quadratic cost is why "just collect more data" is often the wrong answer and why a better estimator or a paired design is worth more than another month of traffic.

## Simulation as a check

When the mathematics is hard, simulate. Draw from the assumed distribution, compute the statistic, repeat 10,000 times, and look at the distribution of the statistic. This is the bootstrap's logic (Chapter 7), and it is also the fastest way to catch a wrong formula: if your analytic answer and your simulation disagree by more than simulation noise, one of them is wrong, and it is usually the analytic one.

The caveat: simulation checks the *consequences of your assumptions*, not the assumptions themselves. Simulating a normal model ten thousand times will not tell you that latency is not normal.

:::practice
Simulate 10,000 sample means of size 5, 30, and 200 from an exponential distribution (use a fixed seed). For each, compute the mean and variance of the simulated means and compare with σ²/n. At which n does the normal approximation look reasonable in a histogram?
:::

:::resources
WATCH | Large numbers and the central limit — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+large+numbers+central+limit | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I state independence and finite variance when I invoke the CLT.
- I know standard error is σ/√n, not σ.
- I quadruple sample size to halve the interval.
- I do not apply the CLT to maxima or percentiles.
- I check analytic results with a simulation when it matters.
:::
