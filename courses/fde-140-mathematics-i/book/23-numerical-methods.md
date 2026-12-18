# Floating point, stability, and when the maths breaks

> The real numbers are infinite and continuous. The numbers in your program are finite and discrete. Almost every "impossible" numerical bug is a consequence of that gap, and knowing where the gap bites saves days.

## What a float actually is

A 64-bit float is three fields: one sign bit, eleven exponent bits, fifty-two fraction bits. Its value is

```
(−1)^sign × 1.fraction × 2^(exponent − 1023)
```

Three consequences follow immediately.

**Only about 16 significant decimal digits exist.** `2**53 + 1` cannot be represented; the spacing between representable numbers near 10¹⁶ is 2. Any computation needing more precision than that silently loses the low digits.

**The spacing is relative, not absolute.** Near 1, the gap is about 2×10⁻¹⁶. Near 10¹², it is about 0.0001. So adding 0.0001 to a trillion is a no-op, which is why a counter of bytes accumulated in float drifts.

**There are special values.** `inf`, `-inf`, and `nan`. `nan` is not equal to itself, which is why `nan == nan` is false and why a single `nan` poisons every comparison it touches. Use `math.isnan`, and treat its appearance as a bug, not a value.

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> 0.1 + 0.2 == 0.3
False
>>> 1e16 + 1 == 1e16
True
```

The first is not a Python bug. 0.1 and 0.2 have no exact binary representation, so their sum is the nearest representable number to the true sum, which is not the nearest representable number to 0.3.

## Comparing floats correctly

Never compare for exact equality unless the value is exactly representable (integers up to 2⁵³, halves, quarters). Compare within a tolerance:

```python
import math
def close(a, b, rel=1e-9, abs_=1e-12):
    return math.isclose(a, b, rel_tol=rel, abs_tol=abs_)
```

`math.isclose` uses a relative tolerance by default, which is right for large numbers; the absolute tolerance is a floor for values near zero. For money, do not use floats at all: use integers of the smallest unit (cents), or `decimal.Decimal`. A payment system that stores 0.1 + 0.2 will eventually be off by a cent, and a cent at scale is a reconciliation project.

## Catastrophic cancellation

Subtracting two nearly equal numbers destroys precision, because the leading digits agree and cancel, leaving the noisy tail.

```
1.0000001 − 1.0000000 = 1.0000000000287557e-07
```

The true answer is 1e-7; the computed answer has errors in the seventh significant digit of the inputs amplified into the first digits of the result. This is why

```
sqrt(x + 1) − sqrt(x)
```

loses precision for large x, and why the stable form

```
1 / (sqrt(x + 1) + sqrt(x))
```

is used instead. The two are algebraically identical and numerically different by orders of magnitude.

Where this appears in practice: variance computed as `E[X²] − E[X]²` for large means (use a two-pass or Welford algorithm), finite differences with tiny h, and any subtraction of large nearly-equal measurements.

## Conditioning and stability

**Conditioning** is a property of the problem: how much the answer changes when the input changes slightly. **Stability** is a property of the algorithm: how much error it introduces.

A problem can be ill-conditioned and an algorithm stable; you still get a bad answer, and no algorithm can fix it. The classic example is solving a linear system with a nearly singular matrix: a tiny change in b produces an enormous change in x. The matrix's condition number quantifies it.

```python
import numpy as np
A = np.array([[1, 1], [1, 1.0001]])
print(np.linalg.cond(A))     # about 4e4
```

A condition number of 10⁴ means you lose about four digits of accuracy. At 10¹⁶, you have none left, and the solve returns noise with a confident face. This is why feature scaling, regularisation and avoiding redundant columns matter beyond aesthetics.

## Root finding and iteration

Two algorithms cover most needs.

**Bisection** requires a sign change on an interval, halves it each step, and is guaranteed to converge. Slow (one bit per iteration) and unbreakable.

```python
def bisect(f, lo, hi, tol=1e-9):
    assert f(lo) * f(hi) <= 0
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if f(mid) == 0:
            return mid
        if f(lo) * f(mid) < 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2
```

**Newton's method** uses the derivative and converges quadratically near a root, but can diverge or cycle. Use it when you have a good derivative and a good starting point; fall back to bisection when you do not. Production code often runs Newton with a bisection safety net.

The lesson generalises: a fast method with no guarantee plus a slow method with a guarantee, combined, is better than either alone.

## Summation order matters

Floating-point addition is not associative. `(a + b) + c` and `a + (b + c)` can differ.

```python
>>> (1e16 + -1e16) + 1
1.0
>>> 1e16 + (-1e16 + 1)
0.0
```

Adding many small values to a large running total loses the small ones. Summing in increasing order of magnitude is better; **Kahan summation** compensates for the lost low bits and is a few lines:

```python
def kahan(xs):
    total = 0.0
    c = 0.0
    for x in xs:
        y = x - c
        t = total + y
        c = (t - total) - y
        total = t
    return total
```

`math.fsum` does this in C. For statistics over millions of rows, use it or use numpy's pairwise summation, which is why `np.sum` is more accurate than a naive loop.

## Randomness, which is also numerical

`random.random()` returns a float in [0, 1) with 53 bits of precision. Three rules.

**Seed for reproducibility**, and store the seed with the results. An experiment you cannot reproduce is an anecdote.

**Use the right generator for the job.** `random` is fine for simulations and sampling. `secrets` is for tokens and passwords; it draws from the OS and is not predictable. Never use `random` for anything security-relevant.

**Know that uniform does not mean unbiased sampling.** `random.sample(population, k)` without replacement; `random.choices` with replacement and optional weights. Choosing the wrong one gives a subtly wrong simulation that looks fine.

For anything with a distribution, use the library:

```python
import random
random.gauss(mu=0, sigma=1)
random.expovariate(lambd=0.5)
```

Implementing an inverse-CDF sampler is a good exercise and a bad idea in production.

## The practical checklist

1. **Money in integers or Decimal.** Never float.
2. **Compare with `isclose`,** never `==`.
3. **Check for `nan` and `inf`** at the boundaries where division and parsing happen.
4. **Avoid subtracting nearly equal values**; rearrange algebraically when you can.
5. **Scale your inputs** before solving, optimising or regressing.
6. **Sum large collections with `fsum` or numpy,** not a loop.
7. **Seed and record** every random experiment.
8. **Check the condition number** before trusting a linear solve.

None of this requires numerical analysis. It requires knowing that the gap between real numbers and floats is real, and where it opens.

:::practice "Break the arithmetic, then fix it"
1. Show that `0.1 + 0.2 != 0.3`, and that `1e16 + 1 == 1e16`. Explain each in one sentence.
2. Compute variance for 10 million values around 10⁹ with the `E[X²] − E[X]²` formula and with a two-pass formula. Compare the errors.
3. Compute `sqrt(x+1) − sqrt(x)` for x = 10¹², then the stable form. Compare.
4. Implement bisection and Newton for `f(x) = x² − 2`. Compare iteration counts and note where Newton fails with a bad start.
5. Sum a million values of 0.1 with a loop, `math.fsum` and numpy. Compare the three results.
6. Build a 3×3 nearly singular matrix, compute its condition number, and solve with a perturbed `b`. Measure how much the answer moves.
:::

:::resources
WATCH | Floating point, stability, and when the maths breaks — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+floating+point+stability+maths+breaks | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I never store money in a float and never compare floats with `==`.
- I know cancellation, conditioning and summation order, and I can name a fix for each.
- I seed every random experiment and check for `nan` at the boundaries.
:::
