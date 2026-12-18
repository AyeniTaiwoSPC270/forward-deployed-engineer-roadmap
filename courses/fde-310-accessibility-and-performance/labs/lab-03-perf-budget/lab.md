# Lab 3 — Performance budget

**3 hours · 19 hidden tests · pass 70**

Build `perf.py`: nearest-rank percentiles, a sample summary, Core Web Vitals ratings at the official boundaries, and a budget check that lists every breach.

## Interface

```python
def percentile(values, p) -> float
def summarize(values) -> dict          # count, p50, p75, p95, worst
def lcp_rating(ms) -> str
def inp_rating(ms) -> str
def cls_rating(value) -> str
def rate(report) -> dict               # per-metric plus overall
def budget_check(report, budget) -> dict
```

## Rules

- Percentile uses nearest rank: `ceil(p/100 × n)`, 1-indexed; p in (0, 100]; reject empty, bools, non-numbers.
- Ratings: LCP good ≤ 2500, poor > 4000; INP good ≤ 200, poor > 500; CLS good ≤ 0.1, poor > 0.25. Return `good`, `needs-improvement`, or `poor`.
- `rate` requires at least one of lcp/inp/cls; `overall` is the worst rating.
- `budget_check` reports `{"metric","actual","limit"}` for each actual above limit; metrics absent from the report are skipped; booleans rejected.
- Negative metric values raise.

## Tests check

Percentiles on odd/even ranges and p100, rejects, summary fields, every rating boundary (including one unit over), overall selection, pass and multi-failure budgets, skipped metrics, and type errors.

:::checklist
- I measure at p75, not the average.
- My budget is enforced in CI, not a document.
- I know why lab and field data can disagree.
:::
