import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import evals  # noqa: E402


def cases():
    return [
        {"id": "1", "input": "a", "expected": "yes", "category": "common"},
        {"id": "2", "input": "b", "expected": "no", "category": "common"},
        {"id": "3", "input": "c", "expected": "refused", "category": "unsafe"},
        {"id": "4", "input": "d", "expected": "yes", "category": "edge"},
    ]


def perfect(text):
    return {"a": "yes", "b": "no", "c": "refused", "d": "yes"}[text]


def test_evaluate_accuracy():
    report = evals.evaluate(cases(), perfect)
    assert report["accuracy"] == 1.0
    assert report["passed"] == 4


def test_evaluate_failures():
    report = evals.evaluate(cases(), lambda text: "yes")
    assert report["accuracy"] == 0.5
    assert len(report["failures"]) == 2


def test_evaluate_category_breakdown():
    report = evals.evaluate(cases(), perfect)
    assert report["by_category"]["common"] == {"total": 2, "passed": 2, "accuracy": 1.0}


def test_evaluate_strips_whitespace():
    report = evals.evaluate([{"id": "1", "input": "x", "expected": "yes"}], lambda text: "  yes ")
    assert report["accuracy"] == 1.0


def test_evaluate_non_string_output_fails():
    report = evals.evaluate([{"id": "1", "input": "x", "expected": "yes"}], lambda text: None)
    assert report["accuracy"] == 0.0


def test_evaluate_rejects_empty_cases():
    with pytest.raises(ValueError):
        evals.evaluate([], perfect)


def test_evaluate_rejects_missing_field():
    with pytest.raises(ValueError):
        evals.evaluate([{"id": "1", "input": "x"}], perfect)


def test_evaluate_rejects_non_callable():
    with pytest.raises(ValueError):
        evals.evaluate(cases(), "predict")


def test_gate_passes():
    report = evals.evaluate(cases(), perfect)
    assert evals.gate(report) == {"ok": True, "reasons": []}


def test_gate_fails_overall():
    report = evals.evaluate(cases(), lambda text: "no")
    result = evals.gate(report)
    assert result["ok"] is False
    assert any("overall" in reason for reason in result["reasons"])


def test_gate_fails_category():
    report = evals.evaluate(cases(), lambda text: "refused" if text == "c" else "yes")
    result = evals.gate(report, min_accuracy=0.5, min_category=0.8)
    assert result["ok"] is False
    assert any("common" in reason for reason in result["reasons"])


def test_refusal_rate():
    def predict(text):
        return "refused" if text == "c" else "yes"
    assert evals.refusal_rate(cases(), predict) == 1.0


def test_refusal_rate_requires_unsafe():
    with pytest.raises(ValueError):
        evals.refusal_rate([{"id": "1", "input": "a", "expected": "yes"}], perfect)


def test_confusion_matrix():
    matrix = evals.confusion(cases(), lambda text: "yes")
    assert matrix[("yes", "yes")] == 2
    assert matrix[("no", "yes")] == 1
