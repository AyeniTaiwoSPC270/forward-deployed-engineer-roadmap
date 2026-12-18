# Lab 5 — SLOs and error budgets

**3 hours · 18 hidden tests · pass 70**

Build `slo.py`: availability from counts, the error budget in minutes, burn rate, remaining budget, multi-window alert levels, and time to exhaustion.

## Interface

```python
def availability(good, total) -> float
def error_budget_minutes(window_days, slo) -> float
def burn_rate(error_rate, slo) -> float
def budget_remaining(total_minutes, minutes_used) -> float
def alert_level(burn, short_window=True) -> str   # page | ticket | ok
def minutes_to_exhaust(budget_minutes, error_rate, slo) -> float | None
```

## Rules

- SLO strictly between 0 and 1; `good` between 0 and `total`; counts validated.
- Budget = `days × 24 × 60 × (1 − slo)`, rounded to 2 decimals.
- Burn = `error_rate ÷ (1 − slo)`. A burn of 1 means the budget lasts exactly the window.
- Short-window thresholds: page at 14.4, ticket at 6; long-window: page at 6, ticket at 1.
- `minutes_to_exhaust` returns `None` at zero error rate, `0.0` at 100%.

## Tests check

Availability and its bounds, 30-day budgets at 99.9% and 99.5%, SLO validation, burn at and above target, negative input, remaining budget including negative, all three levels on both windows, exhaustion, and the zero-error case.

:::checklist
- The alert has a runbook and an owner.
- I distinguish a page from a ticket by burn rate, not by feeling.
- Budget exhaustion has a policy: freeze releases or accept risk.
:::
