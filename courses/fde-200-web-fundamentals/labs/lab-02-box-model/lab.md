# Lab 2 — The box model, measured

**4 hours · 20 hidden tests · pass 70**

## Goal

Build `boxes.py`: occupied widths for a row of boxes, and the height of a column with vertical margin collapsing. It is the arithmetic from chapter 6, with `box-sizing` and collapsing as the test suite.

## Required interface

```
python boxes.py <input.json>
```

```json
{"container": 800, "box_sizing": "content-box",
 "row": [{"width": 400, "padding": 20, "border": 2, "margin_left": 0, "margin_right": 0}],
 "column": [{"height": 40, "margin_top": 10, "margin_bottom": 16}]}
```

Output: `{"widths": [444], "total": 444, "overflow": false, "gaps": [], "height": 50}`.

- `widths[i]` is the occupied width: visible width plus horizontal margins.
- `overflow` is `total > container`.
- `gaps[i]` is the collapsed margin between column items `i` and `i+1`.
- `height` = first top margin + heights + collapsed gaps; the last bottom margin collapses out of the container.

## Rules

- Collapsing: two non-negative → larger; two negative → more negative; mixed → the sum.
- `border-box`: `width` is the visible width; a width below padding + border is an input error.
- Only vertical margins collapse; horizontal margins add.
- Exit `0` ok, `64` usage, `65` bad input; one JSON object on stdout.

## Errors

Missing arguments → 64. Missing `container`, negative width/padding/border, bad `box_sizing`, border-box narrower than its padding and border, non-numeric margin → 65.

## Acceptance criteria

1. `content-box` adds padding and border on both sides; `border-box` does not.
2. `overflow` true exactly when occupied widths exceed the container.
3. Gaps: 16/24 → 24; 24/24 → 24; 24/−8 → 16; −8/−20 → −20.
4. Height includes the first top margin and the collapsed gaps, excludes the last bottom margin.
5. Empty row/column → zeros and empty lists.
6. Exit codes exact.

## Marking

Widths 30 · overflow 10 · collapsing 30 · height 20 · validation 10.

## Hint ladder

1. One `occupied(box, sizing)` function; map the row over it.
2. Read `box_sizing` once at the top.
3. Write `collapse(a, b)` with three cases before the loop.
4. Height: start with the first top margin, then add `collapse(prev_bottom, top) + height`.
5. Keep exact arithmetic; round only the report.
6. Handle the empty column before indexing.

## Fixtures

`fixtures/row.json` — three border-box cards in 1120 px; `fixtures/column.json` — three boxes with positive and zero gaps.

## Professional detail

"It overflows and I do not know why" becomes a number and a layer. The collapse rules are the ones people discover by accident; here they are explicit.
