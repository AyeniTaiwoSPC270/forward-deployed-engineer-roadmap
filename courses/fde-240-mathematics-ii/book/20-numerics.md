# Computing with numbers that are not exact

> The mathematics in the previous chapters assumes real numbers. Your machine has 64-bit approximations, and the gap is where results become "close enough", "unstable", or "confidently wrong".

## The machine model

A double has 53 bits of significand, about 15–17 decimal digits. Operations round to the nearest representable value, and the relative error per operation is about 2⁻⁵³ ≈ 1.1 × 10⁻¹⁶.

That sounds negligible, and it is, per operation. The problem is accumulation and cancellation.

- **Accumulation**: summing a million values adds a million rounding errors; the worst case grows linearly, the typical case as the square root.
- **Cancellation**: subtracting nearly equal numbers destroys relative precision, because the leading digits agree and vanish.
- **Amplification**: an ill-conditioned problem multiplies input error by a large factor.

The three together explain almost every numerical surprise.

## Measuring the error

Two kinds, and they answer different questions.

**Absolute error** `|x̂ − x|` is in the units of the answer. Useful when the scale is meaningful.

**Relative error** `|x̂ − x| / |x|` is dimensionless. Useful when comparing across scales, and it is the one to report when x is not near zero.

```python
def rel_err(approx, exact):
    return abs(approx - exact) / abs(exact) if exact else abs(approx - exact)
```

A computation whose relative error is 10⁻¹² is excellent; 10⁻³ is suspicious; 10⁰ means the answer is noise.

## Stability, in three examples

**Variance.** The textbook formula `E[X²] − E[X]²` subtracts two large nearly-equal numbers when the mean is large relative to the spread. For incomes around 50,000 with a spread of 100, the cancellation can lose most of the precision. The two-pass formula — compute the mean, then the average squared deviation — is stable.

```python
def variance_stable(xs):
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
```

**Quadratic roots.** The formula `(−b ± √(b² − 4ac)) / 2a` loses precision in one root when b² ≫ 4ac, because the numerator subtracts nearly equal numbers. The stable version computes the well-conditioned root directly and obtains the other from `c / (a · root)`.

**Series summation.** Adding terms from largest to smallest is better than the reverse, and Kahan summation compensates for the lost low bits. `math.fsum` implements it.

## Conditioning, and the condition number

The condition number of a problem measures how much the relative error in the input is amplified in the output. For a linear system `Ax = b`, it is `κ(A) = ‖A‖ · ‖A⁻¹‖`.

```python
import numpy as np
A = np.array([[1.0, 1.0], [1.0, 1.0001]])
print(np.linalg.cond(A))   # ~4e4
```

A condition number of 10ᵏ means you lose about k digits. At 10¹⁶ with double precision, the answer is meaningless. This is a property of the problem, not the algorithm: no solver can recover information the problem does not contain.

Practical consequences: standardise features before regression, regularise when predictors are collinear, and check the condition number before trusting a solution to a system you did not construct.

## Iterative methods and convergence

Many numerical answers come from iteration: root finding, optimisation, solving large systems. Three questions decide whether the iteration is usable.

**Does it converge?** For fixed-point iteration `x ← g(x)`, convergence near a fixed point requires `|g'(x)| < 1`. For gradient descent, the learning rate must be below about `2/L`, where L is the largest curvature.

**How fast?** Linear convergence gains a constant factor per step; quadratic convergence doubles the correct digits. Newton's method is quadratic near a root and can diverge elsewhere.

**When do you stop?** A tolerance on the step size, the residual, or both, plus a maximum iteration count. An iteration without a maximum is a hang waiting for a bad input.

```python
def newton(f, df, x0, tol=1e-10, max_iter=50):
    x = x0
    for _ in range(max_iter):
        fx = f(x)
        if abs(fx) < tol:
            return x
        d = df(x)
        if d == 0:
            raise ValueError("zero derivative")
        x -= fx / d
    raise RuntimeError("did not converge")
```

The explicit failures are the point. Silent non-convergence produces a plausible wrong number, which is worse than an exception.

## Randomness, reproducibility, and seeds

A random number generator is a deterministic algorithm producing a sequence that passes statistical tests. Three consequences.

**The seed determines the sequence.** Record it with any result you report. A simulation without a seed is not reproducible, and an irreproducible result is not evidence.

**Different libraries produce different sequences** for the same seed. Reproducibility across machines requires the same library and version, or a fixed set of recorded draws.

**Correlation between streams** is a real hazard when running parallel simulations. Use independent streams from a generator designed for it (`numpy.random.SeedSequence`), not `seed + worker_id`.

## Choosing a numeric approach

Four questions, in order.

1. **What precision does the decision need?** Money: integer cents. Physical simulation: double. A dashboard percentage: one decimal place, and the last digit is noise.
2. **Is the problem well-conditioned?** If not, change the formulation before choosing an algorithm.
3. **Is there a library?** Use it. Numerical code is where subtle bugs live longest.
4. **Can you verify?** Compare with an exact case, a different method, or a known invariant. A result you cannot check is a hypothesis.

## What to tell the reader

When you report a numerical result, include the precision and the method: "median latency 182 ms (n = 4,200, bootstrap 95% CI 176–190)" or "coefficient 0.42 ± 0.03, standardised predictors". That is what makes the number reviewable, and reviewable numbers are the only ones that survive contact with a decision.

:::practice "Break and repair"
1. Compute the variance of 100,000 values around 10⁶ with both formulas. Compare the relative error.
2. Solve a nearly singular 2×2 system; perturb b by 1e-6 and measure the change in x. Compute the condition number and check the prediction.
3. Sum a million terms of 1e-6 in random order and in sorted order. Compare with `fsum`.
4. Implement Newton for √2 and count iterations to 1e-12. Then start at a bad point and observe divergence or cycling.
5. Run the same simulation with two seeds and with the same seed twice. Explain the difference in conclusions.
6. Report a statistic from your own data with n, interval and method in one sentence.
:::

:::resources
WATCH | Computing with numbers that are not exact — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+computing+numbers+exact | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I report relative error or an interval, not a bare decimal.
- I check conditioning before trusting a solve, and I use stable formulas for variance and roots.
- Every iteration has a maximum and fails loudly rather than silently.
:::
