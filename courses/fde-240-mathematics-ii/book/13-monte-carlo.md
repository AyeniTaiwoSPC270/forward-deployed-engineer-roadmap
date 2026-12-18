# Simulation: when the maths is too hard, sample it

> A closed form is a luxury. For most real systems, the honest way to answer "what is the chance of this?" is to run it a hundred thousand times and count.

## Why simulate

Four situations where simulation beats analysis.

**The system has many interacting parts.** Queueing networks, retries with backoff, a cache with eviction, a scheduler with priorities. Each part is simple; the combination is not.

**The distribution is unknown or awkward.** Real latency is not normal; it is skewed and heavy-tailed. You can sample from the empirical distribution and stop pretending.

**The question is conditional and rare.** "Given that the primary fails, what is the chance the failover also fails within the promotion window?" Closed forms exist for pieces; the composition is where errors hide.

**You need a distribution, not a mean.** Simulation gives you the whole histogram, the p99 and the shape. That is usually the thing you actually needed.

## The basic loop

```python
import random

def simulate_once(rng):
    failures = 0
    for _ in range(10):
        if rng.random() < 0.05:
            failures += 1
    return failures >= 3

rng = random.Random(42)
n = 200_000
hits = sum(simulate_once(rng) for _ in range(n))
print(hits / n)
```

Three things make this trustworthy. **A seeded generator**, so the result is reproducible. **A large n**, so the Monte Carlo error is small. **An independent trial per sample**, so the samples are not correlated.

The standard error of an estimated probability p is `sqrt(p(1-p)/n)`. For p = 0.05 and n = 200,000, that is about 0.0005, so a 95% interval is roughly ±0.001. The rule of thumb: to halve the error, quadruple the runs. If you need four decimal places, you need millions of runs — and at that point, ask whether the answer matters to that precision.

## Simulating the right thing

The commonest failure is a simulation that models a convenient system rather than the real one. Four modelling traps.

**Independence assumed where it does not hold.** Three replicas with independent 1% failure give 0.0001% total failure. With a shared dependency, they fail together, and the real number is 1%. The simulation will happily produce the wrong answer with great precision.

**The wrong distribution.** Exponential waiting times are memoryless; real user behaviour is not. A Poisson arrival assumption produces a smooth queue; a real traffic spike produces a different incident. Sample from data where you have it.

**Averaged parameters.** Using the mean latency as a fixed value removes the variance that causes queues. Queueing is driven by variance, so this is not a simplification; it is a different problem.

**The missing constraint.** A simulation where every worker can take every job ignores the pool limit, the lock, the rate limiter. Add the constraints that bind.

A useful discipline: write the assumptions as comments at the top of the script, and vary each one to see how much the answer moves. If the answer is robust to an assumption, you can stop worrying about it. If it is not, that assumption is the finding.

## Variance reduction

When n is expensive, three techniques reduce the noise without changing the answer.

**Antithetic variates.** For each uniform u, also use 1 − u. The pair is negatively correlated, so the average has lower variance. Trivial to implement and often a 2× improvement.

**Common random numbers.** When comparing two designs, use the same random draws for both. The difference is estimated with much lower variance than either absolute value, because the shared noise cancels.

**Stratified sampling.** Split the input space into strata and sample within each, then weight. Especially effective for rare events, where plain sampling spends most of its runs on the boring middle.

```python
def antithetic(rng, n, f):
    total = 0.0
    for _ in range(n // 2):
        u = rng.random()
        total += f(u) + f(1 - u)
    return total / (2 * (n // 2))
```

## Simulating rare events

If the event has probability 10⁻⁶, plain Monte Carlo needs about 10⁸ runs to see it a hundred times. Three alternatives.

**Importance sampling.** Sample from a distribution that produces the event more often, then reweight by the likelihood ratio. Powerful, and easy to get wrong: the weights must be exact, or the answer is quietly biased.

**Rare-event simulation** with splitting: when a trajectory approaches the rare region, clone it and continue. Used for reliability and queue overflow.

**Analytical bounds first.** Often you do not need the exact probability; you need to know it is below a threshold. A bound from Markov or Chebyshev is cheap and conservative, and may answer the decision question.

The practical rule for engineering: if the event is rarer than one in ten thousand, simulation alone is not the tool. Either bound it, or simulate the mechanism that makes it possible.

## The bootstrap

The bootstrap is simulation's cousin: instead of simulating a system, resample your data to estimate the uncertainty of a statistic.

```python
def bootstrap_ci(xs, stat, n=10_000, alpha=0.05):
    rng = random.Random(0)
    est = []
    for _ in range(n):
        sample = [rng.choice(xs) for _ in xs]
        est.append(stat(sample))
    est.sort()
    lo = est[int(alpha / 2 * n)]
    hi = est[int((1 - alpha / 2) * n)]
    return lo, hi
```

This works for medians, ratios, p95s and any statistic you can compute, which is exactly where textbook formulas run out. It assumes the sample is representative, and it struggles with extreme tails and small n. For an FDE reporting p95 latency with 500 samples, it is the right tool and it takes ten lines.

## Reporting a simulation

A simulation result without its assumptions and its error is a number with no meaning. Report:

- **The model**, in three sentences: what is random, what is fixed, what is assumed independent.
- **n and the standard error**, or a confidence interval.
- **The sensitivity**: which assumption, if changed, moves the answer most.
- **The seed and the code**, so it can be reproduced.

That turns "about 3%" into "2.8% ± 0.2% under independent failures; 11% if the replicas share a dependency, which is the assumption to check". The second sentence is engineering; the first is a guess with decimals.

:::practice "Simulate a system you run"
1. Simulate a service with 3 replicas, independent 1% failure, and compute the chance all are down. Verify against 0.01³.
2. Repeat with a shared dependency failing 1% of the time. Compare the answers and explain the gap.
3. Simulate a queue: Poisson arrivals at 8/s, exponential service at 10/s. Report mean and p95 wait. Compare with the M/M/1 formula.
4. Add a retry storm: each failed request retries twice immediately. Observe what happens to the effective arrival rate.
5. Bootstrap the 95% interval for the median of 500 latency samples you generated. Compare with the normal approximation.
6. Write the model, assumptions and sensitivity in six lines, as you would in a design document.
:::

:::resources
WATCH | Simulation: when the maths is too hard, sample it — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+simulation+maths+too+hard+sample | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I simulate with a seed, an n large enough for the decision, and a stated error.
- I state the independence assumptions explicitly and test their sensitivity.
- I use bootstrap intervals for statistics that have no clean formula.
:::
