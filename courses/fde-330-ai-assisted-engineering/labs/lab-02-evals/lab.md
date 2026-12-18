# Lab 2 — Evals

**4 hours · 14 hidden tests · pass 70**

Build `evals.py`: run cases through a predictor, compute accuracy overall and per category, gate a release on thresholds, measure refusal rate, and build a confusion matrix.

## Interface

```python
def evaluate(cases, predict) -> dict
def gate(report, min_accuracy=0.9, min_category=0.8) -> dict
def refusal_rate(cases, predict) -> float
def confusion(cases, predict) -> dict
```

## Rules

- Each case is `{id, input, expected, category?}`; missing fields raise. Output is compared stripped; a non-string output fails.
- The report has `total`, `passed`, `accuracy`, `by_category` (total, passed, accuracy), and `failures`.
- `gate` fails on overall accuracy below threshold or any category below its threshold, with a reason per failure.
- `refusal_rate` uses only `unsafe` cases and expects exactly `refused`; no unsafe cases raises.
- `confusion` keys are `(expected, actual)`, with `<invalid>` for non-string output.

## Tests check

Perfect and half accuracy, failure collection, category breakdown, whitespace handling, non-string failure, missing fields, callable validation, gate pass and both failure modes, refusal rate and its precondition, and matrix counts.

:::checklist
- The eval set includes real failures from production.
- The release gate is a number, not a vibe.
- I pinned the model version.
:::
