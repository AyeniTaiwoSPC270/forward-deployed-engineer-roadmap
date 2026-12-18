# Lab 2 — Experiments

**4 hours · 15 hidden tests · pass 70**

Build `experiments.py`: compute the sample size before a test, run a two-proportion z-test, decide, and refuse to peek.

## Interface

```python
def sample_size(baseline_rate, mde_abs, alpha=0.05, power=0.8) -> int
def z_test(control_n, control_conv, treat_n, treat_conv) -> dict
def decide(result, alpha=0.05) -> str      # ship | stop | inconclusive
def is_valid_peek(planned_n, current_n) -> bool
```

## Rules

- Rates strictly between 0 and 1; the treatment rate (`baseline + mde`) must also be valid; `mde_abs` non-zero.
- Sample size uses the normal approximation with the pooled variance of both arms, rounded up.
- `z_test` validates counts against their sample sizes and returns `lift`, `z`, `p_value` (two-sided).
- `decide` returns `inconclusive` above alpha, otherwise `ship` for a positive lift and `stop` for a negative one.
- `is_valid_peek` is true only when the planned sample has been reached.

## Tests check

A 10% baseline with a 2-point MDE lands near 4,000 per arm, larger effects need fewer, higher power needs more, every rate bound, a clear winner and a null result, all three decisions, count validation, and peek logic.

:::checklist
- The sample size was computed before the test, not after.
- I stated the metric and the guardrail metric.
- I did not stop early because it looked good.
:::
