# Lab 2 — Distributions

**4 hours · 25 hidden tests · pass 70**

## Goal

Implement `dist.py`: the binomial, Poisson, and normal distributions, plus a dispersion check that tells you when a Poisson model is the wrong choice. This is the module behind every capacity and error-rate estimate in later courses.

## Required interface

```python
def binomial_pmf(n, k, p) -> float
def binomial_mean(n, p) -> float
def binomial_variance(n, p) -> float
def poisson_pmf(k, lam) -> float
def normal_pdf(x, mu=0.0, sigma=1.0) -> float
def normal_cdf(x, mu=0.0, sigma=1.0) -> float
def z_score(x, mu, sigma) -> float
def dispersion_ratio(counts) -> float
def is_overdispersed(counts, threshold=1.5) -> bool
```

### Rules

- `binomial_pmf(n, k, p)` = C(n,k)·pᵏ·(1−p)ⁿ⁻ᵏ. `n` and `k` integers with n ≥ 0 and 0 ≤ k ≤ n; `p` in [0, 1].
- `binomial_mean` = np; `binomial_variance` = np(1−p).
- `poisson_pmf(k, lam)` = e^(−λ)λᵏ/k!. `k` integer ≥ 0; λ > 0.
- `normal_pdf` is the density, `normal_cdf` uses `math.erf`. σ must be > 0.
- `z_score` = (x − μ)/σ.
- `dispersion_ratio` = sample variance / mean, for at least two counts with a positive mean.
- `is_overdispersed` returns the ratio greater than `threshold`.

Booleans are rejected wherever a number is expected. Every bad argument raises `ValueError` naming the argument.

## What the hidden tests check

- PMF values at k = 0, k = n, and the middle; the binomial sums to 1 over k.
- Poisson pmf against hand values, and that λ is both mean and variance.
- Normal pdf symmetry, the peak value, cdf at μ = 0.5, and the 68/95 z-scores.
- Rejections: p out of range, k > n, λ ≤ 0, σ ≤ 0, threshold ≤ 0, one count only.
- Dispersion: a tight Poisson-like sample is not overdispersed; a bursty one is.

:::terminal
$ python -c "import dist; print(round(dist.binomial_pmf(10, 3, 0.2), 6))"
0.201327
$ python -c "import dist; print(round(dist.poisson_pmf(2, 3), 6))"
0.224042
:::

:::checklist
- I can state the mean and variance of each distribution without looking.
- I know why variance/mean diagnoses overdispersion.
- I reject invalid parameters instead of returning `nan`.
- I can compute a z-score by hand and with the module.
:::
