"""Hidden tests for FDE-240 Lab 3 — estimate.py."""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import estimate  # noqa: E402


def test_mean():
    assert estimate.mean([1, 2, 3, 4, 5]) == 3.0


def test_mean_rejects_empty():
    with pytest.raises(ValueError):
        estimate.mean([])


def test_mean_rejects_non_numeric():
    with pytest.raises(ValueError):
        estimate.mean([1, "2"])


def test_mean_rejects_bool():
    with pytest.raises(ValueError):
        estimate.mean([1, True])


def test_sample_variance():
    assert estimate.sample_variance([1, 2, 3, 4, 5]) == 2.5


def test_sample_variance_needs_two():
    with pytest.raises(ValueError):
        estimate.sample_variance([1])


def test_sample_variance_of_constant_is_zero():
    assert estimate.sample_variance([7, 7, 7]) == 0.0


def test_standard_error():
    assert abs(estimate.standard_error([1, 2, 3, 4, 5]) - math.sqrt(0.5)) < 1e-12


def test_standard_error_is_not_standard_deviation():
    xs = [1, 2, 3, 4, 5]
    assert estimate.standard_error(xs) < math.sqrt(estimate.sample_variance(xs))


def test_ci_mean_ninety_five():
    low, high = estimate.ci_mean([1, 2, 3, 4, 5])
    assert abs((low + high) / 2 - 3.0) < 1e-12
    assert abs(high - 3.0 - 1.959963984540054 * math.sqrt(0.5)) < 1e-9


def test_ci_mean_narrows_with_more_data():
    small = estimate.ci_mean([1, 2, 3, 4, 5])
    large = estimate.ci_mean([1, 2, 3, 4, 5] * 4)
    assert (large[1] - large[0]) < (small[1] - small[0])


def test_ci_mean_confidence_level():
    narrow = estimate.ci_mean([1, 2, 3, 4, 5], conf=0.90)
    wide = estimate.ci_mean([1, 2, 3, 4, 5], conf=0.99)
    assert (wide[1] - wide[0]) > (narrow[1] - narrow[0])


def test_ci_mean_rejects_bad_conf():
    with pytest.raises(ValueError):
        estimate.ci_mean([1, 2, 3], conf=1.0)


def test_wilson_zero_successes_has_positive_upper():
    low, high = estimate.wilson_interval(0, 1000)
    assert low == 0.0
    assert 0.003 < high < 0.004


def test_wilson_all_successes_has_lower_below_one():
    low, high = estimate.wilson_interval(1000, 1000)
    assert high == 1.0
    assert 0.996 < low < 0.997


def test_wilson_symmetric_around_half():
    low, high = estimate.wilson_interval(50, 100)
    assert abs((low + high) / 2 - 0.5) < 1e-9
    assert abs((high - low) - 0.196) < 0.005


def test_wilson_narrows_with_n():
    small = estimate.wilson_interval(5, 10)
    large = estimate.wilson_interval(500, 1000)
    assert (large[1] - large[0]) < (small[1] - small[0])


def test_wilson_rejects_bad_counts():
    with pytest.raises(ValueError):
        estimate.wilson_interval(11, 10)
    with pytest.raises(ValueError):
        estimate.wilson_interval(0, 0)


def test_bootstrap_is_reproducible():
    xs = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
    first = estimate.bootstrap_ci(xs, estimate.mean, seed=7)
    second = estimate.bootstrap_ci(xs, estimate.mean, seed=7)
    assert first == second


def test_bootstrap_contains_the_sample_mean():
    xs = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
    low, high = estimate.bootstrap_ci(xs, estimate.mean, seed=1)
    assert low < estimate.mean(xs) < high


def test_bootstrap_works_for_a_median_like_statistic():
    xs = [1, 2, 3, 4, 100]

    def median(values):
        ordered = sorted(values)
        return ordered[len(ordered) // 2]

    low, high = estimate.bootstrap_ci(xs, median, seed=3)
    assert low <= high
    assert low >= 1


def test_bootstrap_rejects_short_resamples():
    with pytest.raises(ValueError):
        estimate.bootstrap_ci([1, 2, 3], estimate.mean, resamples=10)


def test_bootstrap_rejects_non_callable():
    with pytest.raises(ValueError):
        estimate.bootstrap_ci([1, 2, 3], "mean")


def test_bootstrap_wider_at_higher_confidence():
    xs = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
    a = estimate.bootstrap_ci(xs, estimate.mean, conf=0.80, seed=2)
    b = estimate.bootstrap_ci(xs, estimate.mean, conf=0.99, seed=2)
    assert (b[1] - b[0]) >= (a[1] - a[0])
