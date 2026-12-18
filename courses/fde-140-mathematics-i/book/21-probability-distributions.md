# Random variables, expectation, and the distributions you meet

> Probability is how you reason when you cannot see every case. The tools are few — expectation, variance, independence, and a handful of distributions — and the reasoning they enable is the difference between "it seems fine" and "I can bound the risk".

## Random variables

A random variable maps outcomes to numbers. A coin flip to {0, 1}. A request to its latency in milliseconds. A user to whether they churn.

Two functions summarise almost everything: **expectation** (the long-run average) and **variance** (the typical squared spread).

```
E[X] = Σ x · P(X = x)            (discrete)
Var(X) = E[(X − E[X])²] = E[X²] − E[X]²
```

The second form is the one you compute with. The standard deviation is the square root, in the same units as X, which is why you report it.

## The three facts that do most of the work

**Linearity of expectation.** `E[X + Y] = E[X] + E[Y]`, always, whether or not X and Y are independent. This is the most useful fact in the subject. The expected number of comparisons in a randomised algorithm, the expected number of requests to N services, the expected cost of a retry loop — all are sums, and the sum is easy even when the distribution is not. Linearity is why you can compute the expected number of occupied slots in a hash table without knowing the joint distribution.

**Variance adds only when independent.** `Var(X + Y) = Var(X) + Var(Y)` if X and Y are independent; otherwise there is a covariance term. This is why correlated failures are so much worse than independent ones: ten independent services with 1% failure give roughly 10% chance of at least one failure, but ten perfectly correlated services give 1%. Independence is a strong assumption, and most "unlikely" compound failures happen because the parts were correlated.

**The tail is where trust lives.** Averages hide the experiences that generate complaints. A service with a 50 ms mean and a 3 s p99 is a service where one user in a hundred waits three seconds. Report the distribution, not the mean.

## The distributions worth knowing

| Distribution | Models | Parameters | Mean | Variance |
|---|---|---|---|---|
| Bernoulli | one yes/no | p | p | p(1−p) |
| Binomial | k successes in n trials | n, p | np | np(1−p) |
| Poisson | counts of rare events in time | λ | λ | λ |
| Geometric | trials until first success | p | 1/p | (1−p)/p² |
| Uniform | equal chance over a range | a, b | (a+b)/2 | (b−a)²/12 |
| Exponential | time between events | λ | 1/λ | 1/λ² |
| Normal | sums of many small effects | µ, σ | µ | σ² |

Three of these earn their place in engineering.

**Poisson** for counts: errors per hour, requests per second at a quiet endpoint, typos per thousand lines. If the mean is λ, the probability of exactly k is `e^(−λ) λ^k / k!`. The useful consequence: if events are Poisson with mean 3 per minute, seeing 9 is not a crisis, it is a 0.2% minute. Knowing the distribution stops you paging on noise.

**Exponential** for waiting times, and it has the memoryless property: the chance of waiting another minute does not depend on how long you have waited. That is why "it has been up for an hour, so it is due to fail" is a fallacy when failures are exponential. It also makes retry analysis simple: with rate λ, the chance a request completes within t is `1 − e^(−λt)`.

**Normal** as the limit of sums, by the central limit theorem. It is the wrong model for latency (which is skewed and heavy-tailed) and the right model for the average of many independent measurements. Confusing those two is a classic error: the mean of 100 samples is approximately normal even when each sample is not.

## Independence, conditional probability, and Bayes

```
P(A | B) = P(A ∩ B) / P(B)
P(A | B) = P(B | A) P(A) / P(B)
```

The second line is Bayes' theorem. Its engineering use is updating a belief with evidence, and its most important application is understanding **base rates**.

A test for a rare condition is 99% sensitive and 99% specific. The condition affects 1 in 10,000 people. A patient tests positive. What is the chance they have it?

```
P(disease | positive)
  = 0.99 × 0.0001 / (0.99 × 0.0001 + 0.01 × 0.9999)
  ≈ 0.0098
```

About 1%. The false positives from the 9,999 healthy people swamp the true positives from the one sick person. Every alerting system, fraud detector and content classifier has this shape, and the fix is not a better model alone; it is a better prior, or a second independent test.

This is why "the model has 99% accuracy" is meaningless without the base rate. A classifier that always says "no" is 99.99% accurate on a 1-in-10,000 problem and worthless.

## Sampling, and the mistakes that look like results

**The law of large numbers** says the sample mean converges to the true mean. It does not say it converges quickly, and it does not say small samples are representative.

**The central limit theorem** says the distribution of the sample mean approaches normal with standard error `σ/√n`, regardless of the underlying distribution (given finite variance). The `√n` is the practical fact: to halve the uncertainty, quadruple the sample.

**Survivorship bias** is measuring only what survived. The services you can query are the ones that are up; the slowest users are the ones who left and cannot be surveyed. Every analytics dashboard is a survivorship-bias machine unless you designed it not to be.

**Simpson's paradox** is a trend that reverses when you aggregate. A feature improves conversion in every segment but lowers it overall, because it is used more in low-converting segments. Always segment before concluding.

**Regression to the mean** is the reason the worst-performing team improves after any intervention. If you select on an extreme measurement, the next measurement is closer to average with or without your change.

## Simulation as the practical tool

When the maths is hard, simulate. A Monte Carlo estimate is ten lines and often the most honest answer available.

```python
import random

def simulate(n=100_000, failure_rate=0.01, replicas=3):
    """Probability at least one of `replicas` is up, when failures are independent."""
    down_all = 0
    for _ in range(n):
        if all(random.random() < failure_rate for _ in range(replicas)):
            down_all += 1
    return 1 - down_all / n
```

That one gives 1 − 0.01³ = 0.999999. Change `independent` to a shared failure probability and the answer collapses, which is the lesson. Simulation lets you vary the assumption and see the sensitivity, which a closed form rarely does.

## What to carry forward

Four habits. State the model and its independence assumptions. Use linearity when you can, because it is always true. Report tails, not means. And when a probability feels surprising, check the base rate before doubting the arithmetic.

:::practice "Make probability concrete"
1. Compute the probability of at least one failure in 10 independent services each with 1% failure. Then with a shared 1% chance of all failing. Compare.
2. Fit a Poisson to 30 days of a count you can observe (emails per hour, commits per day). Check whether the variance is close to the mean.
3. Run the Bayes example with a prevalence of 1 in 100 instead of 1 in 10,000. Explain the change.
4. Simulate a retry loop: each attempt succeeds with p = 0.6, max 3 attempts. Estimate the success rate and compare with 1 − 0.4³.
5. Generate 10,000 samples from an exponential distribution; compute the mean and the 99th percentile. Explain why they differ.
6. Take a metric you report as an average. Compute its p50, p95 and p99 instead. Write one sentence about what changed in your understanding.
:::

:::resources
WATCH | Random variables, expectation, and the distributions you meet — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+random+variables+expectation+distributions+meet | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I use linearity of expectation without needing independence.
- I check the base rate before believing a positive result.
- I report distributions and tails, and I state my independence assumptions.
:::
