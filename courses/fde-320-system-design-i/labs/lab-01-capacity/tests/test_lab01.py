import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import capacity  # noqa: E402


def test_peak_qps():
    assert capacity.peak_qps(50000, 8, peak_factor=4) == pytest.approx(18.52)


def test_peak_qps_default_factor():
    assert capacity.peak_qps(86400, 1, peak_factor=1) == pytest.approx(1.0)


def test_peak_qps_rejects_bool_dau():
    with pytest.raises(ValueError):
        capacity.peak_qps(True, 1)


def test_peak_qps_rejects_zero_actions():
    with pytest.raises(ValueError):
        capacity.peak_qps(1000, 0)


def test_littles_law():
    assert capacity.concurrency(200, 150) == pytest.approx(30)


def test_concurrency_small():
    assert capacity.concurrency(1, 500) == pytest.approx(0.5)


def test_concurrency_rejects_zero_latency():
    with pytest.raises(ValueError):
        capacity.concurrency(100, 0)


def test_storage_bytes():
    result = capacity.storage_bytes(100000, 2000, 90, replication=3, index_overhead=0.4)
    assert result == int(100000 * 2000 * 90 * 1.4 * 3)


def test_storage_no_overhead_single_copy():
    assert capacity.storage_bytes(10, 100, 2, replication=1, index_overhead=0) == 2000


def test_storage_rejects_negative_overhead():
    with pytest.raises(ValueError):
        capacity.storage_bytes(10, 100, 2, index_overhead=-0.1)


def test_utilisation_latency_70_percent():
    assert capacity.utilisation_latency(100, 0.7) == pytest.approx(333.33)


def test_utilisation_latency_low():
    assert capacity.utilisation_latency(100, 0.1) == pytest.approx(111.11)


def test_utilisation_rejects_one():
    with pytest.raises(ValueError):
        capacity.utilisation_latency(100, 1.0)


def test_utilisation_rejects_zero():
    with pytest.raises(ValueError):
        capacity.utilisation_latency(100, 0)


def test_instances_needed():
    assert capacity.instances_needed(200, 50, headroom=0.6) == 7


def test_instances_at_least_one():
    assert capacity.instances_needed(10, 1000, headroom=0.6) == 1


def test_instances_rejects_bad_headroom():
    with pytest.raises(ValueError):
        capacity.instances_needed(200, 50, headroom=1.5)
