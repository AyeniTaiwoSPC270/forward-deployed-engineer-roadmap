import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import prioritisation  # noqa: E402


def item(name, reach=100, impact=1, confidence=0.8, effort=2, cost=1, level="must"):
    return {"name": name, "reach": reach, "impact": impact, "confidence": confidence,
            "effort": effort, "cost": cost, "level": level}


def test_rice_score():
    assert prioritisation.rice_score(1000, 2, 0.8, 4) == 400.0


def test_rice_rounding():
    assert prioritisation.rice_score(10, 0.25, 0.5, 3) == pytest.approx(0.42)


def test_rice_rejects_zero_effort():
    with pytest.raises(ValueError):
        prioritisation.rice_score(10, 1, 0.5, 0)


def test_rice_rejects_bad_impact():
    with pytest.raises(ValueError):
        prioritisation.rice_score(10, 1.5, 0.5, 2)


def test_rice_rejects_confidence_above_one():
    with pytest.raises(ValueError):
        prioritisation.rice_score(10, 1, 1.5, 2)


def test_rice_rejects_bool_reach():
    with pytest.raises(ValueError):
        prioritisation.rice_score(True, 1, 0.5, 2)


def test_rank_descending():
    ranked = prioritisation.rank([item("small", effort=10), item("big", effort=1)])
    assert [row["name"] for row in ranked] == ["big", "small"]


def test_rank_ties_by_name():
    ranked = prioritisation.rank([item("b"), item("a")])
    assert [row["name"] for row in ranked] == ["a", "b"]


def test_rank_adds_score():
    assert "score" in prioritisation.rank([item("a")])[0]


def test_rank_requires_name():
    with pytest.raises(ValueError):
        prioritisation.rank([{"reach": 1, "impact": 1, "confidence": 1, "effort": 1}])


def test_moscow_buckets():
    buckets = prioritisation.moscow([item("a", level="must"), item("b", level="wont")], 10)
    assert buckets["must"][0]["name"] == "a"
    assert buckets["wont"][0]["name"] == "b"


def test_moscow_rejects_overflow():
    with pytest.raises(ValueError):
        prioritisation.moscow([item("a", cost=6, level="must"), item("b", cost=6, level="must")], 10)


def test_moscow_allows_overflow_from_lower_levels():
    buckets = prioritisation.moscow(
        [item("a", cost=6, level="must"), item("b", cost=6, level="should")], 10)
    assert len(buckets["should"]) == 1


def test_moscow_rejects_unknown_level():
    with pytest.raises(ValueError):
        prioritisation.moscow([item("a", level="maybe")], 10)


def test_cost_of_delay():
    assert prioritisation.cost_of_delay(30000, 3) == 10000.0


def test_cost_of_delay_rejects_zero_duration():
    with pytest.raises(ValueError):
        prioritisation.cost_of_delay(100, 0)
