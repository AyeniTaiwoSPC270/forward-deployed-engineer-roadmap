"""Hidden tests for FDE-240 Lab 1 — prob.py."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import prob  # noqa: E402


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


def test_complement():
    assert close(prob.complement(0.3), 0.7)


def test_complement_bounds():
    assert prob.complement(0) == 1.0
    assert prob.complement(1) == 0.0


def test_complement_rejects_out_of_range():
    with pytest.raises(ValueError):
        prob.complement(1.5)
    with pytest.raises(ValueError):
        prob.complement(-0.1)


def test_complement_rejects_bool():
    with pytest.raises(ValueError):
        prob.complement(True)


def test_union_subtracts_overlap():
    assert close(prob.union(0.5, 0.4, 0.2), 0.7)


def test_union_disjoint():
    assert close(prob.union(0.2, 0.3, 0.0), 0.5)


def test_union_rejects_impossible_overlap():
    with pytest.raises(ValueError):
        prob.union(0.2, 0.2, 0.3)


def test_conditional():
    assert close(prob.conditional(0.12, 0.3), 0.4)


def test_conditional_rejects_zero_denominator():
    with pytest.raises(ValueError):
        prob.conditional(0.0, 0.0)


def test_conditional_rejects_impossible_joint():
    with pytest.raises(ValueError):
        prob.conditional(0.5, 0.2)


def test_bayes_medical_example():
    assert close(prob.bayes(0.001, 0.99, 0.01), 0.0901639344262295, 1e-9)


def test_bayes_common_disease():
    assert close(prob.bayes(0.5, 0.99, 0.01), 0.99)


def test_bayes_zero_prior():
    assert prob.bayes(0.0, 0.9, 0.1) == 0.0


def test_bayes_rejects_invalid_probability():
    with pytest.raises(ValueError):
        prob.bayes(1.2, 0.9, 0.1)


def test_at_least_one():
    assert close(prob.at_least_one(0.5, 2), 0.75)


def test_at_least_one_zero_trials():
    assert prob.at_least_one(0.9, 0) == 0.0


def test_at_least_one_rare_event():
    assert close(prob.at_least_one(0.001, 1000), 1 - 0.999 ** 1000)


def test_at_least_one_rejects_negative_n():
    with pytest.raises(ValueError):
        prob.at_least_one(0.5, -1)


def test_combinations():
    assert prob.combinations(12, 3) == 220
    assert prob.combinations(5, 0) == 1
    assert prob.combinations(5, 5) == 1


def test_combinations_rejects_k_gt_n():
    with pytest.raises(ValueError):
        prob.combinations(3, 4)


def test_combinations_rejects_negative():
    with pytest.raises(ValueError):
        prob.combinations(-1, 0)


def test_expected_value():
    assert close(prob.expected_value([0, 1, 2], [0.5, 0.3, 0.2]), 0.7)


def test_expected_value_rejects_bad_sum():
    with pytest.raises(ValueError):
        prob.expected_value([1, 2], [0.5, 0.4])


def test_expected_value_rejects_length_mismatch():
    with pytest.raises(ValueError):
        prob.expected_value([1, 2], [1.0])


def test_expected_value_rejects_empty():
    with pytest.raises(ValueError):
        prob.expected_value([], [])
