"""regress.py — a line through data, by formula and by descent."""

from __future__ import annotations

import math


def _pairs(xs, ys):
    if not isinstance(xs, (list, tuple)) or not isinstance(ys, (list, tuple)):
        raise ValueError("xs and ys must be sequences")
    if len(xs) != len(ys):
        raise ValueError("xs and ys must have the same length")
    if len(xs) < 2:
        raise ValueError("need at least two points")
    for value in list(xs) + list(ys):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("xs and ys must contain numbers")
    return [float(x) for x in xs], [float(y) for y in ys]


def fit_line(xs, ys) -> dict:
    x, y = _pairs(xs, ys)
    n = len(x)
    x_mean = sum(x) / n
    y_mean = sum(y) / n
    denominator = sum((xi - x_mean) ** 2 for xi in x)
    if denominator == 0.0:
        raise ValueError("x has no variance")
    slope = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y)) / denominator
    intercept = y_mean - slope * x_mean
    return {"slope": slope, "intercept": intercept}


def predict(model: dict, x: float) -> float:
    return model["intercept"] + model["slope"] * x


def residuals(xs, ys, model: dict) -> list[float]:
    x, y = _pairs(xs, ys)
    return [yi - predict(model, xi) for xi, yi in zip(x, y)]


def r_squared(xs, ys, model: dict) -> float:
    x, y = _pairs(xs, ys)
    mean_y = sum(y) / len(y)
    total = sum((yi - mean_y) ** 2 for yi in y)
    if total == 0.0:
        raise ValueError("y has no variance")
    error = sum(r * r for r in residuals(x, y, model))
    return 1.0 - error / total


def _matrix(rows, name):
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError(f"{name} must be a non-empty sequence")
    out = []
    width = None
    for row in rows:
        if not isinstance(row, (list, tuple)) or not row:
            raise ValueError(f"{name} must contain non-empty rows")
        clean = []
        for value in row:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must contain numbers")
            clean.append(float(value))
        if width is None:
            width = len(clean)
        elif len(clean) != width:
            raise ValueError(f"{name} rows must have the same length")
        out.append(clean)
    return out


def _solve(a, b):
    """Gaussian elimination with partial pivoting; raises on singularity."""
    n = len(a)
    augmented = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(augmented[r][col]))
        if abs(augmented[pivot][col]) < 1e-12:
            raise ValueError("matrix is singular")
        augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        pivot_value = augmented[col][col]
        for r in range(col + 1, n):
            factor = augmented[r][col] / pivot_value
            if factor == 0.0:
                continue
            for c in range(col, n + 1):
                augmented[r][c] -= factor * augmented[col][c]
    solution = [0.0] * n
    for row in range(n - 1, -1, -1):
        total = augmented[row][n] - sum(augmented[row][c] * solution[c] for c in range(row + 1, n))
        solution[row] = total / augmented[row][row]
    return solution


def fit_normal_equations(x_rows, y) -> list[float]:
    rows = _matrix(x_rows, "X")
    if len(y) != len(rows):
        raise ValueError("X and y must have the same number of rows")
    for value in y:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("y must contain numbers")
    n = len(rows)
    p = len(rows[0])
    if n < p:
        raise ValueError("need at least as many rows as columns")
    xt = [[rows[i][j] for i in range(n)] for j in range(p)]
    xtx = [[sum(xt[i][k] * rows[k][j] for k in range(n)) for j in range(p)] for i in range(p)]
    xty = [sum(xt[i][k] * float(y[k]) for k in range(n)) for i in range(p)]
    return _solve(xtx, xty)


def gradient_descent(x_rows, y, learning_rate: float = 0.01, epochs: int = 2000) -> list[float]:
    rows = _matrix(x_rows, "X")
    if len(y) != len(rows):
        raise ValueError("X and y must have the same number of rows")
    if learning_rate <= 0:
        raise ValueError("learning_rate must be positive")
    if isinstance(epochs, bool) or not isinstance(epochs, int) or epochs <= 0:
        raise ValueError("epochs must be a positive integer")
    n = len(rows)
    p = len(rows[0])
    weights = [0.0] * p
    for _ in range(epochs):
        predictions = [sum(rows[i][j] * weights[j] for j in range(p)) for i in range(n)]
        errors = [predictions[i] - float(y[i]) for i in range(n)]
        for j in range(p):
            gradient = 2.0 * sum(errors[i] * rows[i][j] for i in range(n)) / n
            weights[j] -= learning_rate * gradient
    return weights
