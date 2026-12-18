# Lab 1 — Probability rules

**4 hours · 25 hidden tests · pass 70**

## Goal

Build `prob.py`, a small module that computes the probability rules from Chapter 1–2 and refuses impossible inputs. You will use it to check hand calculations for the rest of the course.

## Required interface

A module imported by the hidden tests.

```python
def complement(p) -> float
def union(p_a, p_b, p_both) -> float
def conditional(p_both, p_b) -> float
def bayes(prior, sensitivity, false_positive) -> float
def at_least_one(p, n) -> float
def combinations(n, k) -> int
def expected_value(values, probs) -> float
```

All probabilities are floats in [0, 1]. Booleans are not numbers here: `True` raises `ValueError`.

### Rules

- `complement(p)` = 1 − p.
- `union(a, b, both)` = a + b − both. Raise `ValueError` when `both > min(a, b)` (beyond 1e-12 tolerance).
- `conditional(p_both, p_b)` = p_both / p_b. Raise when `p_b == 0`, or when `p_both > p_b`.
- `bayes(prior, sens, fp)` = `sens·prior / (sens·prior + fp·(1 − prior))`. Raise when the evidence is 0.
- `at_least_one(p, n)` = 1 − (1 − p)ⁿ, for integer n ≥ 0; n = 0 gives 0.
- `combinations(n, k)` = n! / (k!(n−k)!), integers, 0 ≤ k ≤ n.
- `expected_value(values, probs)` = Σ vᵢpᵢ; equal lengths, non-empty, probabilities summing to 1 within 1e-9.

Any non-numeric value, out-of-range probability, or bad integer raises `ValueError` with a message naming the offending argument.

## What the hidden tests check

- Every formula against hand-computed values, including the medical-test Bayes result (≈ 0.09016).
- Edge cases: p = 0, p = 1, n = 0, k = 0, k = n.
- Rejected inputs: out-of-range probabilities, booleans, negative n, mismatch, probabilities not summing to 1.
- The impossibility checks in `union` and `conditional`.

:::terminal
$ python -c "import prob; print(prob.bayes(0.001, 0.99, 0.01))"
0.0901639344262295
$ python -m pytest tests/ -q
:::

:::checklist
- My hand calculation and the module agree on the medical test.
- I know why `union` needs the overlap.
- I raise errors rather than returning a wrong number.
- I can explain why `at_least_one` uses the complement.
:::
