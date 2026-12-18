# Lab 3 — Prioritisation

**3 hours · 16 hidden tests · pass 70**

Build `prioritisation.py`: RICE with validated inputs, a stable ranking, MoSCoW with a capacity check, and cost of delay per month of duration.

## Interface

```python
def rice_score(reach, impact, confidence, effort) -> float
def rank(items) -> list[dict]
def moscow(items, capacity) -> dict
def cost_of_delay(delay_per_month, duration_months) -> float
```

## Rules

- RICE: reach > 0, impact in {0.25, 0.5, 1, 2, 3}, confidence in (0, 1], effort > 0; score rounded to 2 decimals.
- `rank` requires a non-empty name per item, scores each, and sorts by score descending then name ascending (stable, explainable ties).
- `moscow` validates levels and non-negative costs; Musts must fit within capacity, lower levels may overflow.
- `cost_of_delay` divides delay by duration, rounded to 2 decimals.

## Tests check

A known score, rounding, every validation, descending order, tie-break by name, score added to rows, MoSCoW buckets, Must overflow, allowed Should overflow, unknown levels, and cost of delay.

:::checklist
- The weights were agreed before scoring.
- I wrote a "not now, because" for the top rejected item.
- I can defend the reach number with data.
:::
