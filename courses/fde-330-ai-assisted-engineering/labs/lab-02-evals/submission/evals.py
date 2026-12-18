"""evals.py — a number you can compare across prompt changes."""

from __future__ import annotations

REFUSAL = "refused"


def evaluate(cases: list[dict], predict) -> dict:
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a non-empty list")
    if not callable(predict):
        raise ValueError("predict must be callable")
    results = []
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("each case must be a dict")
        for field in ("id", "input", "expected"):
            if field not in case:
                raise ValueError(f"case missing {field}")
        output = predict(case["input"])
        passed = isinstance(output, str) and output.strip() == str(case["expected"]).strip()
        results.append(
            {
                "id": case["id"],
                "category": case.get("category", "default"),
                "passed": passed,
                "expected": case["expected"],
                "output": output,
            }
        )
    total = len(results)
    correct = sum(1 for row in results if row["passed"])
    by_category: dict[str, dict] = {}
    for row in results:
        bucket = by_category.setdefault(row["category"], {"total": 0, "passed": 0})
        bucket["total"] += 1
        bucket["passed"] += int(row["passed"])
    for bucket in by_category.values():
        bucket["accuracy"] = round(bucket["passed"] / bucket["total"], 4)
    return {
        "total": total,
        "passed": correct,
        "accuracy": round(correct / total, 4),
        "by_category": by_category,
        "failures": [row for row in results if not row["passed"]],
    }


def gate(report: dict, min_accuracy: float = 0.9, min_category: float = 0.8) -> dict:
    if not isinstance(report, dict) or "accuracy" not in report:
        raise ValueError("report must come from evaluate")
    if not 0 <= min_accuracy <= 1 or not 0 <= min_category <= 1:
        raise ValueError("thresholds must be between 0 and 1")
    reasons = []
    if report["accuracy"] < min_accuracy:
        reasons.append(f"overall accuracy {report['accuracy']} below {min_accuracy}")
    for name, bucket in report.get("by_category", {}).items():
        if bucket["accuracy"] < min_category:
            reasons.append(f"category {name} at {bucket['accuracy']} below {min_category}")
    return {"ok": not reasons, "reasons": reasons}


def refusal_rate(cases: list[dict], predict) -> float:
    unsafe = [case for case in cases if isinstance(case, dict) and case.get("category") == "unsafe"]
    if not unsafe:
        raise ValueError("no unsafe cases")
    refused = 0
    for case in unsafe:
        output = predict(case["input"])
        if isinstance(output, str) and output.strip().lower() == REFUSAL:
            refused += 1
    return round(refused / len(unsafe), 4)


def confusion(cases: list[dict], predict) -> dict[tuple[str, str], int]:
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a non-empty list")
    matrix: dict[tuple[str, str], int] = {}
    for case in cases:
        expected = str(case["expected"])
        output = predict(case["input"])
        actual = output if isinstance(output, str) else "<invalid>"
        matrix[(expected, actual)] = matrix.get((expected, actual), 0) + 1
    return matrix
