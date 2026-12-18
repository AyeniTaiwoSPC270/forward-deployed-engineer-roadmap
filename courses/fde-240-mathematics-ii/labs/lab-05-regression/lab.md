# Lab 5 — Regression from first principles

**6 hours · 25 hidden tests · pass 70**

## Goal

Implement `regress.py`: least-squares line fitting, prediction, residuals, R², multiple regression via the normal equations with Gaussian elimination, and gradient descent. This is the last lab of the course and the bridge to machine learning.

## Required interface

```python
def fit_line(xs, ys) -> dict   # {"slope": float, "intercept": float}
def predict(model, x) -> float
def residuals(xs, ys, model) -> list[float]
def r_squared(xs, ys, model) -> float
def fit_normal_equations(x_rows, y) -> list[float]
def gradient_descent(x_rows, y, learning_rate=0.01, epochs=2000) -> list[float]
```

### Rules

- `fit_line` uses the least-squares formulas; it needs at least two points and non-constant x.
- `predict` returns intercept + slope·x.
- `residuals` returns y − prediction for each point; their sum is ~0 for a fitted line.
- `r_squared` = 1 − SSE/SST; a constant y raises `ValueError`.
- `fit_normal_equations` solves `(XᵀX)β = Xᵀy` by Gaussian elimination with partial pivoting. It needs at least as many rows as columns and raises on a singular `XᵀX` (collinear columns).
- `gradient_descent` starts at zero weights, uses the mean squared error gradient `2/n · Xᵀ(Xw − y)`, and needs a positive learning rate and a positive integer epoch count.
- Booleans are rejected; all numeric input is validated.

## What the hidden tests check

- Exact line recovered from `y = 2x + 1`, and the hand example slope 0.8, intercept 1.5.
- The fitted line passes through the means; residuals sum to zero.
- R² of 1 for a perfect fit, 0.64 for the hand example, 0 for the mean model, and a rejection for constant y.
- The normal equations recover `[1, 2, 3]` from an exact plane and `[1, 2]` from a simple line.
- Rejections: underdetermined systems, collinear columns, ragged rows, mismatched lengths.
- Gradient descent lands within 0.01 of the closed form and improves with more epochs.

:::terminal
$ python -c "import regress; print(regress.fit_line([1,2,3], [3,5,7]))"
{'slope': 2.0, 'intercept': 1.0}
$ python -c "import regress; print(round(regress.r_squared([1,2,3,4], [2,3,5,4], regress.fit_line([1,2,3,4], [2,3,5,4])), 6))"
0.64
:::

:::checklist
- I can derive the least-squares slope formula.
- I can explain what R² does and does not tell me.
- I know why collinear features break the normal equations.
- I can describe what the learning rate does to descent.
:::
