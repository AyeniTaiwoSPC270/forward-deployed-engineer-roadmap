# Lab 3 — Estimation and intervals

**4 hours · 24 hidden tests · pass 70**

## Goal

Implement `estimate.py`: point estimates, normal-theory confidence intervals for a mean, Wilson intervals for a proportion, and a seeded bootstrap. This is the lab that stops you from reporting a single number as if it were the truth.

## Required interface

```python
def mean(xs) -> float
def sample_variance(xs) -> float
def standard_error(xs) -> float
def ci_mean(xs, conf=0.95) -> tuple[float, float]
def wilson_interval(successes, n, conf=0.95) -> tuple[float, float]
def bootstrap_ci(xs, statistic, conf=0.95, seed=0, resamples=2000) -> tuple[float, float]
```

### Rules

- `mean` is the arithmetic mean of a non-empty numeric sequence.
- `sample_variance` divides by n − 1 and needs at least two values.
- `standard_error` = √(sample variance / n).
- `ci_mean` returns `(x̄ − z·SE, x̄ + z·SE)` with z from `statistics.NormalDist().inv_cdf(0.5 + conf/2)`.
- `wilson_interval` uses the Wilson score formula, clamps to [0, 1], and returns exactly 0 or 1 at the boundaries. `n > 0` and `0 ≤ successes ≤ n`.
- `bootstrap_ci` resamples with replacement using `random.Random(seed)`, applies `statistic` to each resample, sorts the results, and returns the percentile interval. Requires `resamples ≥ 100`, a callable statistic, and an integer seed.

Probability bounds must satisfy 0 < conf < 1. Booleans are not numbers. All invalid input raises `ValueError` with a message naming the argument.

## What the hidden tests check

- Hand values for mean, variance, and standard error on `[1, 2, 3, 4, 5]`.
- The 95% interval is symmetric about the mean and equals 3 ± 1.95996·√0.5.
- Intervals narrow as n grows and widen as confidence rises.
- Wilson: 0/1000 has lower bound 0 and an upper bound between 0.003 and 0.004; 1000/1000 mirrors it; 50/100 is centred on 0.5.
- The bootstrap is reproducible for the same seed, contains the sample mean, and works with a custom statistic.
- Rejected inputs, including `conf = 1.0`, `resamples = 10`, and a non-callable statistic.

:::terminal
$ python -c "import estimate as e; print(e.ci_mean([1,2,3,4,5]))"
(1.6140981099910853, 4.385901890008915)
$ python -c "import estimate as e; print(e.wilson_interval(0, 1000))"
(0.0, 0.0038268750400922425)
:::

:::checklist
- I can say what 95% confidence actually means and what it does not mean.
- I know why the Wilson interval exists instead of the textbook p̂ ± z√(p̂(1−p̂)/n).
- My bootstrap repeats exactly with the same seed.
- I never report a mean without its interval.
:::
