"""Hidden tests for FDE-240 Lab 5 — regress.py."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import regress  # noqa: E402


def close(a, b, tol=1e-9):
    if isinstance(a, list):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


def test_fit_exact_line():
    model = regress.fit_line([1, 2, 3], [3, 5, 7])
    assert close(model["slope"], 2.0)
    assert close(model["intercept"], 1.0)


def test_fit_hand_example():
    model = regress.fit_line([1, 2, 3, 4], [2, 3, 5, 4])
    assert close(model["slope"], 0.8)
    assert close(model["intercept"], 1.5)


def test_line_passes_through_means():
    xs = [1, 2, 3, 4, 10]
    ys = [2, 2, 4, 4, 20]
    model = regress.fit_line(xs, ys)
    assert close(regress.predict(model, sum(xs) / len(xs)), sum(ys) / len(ys))


def test_fit_rejects_length_mismatch():
    with pytest.raises(ValueError):
        regress.fit_line([1, 2], [1])


def test_fit_rejects_single_point():
    with pytest.raises(ValueError):
        regress.fit_line([1], [2])


def test_fit_rejects_constant_x():
    with pytest.raises(ValueError):
        regress.fit_line([2, 2, 2], [1, 2, 3])


def test_predict():
    model = {"slope": 2.0, "intercept": 1.0}
    assert regress.predict(model, 10) == 21.0


def test_residuals_exact_line_are_zero():
    model = regress.fit_line([1, 2, 3], [3, 5, 7])
    assert close(regress.residuals([1, 2, 3], [3, 5, 7], model), [0.0, 0.0, 0.0])


def test_residuals_sum_near_zero():
    model = regress.fit_line([1, 2, 3, 4], [2, 3, 5, 4])
    assert abs(sum(regress.residuals([1, 2, 3, 4], [2, 3, 5, 4], model))) < 1e-9


def test_r_squared_perfect():
    model = regress.fit_line([1, 2, 3], [3, 5, 7])
    assert close(regress.r_squared([1, 2, 3], [3, 5, 7], model), 1.0)


def test_r_squared_hand_example():
    xs = [1, 2, 3, 4]
    ys = [2, 3, 5, 4]
    model = regress.fit_line(xs, ys)
    assert close(regress.r_squared(xs, ys, model), 0.64)


def test_r_squared_mean_model_is_zero():
    xs = [1, 2, 3, 4]
    ys = [1, 3, 2, 4]
    mean = sum(ys) / len(ys)
    model = {"slope": 0.0, "intercept": mean}
    assert abs(regress.r_squared(xs, ys, model)) < 1e-12


def test_r_squared_constant_y_rejected():
    model = {"slope": 0.0, "intercept": 5.0}
    with pytest.raises(ValueError):
        regress.r_squared([1, 2, 3], [5, 5, 5], model)


def test_normal_equations_exact_plane():
    x = [[1, 0, 0], [1, 1, 0], [1, 0, 1], [1, 1, 1], [1, 2, 1]]
    y = [1 + 2 * r[1] + 3 * r[2] for r in x]
    assert close(regress.fit_normal_equations(x, y), [1.0, 2.0, 3.0], 1e-9)


def test_normal_equations_simple_slope():
    x = [[1, 1], [1, 2], [1, 3]]
    y = [3, 5, 7]
    assert close(regress.fit_normal_equations(x, y), [1.0, 2.0])


def test_normal_equations_rejects_underdetermined():
    with pytest.raises(ValueError):
        regress.fit_normal_equations([[1, 2]], [3])


def test_normal_equations_rejects_collinear_columns():
    with pytest.raises(ValueError):
        regress.fit_normal_equations([[1, 2, 2], [1, 3, 3], [1, 4, 4]], [1, 2, 3])


def test_normal_equations_rejects_row_mismatch():
    with pytest.raises(ValueError):
        regress.fit_normal_equations([[1, 0], [1, 1]], [1])


def test_normal_equations_rejects_ragged():
    with pytest.raises(ValueError):
        regress.fit_normal_equations([[1, 0], [1]], [1, 2])


def test_gradient_descent_reaches_the_closed_form():
    x = [[1, 0.0], [1, 1.0], [1, 2.0], [1, 3.0]]
    y = [1 + 2 * row[1] for row in x]
    weights = regress.gradient_descent(x, y, learning_rate=0.1, epochs=5000)
    assert close(weights, [1.0, 2.0], 1e-2)


def test_gradient_descent_improves_with_more_epochs():
    x = [[1, 0.0], [1, 1.0], [1, 2.0]]
    y = [1.0, 3.0, 5.0]
    short = regress.gradient_descent(x, y, learning_rate=0.05, epochs=50)
    long = regress.gradient_descent(x, y, learning_rate=0.05, epochs=2000)
    assert abs(long[1] - 2.0) <= abs(short[1] - 2.0)


def test_gradient_descent_rejects_bad_learning_rate():
    with pytest.raises(ValueError):
        regress.gradient_descent([[1, 1]], [1], learning_rate=0)


def test_gradient_descent_rejects_bad_epochs():
    with pytest.raises(ValueError):
        regress.gradient_descent([[1, 1]], [1], epochs=0)


def test_gradient_descent_deterministic():
    x = [[1, 1.0], [1, 2.0]]
    y = [2.0, 4.0]
    assert regress.gradient_descent(x, y, epochs=100) == regress.gradient_descent(x, y, epochs=100)


def test_fit_ignores_bool_values():
    with pytest.raises(ValueError):
        regress.fit_line([True, False], [1, 2])
