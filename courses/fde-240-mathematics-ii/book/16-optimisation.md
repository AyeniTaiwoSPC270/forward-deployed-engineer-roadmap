# Optimisation: finding the best you can afford

> Every tuning problem is an optimisation problem, and most of them are solved badly: a grid search over three knobs, run once, with the best point chosen from noise. This chapter is the difference between tuning and guessing.

## The shape of the problem

You have a function f(x) you want to minimise, where x is a set of choices — batch size, timeout, replica count, cache size, retry limit. You usually cannot write down f; you can only evaluate it, expensively and noisily.

Three properties determine the method.

**Is f convex?** If yes, a local search finds the global optimum. If not, you need restarts or a global method.

**Is x continuous or discrete?** Continuous knobs allow gradients and interpolation; discrete choices (which database, which region) do not.

**Is f noisy?** A single measurement of latency varies by 20%. Optimising noise finds the luckiest configuration, not the best one.

## Grid search, and why it fails

A grid over k parameters with m values each costs mᵏ evaluations. Three knobs with ten values is a thousand runs. And the grid wastes most of them: in a smooth function, most points tell you what their neighbours already told you.

Grid search is defensible when k ≤ 2, the ranges are small, and the evaluations are cheap. Otherwise it is the most expensive way to be thorough.

## Random search, which is better than it looks

Sample points uniformly at random instead of on a grid. For the same budget, random search finds a better optimum in most real problems, because only a few dimensions matter and the grid wastes resolution on the irrelevant ones.

```python
import random

def random_search(f, bounds, n=50, seed=0):
    rng = random.Random(seed)
    best = None
    for _ in range(n):
        x = {k: rng.uniform(lo, hi) for k, (lo, hi) in bounds.items()}
        score = f(x)
        if best is None or score < best[0]:
            best = (score, x)
    return best
```

Fifty random samples beat a 3×3×3 grid on a typical five-knob problem, and they are trivial to parallelise. This is the first thing to try, not the last.

## Bayesian optimisation, in plain terms

When each evaluation is expensive — a full benchmark, a training run, a load test — you want to use the results to decide where to look next.

Bayesian optimisation fits a cheap surrogate model (usually a Gaussian process) to the points you have, with an uncertainty estimate, and then picks the next point by trading off:

- **Exploitation**: where the surrogate predicts a good value.
- **Exploration**: where the uncertainty is high, because the true value might be even better.

The trade-off is formalised by an acquisition function; expected improvement is the common one. The practical effect is that you find a good region in tens of evaluations instead of hundreds.

The costs: it is sequential (hard to parallelise naively), it assumes a smooth-ish function, and with more than about twenty dimensions the surrogate becomes unreliable. For hyperparameter tuning of a model, tools like Optuna implement it well; do not write your own.

## Gradient descent, when you have a slope

If x is continuous and f is differentiable, follow the negative gradient:

```
x ← x − η ∇f(x)
```

Three practical variants.

**Batch** uses all data per step: accurate, slow.

**Stochastic (SGD)** uses one sample: noisy but fast, and the noise can help escape shallow minima.

**Mini-batch** uses 32–1,024 samples: the default, because it balances vectorisation and noise.

Learning rate schedules matter more than the optimiser choice in most cases: start larger, decay. Momentum accumulates past gradients to push through flat regions; Adam adapts per-parameter rates and is a reasonable default for neural work.

For engineering knobs, gradients are rarely available, so this section matters mainly for model training and for understanding why "just increase the learning rate" breaks.

## Discrete and combinatorial choices

Some choices are not numbers: which of five caching strategies, which region, which queue. Three approaches.

**Exhaustive** when the space is small and you can afford it. Ten configurations × one benchmark run is a Tuesday.

**Greedy with restarts**: fix the best value for each knob in turn, repeat from several random starts. Cheap, and surprisingly effective when knobs interact weakly.

**Simulated annealing or a genetic algorithm** when the landscape is rugged and evaluations are cheap. These are the last resort, not the first: they are hard to debug and easy to misconfigure.

## Optimising under constraints

Real problems have limits: cost, latency budget, memory, an SLA. Two techniques cover most cases.

**Penalty functions.** Add a term that grows as you violate the constraint: `score = f(x) + λ · max(0, g(x))`. Simple, and the choice of λ is a knob of its own.

**Constrained search.** Restrict the domain: only consider configurations that meet the budget. Usually clearer, because the constraint is enforced rather than priced.

For a multi-objective problem — minimise latency and cost — do not collapse them into one number and pretend the weights are obvious. Plot the Pareto frontier: the set of configurations where you cannot improve one objective without worsening the other. Then let the person who owns the trade-off choose a point on it.

## Noise, and how to not optimise it

If a single evaluation has high variance, the best-looking configuration may be the luckiest. Three defences.

**Repeat and average.** Five runs per configuration, report the mean and the standard deviation.

**Compare with common random numbers.** Same seeds, same data, same traffic pattern across configurations, so the comparison is paired.

**Hold out a validation set.** Choose the best on one sample, confirm on a fresh one. If the winner does not reproduce, the differences were noise.

A useful rule: only prefer a configuration if the difference exceeds about two standard errors of the measurement. Otherwise you have found a coin flip with a preference.

## A worked tuning loop

Latency for an API with three knobs: worker count (1–32), connection pool size (1–50), query timeout (50–2,000 ms). Each evaluation is a two-minute load test with 5% noise.

1. Ten random configurations, five runs each. Record mean and SD.
2. Identify the knob with the largest effect (probably workers). Fix the others at their median and scan workers coarsely.
3. Around the best region, run a finer scan of the interacting pair (workers × pool).
4. Pick the best configuration whose improvement exceeds two SDs.
5. Validate on a fresh run with a different seed.
6. Write down the range of configurations that are statistically indistinguishable, and choose the one with the most headroom.

Step 6 is the professional move. The optimum is rarely a point; it is a plateau, and the right choice is usually the middle of the plateau — robust to the next change in traffic.

:::practice "Tune three knobs without fooling yourself"
1. Write a function with three knobs and a noisy score. Run a 3×3×3 grid and note the cost.
2. Run 27 random configurations for the same budget. Compare the best scores.
3. Repeat each of the top five configurations five times. Compute the standard deviation and decide whether the differences are real.
4. Implement a greedy coordinate search with three random restarts. Compare with random search.
5. Add a constraint (score must be under a budget) and implement it as a penalty, then as a restricted domain. Compare.
6. Plot the trade-off between two objectives and identify the Pareto frontier.
:::

:::resources
WATCH | Optimisation: finding the best you can afford — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+optimisation+finding+best+can+afford | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I start with random search, not a grid, unless the space is tiny.
- I repeat noisy evaluations and only trust differences larger than the noise.
- I report a plateau and choose its robust middle, not a lucky point.
:::
