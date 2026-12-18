"""Hidden tests for FDE-240 Lab 2 — dist.py."""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import dist  # noqa: E402


def test_binomial_pmf_zero_successes():
    assert abs(dist.binomial_pmf(10, 0, 0.05) - 0.95 ** 10) < 1e-12


def test_binomial_pmf_one_success():
    expected = 10 * 0.05 * 0.95 ** 9
    assert abs(dist.binomial_pmf(10, 1, 0.05) - expected) < 1e-12


def test_binomial_pmf_sums_to_one():
    total = sum(dist.binomial_pmf(8, k, 0.3) for k in range(9))
    assert abs(total - 1.0) < 1e-12


def test_binomial_pmf_certain_success():
    assert dist.binomial_pmf(5, 5, 1.0) == 1.0
    assert dist.binomial_pmf(5, 0, 1.0) == 0.0


def test_binomial_pmf_rejects_bad_k():
    with pytest.raises(ValueError):
        dist.binomial_pmf(5, 6, 0.5)


def test_binomial_pmf_rejects_bad_p():
    with pytest.raises(ValueError):
        dist.binomial_pmf(5, 1, 1.1)


def test_binomial_mean_and_variance():
    assert dist.binomial_mean(100, 0.2) == 20.0
    assert abs(dist.binomial_variance(100, 0.2) - 16.0) < 1e-12


def test_binomial_variance_max_at_half():
    assert dist.binomial_variance(10, 0.5) == 2.5
    assert dist.binomial_variance(10, 0.9) < dist.binomial_variance(10, 0.5)


def test_poisson_pmf():
    assert abs(dist.poisson_pmf(0, 2.0) - math.exp(-2.0)) < 1e-12
    assert abs(dist.poisson_pmf(2, 3.0) - math.exp(-3.0) * 9 / 2) < 1e-12


def test_poisson_pmf_sums_to_one():
    total = sum(dist.poisson_pmf(k, 1.7) for k in range(40))
    assert abs(total - 1.0) < 1e-9


def test_poisson_rejects_bad_lambda():
    with pytest.raises(ValueError):
        dist.poisson_pmf(1, 0)


def test_poisson_rejects_negative_k():
    with pytest.raises(ValueError):
        dist.poisson_pmf(-1, 2)


def test_normal_pdf_peak():
    assert abs(dist.normal_pdf(0.0) - 1 / math.sqrt(2 * math.pi)) < 1e-12
    assert dist.normal_pdf(0.0) > dist.normal_pdf(1.0)


def test_normal_pdf_scales():
    assert abs(dist.normal_pdf(100, 100, 10) - dist.normal_pdf(0, 0, 10)) < 1e-12


def test_normal_cdf_median():
    assert abs(dist.normal_cdf(0.0) - 0.5) < 1e-12
    assert abs(dist.normal_cdf(100, 100, 15) - 0.5) < 1e-12


def test_normal_cdf_empirical_rule():
    assert abs(dist.normal_cdf(1.0) - 0.8413447460685429) < 1e-9
    assert abs(dist.normal_cdf(-1.0) - 0.15865525393145707) < 1e-9


def test_normal_cdf_95_percent():
    assert abs(dist.normal_cdf(1.96) - 0.975) < 0.0001


def test_normal_symmetry():
    assert abs(dist.normal_cdf(0.7) + dist.normal_cdf(-0.7) - 1.0) < 1e-12


def test_normal_rejects_bad_sigma():
    with pytest.raises(ValueError):
        dist.normal_pdf(0, 0, 0)
    with pytest.raises(ValueError):
        dist.normal_cdf(0, 0, -1)


def test_z_score():
    assert dist.z_score(115, 100, 15) == 1.0


def test_z_score_rejects_bad_sigma():
    with pytest.raises(ValueError):
        dist.z_score(1, 0, 0)


def test_dispersion_ratio_poisson_like():
    counts = [2, 3, 1, 2, 2, 3, 1, 2]
    ratio = dist.dispersion_ratio(counts)
    assert 0.2 < ratio < 3.0


def test_dispersion_ratio_detects_clustering():
    counts = [0, 0, 0, 0, 20, 0, 0, 0]
    assert dist.dispersion_ratio(counts) > 5


def test_dispersion_ratio_needs_two():
    with pytest.raises(ValueError):
        dist.dispersion_ratio([3])


def test_overdispersed_threshold():
    clustered = [0, 0, 0, 0, 20, 0, 0, 0]
    assert dist.is_overdispersed(clustered) is True
    assert dist.is_overdispersed([2, 2, 2, 2]) is False
