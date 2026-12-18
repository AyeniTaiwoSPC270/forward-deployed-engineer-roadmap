# Lab 5 — Distribute flex space

**4 hours · 17 hidden tests · pass 70**

## Goal

Build `flex.py`: the flex sizing algorithm on one axis — base sizes, gaps, then grow or shrink the free space by the declared factors, with integer widths.

## Required interface

```
python flex.py <input.json>
```

```json
{"container": 600, "gap": 16, "items": [{"basis": 0, "grow": 1}, {"basis": 0, "grow": 1}]}
```

Output: `{"widths": [292, 292], "free": 584, "overflow": false, "mode": "grow"}`.

- `free = container − gap × (n−1) − Σbasis`.
- If free > 0 and Σgrow > 0: each width = basis + free × grow / Σgrow.
- If free < 0: each loses `|free| × (shrink×basis) / Σ(shrink×basis)`.
- Integer widths: floor each share, then give the remainder to the items with the largest fractional parts, ties to the left.
- `overflow` is true when the final widths and gaps exceed the container.

## Rules

- Missing `shrink` defaults to 1; missing `grow` defaults to 0; missing `basis` and `gap` default to 0.
- If all shrink weights are 0, widths stay at their basis and overflow may be true.
- Exit `0` ok, `64` usage, `65` bad input.

## Errors

Missing args → 64. Negative container/gap/basis, negative grow or shrink, non-numeric values, empty `items` → 65.

## Acceptance criteria

1. Two `grow: 1` items split 600 px evenly; 1:2 splits 300/600 at 900 px.
2. Gaps come out of the free space before distribution.
3. Shrink is weighted by `shrink × basis`; `shrink: 0` prevents shrinking.
4. Remainders go left: 10 px across three equal items is 4, 3, 3.
5. `mode` is `grow`, `shrink` or `none`, matching what happened.
6. Exit codes exact.

## Marking

Grow and gaps 30 · shrink 30 · integer remainders 15 · modes and overflow 10 · validation 15.

## Hint ladder

1. Compute `free` before touching the items.
2. Write one `distribute(total, weights)` helper and use it for grow and shrink.
3. Largest-remainder allocation: floor, then sort by fractional part descending, ties by index.
4. Shrink weight is `shrink × basis`, not `shrink`.
5. Mode: `grow` only when free > 0 **and** Σgrow > 0.
6. Defaults: `grow` 0, `shrink` 1 — they are not the same.

## Fixtures

`fixtures/two.json` — two equal items in 600 px with a 16 px gap.

## Professional detail

`flex: 1` is `1 1 0%`; `flex: auto` is `1 1 auto`. The difference is one basis value, and this lab is the arithmetic that proves it.
