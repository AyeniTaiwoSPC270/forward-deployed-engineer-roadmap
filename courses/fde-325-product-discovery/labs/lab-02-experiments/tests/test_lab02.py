import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import experiments  # noqa: E402


def test_sample_size_baseline_10pct_absolute_2pct():
    n = experiments.sample_size(0.10, 0.02)
    assert 3800 <= n <= 4200


def test_sample_size_larger_mde_needs_fewer():
    assert experiments.sample_size(0.10, 0.05) < experiments.sample_size(0.10, 0.02)


def test_sample_size_higher_power_needs_more():
    assert experiments.sample_size(0.10, 0.02, power=0.9) > experiments.sample_size(0.10, 0.02, power=0.8)


def test_sample_size_rejects_bad_baseline():
    with pytest.raises(ValueError):
        experiments.sample_size(0, 0.02)
    with pytest.raises(ValueError):
        experiments.sample_size(1.2, 0.02)


def test_sample_size_rejects_zero_mde():
    with pytest.raises(ValueError):
        experiments.sample_size(0.1, 0)


def test_sample_size_rejects_impossible_rate():
    with pytest.raises(ValueError):
        experiments.sample_size(0.95, 0.10)


def test_sample_size_rejects_bad_alpha():
    with pytest.raises(ValueError):
        experiments.sample_size(0.1, 0.02, alpha=0)


def test_z_test_clear_winner():
    result = experiments.z_test(5000, 500, 5000, 650)
    assert result["p_value"] < 0.001
    assert result["lift"] > 0


def test_z_test_no_difference():
    result = experiments.z_test(5000, 500, 5000, 505)
    assert result["p_value"] > 0.05


def test_decide_ship():
    assert experiments.decide({"p_value": 0.01, "lift": 0.02}) == "ship"


def test_decide_stop():
    assert experiments.decide({"p_value": 0.01, "lift": -0.02}) == "stop"


def test_decide_inconclusive():
    assert experiments.decide({"p_value": 0.4, "lift": 0.02}) == "inconclusive"


def test_z_test_rejects_bad_counts():
    with pytest.raises(ValueError):
        experiments.z_test(100, 101, 100, 10)
    with pytest.raises(ValueError):
        experiments.z_test(0, 0, 100, 10)


def test_valid_peek():
    assert experiments.is_valid_peek(4000, 4000) is True
    assert experiments.is_valid_peek(4000, 3999) is False


def test_peek_rejects_bad_values():
    with pytest.raises(ValueError):
        experiments.is_valid_peek(0, 0)
    with pytest.raises(ValueError):
        experiments.is_valid_peek(100, -1)
