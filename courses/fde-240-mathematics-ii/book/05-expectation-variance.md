# Expectation and variance

> The mean tells you where the mass is. The variance tells you whether to trust the mean.

## Expectation

For a discrete variable, E[X] = Σ x p(x); for a continuous one, E[X] = ∫ x f(x) dx. It is the probability-weighted average, and it need not be a value the variable can take — the expected number of children is 1.9, and no family has 1.9 children.

The property that makes expectation usable is **linearity**:

E[aX + b] = aE[X] + b
E[X + Y] = E[X] + E[Y]

The second holds whether or not X and Y are independent. This is why the indicator trick works, and why "expected total" is usually easy even when the distribution of the total is hard.

Expectation of a function is not the function of the expectation: E[X²] ≠ (E[X])², and E[1/X] ≠ 1/E[X]. The gap is Jensen's inequality, and in engineering it shows up as "the average of the ratios is not the ratio of the averages" — a trap in latency and throughput calculations.

## Variance

Var(X) = E[(X − μ)²] = E[X²] − (E[X])².

The second form is the one you compute with. The standard deviation is σ = √Var(X), in the same units as X, which is why it is what you report.

Rules:

- Var(aX + b) = a² Var(X). Shifting does not change spread; scaling does, quadratically.
- Var(X + Y) = Var(X) + Var(Y) + 2Cov(X, Y).
- If X and Y are independent, the covariance term is zero.

The last rule is why independent components reduce variance when averaged, and why correlated ones do not.

## Covariance and correlation

Cov(X, Y) = E[(X − μ_X)(Y − μ_Y)] = E[XY] − E[X]E[Y].

Correlation standardises it:

ρ = Cov(X, Y) / (σ_X σ_Y), in [−1, 1].

Correlation measures linear association only. A perfect quadratic relationship can have ρ = 0. Anscombe's quartet makes the point with four datasets that share means, variances, and correlation but look completely different.

:::box warn "Correlation is not causation, and also not prediction"

A correlation of 0.9 between two metrics does not mean one causes the other, and does not mean you can predict one from the other precisely — it means the linear fit explains 81% of the variance (ρ² = 0.81). The remaining 19% is where the incidents are.

:::

## Variance of a sum, carefully

For n observations with common variance σ² and pairwise correlation ρ:

Var(mean) = σ²/n + (1 − 1/n) ρ σ².

When ρ = 0 this collapses to σ²/n, the familiar standard error. When ρ = 1 it is σ²: averaging does nothing. Real systems sit between: requests to one service are correlated during an incident, so the effective sample size is much smaller than the request count. This formula is the reason "we have a million data points" is not an argument when the points arrive in a handful of correlated bursts.

## The mean can hide everything

Two services with the same mean latency can have wildly different tails. A mean of 100 ms with a 99th percentile of 120 ms is healthy; a mean of 100 ms with a 99th percentile of 4 s is an outage that averages out.

Report at least:

- the mean (or median, for skewed data),
- a spread (standard deviation or IQR),
- a tail quantile (p95 or p99),
- the count, because all of the above are noisy at small n.

A dashboard with only the mean is a dashboard that will be believed during an incident and be wrong.

## Expectation in decision-making

Expected value is the right criterion when the outcomes are repeatable and the stakes are small relative to your capacity to absorb them. It is the wrong criterion for a single catastrophic outcome: a 1% chance of losing the client's database has an expected cost that looks small and a realised cost that ends the engagement.

For one-off, high-stakes decisions, look at the distribution, not just its mean — and ask what the worst plausible outcome costs.

:::practice
Take two sequences of 20 numbers with the same mean but very different spreads (invent them). Compute mean, variance, and p95 by hand for one, then in Python for both. Which would you rather have as a latency series, and why does the mean not answer that?
:::

:::resources
WATCH | Expectation and variance — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+expectation+variance | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I use linearity without assuming independence.
- I compute variance with E[X²] − (E[X])².
- I know correlation is linear and ρ² is explained variance.
- I report a tail quantile, not only a mean.
- I know averaging does not help when observations are correlated.
:::
