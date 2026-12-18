import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import slo  # noqa: E402


def test_availability():
    assert slo.availability(9995, 10000) == pytest.approx(0.9995)


def test_availability_perfect():
    assert slo.availability(100, 100) == 1.0


def test_availability_rejects_bad_good():
    with pytest.raises(ValueError):
        slo.availability(101, 100)


def test_availability_rejects_zero_total():
    with pytest.raises(ValueError):
        slo.availability(0, 0)


def test_budget_30_days_999():
    assert slo.error_budget_minutes(30, 0.999) == pytest.approx(43.2)


def test_budget_30_days_995():
    assert slo.error_budget_minutes(30, 0.995) == pytest.approx(216.0)


def test_budget_rejects_slo_one():
    with pytest.raises(ValueError):
        slo.error_budget_minutes(30, 1.0)


def test_burn_rate_at_slo():
    assert slo.burn_rate(0.001, 0.999) == pytest.approx(1.0)


def test_burn_rate_fast():
    assert slo.burn_rate(0.1, 0.999) == pytest.approx(100.0)


def test_burn_rate_rejects_negative():
    with pytest.raises(ValueError):
        slo.burn_rate(-0.1, 0.99)


def test_budget_remaining():
    assert slo.budget_remaining(43.2, 13.2) == pytest.approx(30.0)


def test_budget_remaining_can_go_negative():
    assert slo.budget_remaining(10, 15) == -5


def test_page_on_fast_burn():
    assert slo.alert_level(20) == "page"


def test_ticket_on_medium_burn():
    assert slo.alert_level(7) == "ticket"


def test_ok_on_slow_burn():
    assert slo.alert_level(0.5) == "ok"


def test_long_window_page_threshold():
    assert slo.alert_level(6, short_window=False) == "page"
    assert slo.alert_level(1, short_window=False) == "ticket"


def test_minutes_to_exhaust():
    assert slo.minutes_to_exhaust(43.2, 0.1, 0.999) == pytest.approx(432.0)


def test_no_burn_never_exhausts():
    assert slo.minutes_to_exhaust(43.2, 0.0, 0.999) is None
