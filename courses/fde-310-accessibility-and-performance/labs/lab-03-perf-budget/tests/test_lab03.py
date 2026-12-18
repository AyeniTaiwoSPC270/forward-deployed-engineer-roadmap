import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import perf  # noqa: E402


def test_percentile_median_odd():
    assert perf.percentile([1, 2, 3, 4, 5], 50) == 3


def test_percentile_median_even():
    assert perf.percentile([1, 2, 3, 4], 50) == 2


def test_percentile_p95():
    assert perf.percentile(list(range(1, 101)), 95) == 95


def test_percentile_hundred():
    assert perf.percentile([4, 9, 1], 100) == 9


def test_percentile_rejects_empty():
    with pytest.raises(ValueError):
        perf.percentile([], 50)


def test_percentile_rejects_bad_p():
    with pytest.raises(ValueError):
        perf.percentile([1, 2], 0)


def test_percentile_rejects_bool_values():
    with pytest.raises(ValueError):
        perf.percentile([1, True], 50)


def test_summarize():
    result = perf.summarize([10, 20, 30, 40])
    assert result["count"] == 4
    assert result["p50"] == 20
    assert result["p75"] == 30
    assert result["p95"] == 40
    assert result["worst"] == 40


def test_lcp_ratings():
    assert perf.lcp_rating(2500) == "good"
    assert perf.lcp_rating(2501) == "needs-improvement"
    assert perf.lcp_rating(4001) == "poor"


def test_inp_ratings():
    assert perf.inp_rating(200) == "good"
    assert perf.inp_rating(201) == "needs-improvement"
    assert perf.inp_rating(501) == "poor"


def test_cls_ratings():
    assert perf.cls_rating(0.1) == "good"
    assert perf.cls_rating(0.11) == "needs-improvement"
    assert perf.cls_rating(0.26) == "poor"


def test_rating_rejects_negative():
    with pytest.raises(ValueError):
        perf.lcp_rating(-1)


def test_rate_overall_is_worst():
    result = perf.rate({"lcp": 2000, "inp": 300, "cls": 0.05})
    assert result["lcp"] == "good"
    assert result["overall"] == "needs-improvement"


def test_rate_requires_a_metric():
    with pytest.raises(ValueError):
        perf.rate({"js_kb": 200})


def test_budget_pass():
    report = {"lcp": 2200, "inp": 180, "js_kb": 150}
    budget = {"lcp": 2500, "inp": 200, "js_kb": 170}
    assert perf.budget_check(report, budget) == {"pass": True, "failures": []}


def test_budget_failures_listed():
    report = {"lcp": 2600, "inp": 180, "js_kb": 200}
    budget = {"lcp": 2500, "js_kb": 170}
    result = perf.budget_check(report, budget)
    assert result["pass"] is False
    assert {item["metric"] for item in result["failures"]} == {"lcp", "js_kb"}


def test_budget_ignores_metric_not_in_report():
    assert perf.budget_check({"lcp": 2000}, {"lcp": 2500, "cls": 0.1})["pass"] is True


def test_budget_rejects_bool_actual():
    with pytest.raises(ValueError):
        perf.budget_check({"lcp": True}, {"lcp": 2500})


def test_budget_rejects_non_dict():
    with pytest.raises(ValueError):
        perf.budget_check([], {})
