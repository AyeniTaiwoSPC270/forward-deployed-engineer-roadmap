# Four distributions that do the work

> You will use four distributions for most of your career. Learn their assumptions, because that is where the errors are.

## Bernoulli: one trial

X ~ Bernoulli(p) is 1 with probability p, 0 with probability 1 − p.

- E[X] = p
- Var(X) = p(1 − p)

Every binary outcome — a request succeeds, a user converts, a test catches a bug — is Bernoulli. Its variance is largest at p = 0.5 and vanishes at the extremes, which is why a 99.9%-success service has little variance per request and a 50/50 experiment has a lot.

## Binomial: k successes in n trials

X ~ Binomial(n, p) counts successes in n independent Bernoulli trials:

P(X = k) = C(n, k) p^k (1 − p)^{n−k}.

- E[X] = np
- Var(X) = np(1 − p)

The independence assumption is the one that fails in practice. Requests to the same service are correlated during an outage; users in the same team convert together. When independence fails, the binomial understates the variance, sometimes dramatically.

For large n, the binomial is approximately normal with μ = np and σ² = np(1 − p), provided np and n(1 − p) are both comfortably above about 10.

## Poisson: counts in a window

X ~ Poisson(λ) counts events in a fixed interval when events occur independently at a constant rate:

P(X = k) = e^{−λ} λ^k / k!.

- E[X] = λ
- Var(X) = λ

Mean equals variance — a property you can test against data. If the observed variance is much larger than the mean, the process is over-dispersed: events cluster, the rate is not constant, or the window is not independent. That is a modelling signal, not a rounding error.

Poisson is the default for arrivals: requests per second, errors per hour, tickets per day. It assumes a constant rate, which is almost never exactly true (traffic has a daily shape), so it is used for short windows where the rate is roughly stable.

:::box note "Poisson and the birthday approximation"

For rare events, P(at least one) ≈ 1 − e^{−λ} with λ = expected count. With 10,000 ids in a 36⁶ space, λ ≈ 10,000² / (2 × 36⁶) ≈ 0.00206, so the collision probability is about 0.2%. This approximation is the Poisson limit of the binomial, and it is accurate when λ is small.

:::

## Normal: the shape of sums

X ~ Normal(μ, σ²) has density

f(x) = (1 / (σ√(2π))) exp(−(x − μ)² / (2σ²)).

- E[X] = μ
- Var(X) = σ²

The standard normal Z = (X − μ)/σ has μ = 0, σ = 1. The empirical rule: about 68% within 1σ, 95% within 2σ, 99.7% within 3σ.

| z | P(Z ≤ z) |
|---|---|
| −1.96 | 0.025 |
| −1.645 | 0.05 |
| 0 | 0.5 |
| 1.645 | 0.95 |
| 1.96 | 0.975 |

The normal appears wherever many small independent effects add: measurement error, the sum of many request latencies (approximately), the sampling distribution of a mean (Chapter 6). It is not a default for everything. Latency, income, and file sizes are skewed and heavy-tailed; fitting a normal to them produces confident nonsense in the tail.

## Choosing between them

Ask what you are counting:

- **One yes/no outcome** → Bernoulli.
- **Number of yeses in a fixed number of independent trials** → Binomial.
- **Number of events in a fixed window, rate constant** → Poisson.
- **A sum or average of many small effects, or a measurement with symmetric error** → Normal.

Ask what the data says:

- Mean ≈ variance for counts → Poisson is plausible.
- Variance ≫ mean → over-dispersion; consider a negative binomial or a mixture.
- Strong skew with a long right tail → log-normal or gamma, not normal.
- Bounded between 0 and 1 → beta, not normal.

## The tail is the product

In production, the mean is rarely the problem; the tail is. A latency distribution with a 99th percentile of 3 seconds and a mean of 120 ms will pass every average-based test and still generate support tickets. Normal approximations are worst exactly there, because they underestimate tail mass.

This is why the next chapters separate expectation from variance, and why "the average is fine" is not a measurement of quality.

:::practice
For one week, record the number of errors your project's test suite produces per run, and the number of runs. Compute the mean and variance. Is the variance close to the mean? If not, what would explain the clustering — a shared dependency, a time of day, a particular test?
:::

:::resources
WATCH | Four distributions that do the work — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+four+distributions+work | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can state the assumptions of each of the four distributions.
- I know mean and variance for each.
- I check whether counts are over-dispersed before using Poisson.
- I do not fit a normal to a heavy-tailed quantity without saying so.
- I look at the tail, not just the mean.
:::
