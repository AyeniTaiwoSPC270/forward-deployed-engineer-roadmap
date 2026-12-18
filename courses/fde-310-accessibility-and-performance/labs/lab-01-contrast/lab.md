# Lab 1 — Contrast

**3 hours · 22 hidden tests · pass 70**

Build `contrast.py`: hex parsing, relative luminance, WCAG contrast ratio, pass/fail at AA and AAA, alpha blending, and a batch audit.

## Interface

```python
def parse_hex(color) -> tuple[int, int, int]
def luminance(color) -> float
def ratio(foreground, background) -> float
def passes(foreground, background, large=False, level="AA") -> bool
def blend(foreground, background, alpha) -> str
def audit(pairs, large=False) -> list[dict]
```

## Rules

- Accept `#rgb`, `#rrggbb`, with or without `#`. Reject bad length and non-hex.
- Luminance uses the sRGB linearisation: `c/12.92` below 0.03928, else `((c+0.055)/1.055)**2.4`, weighted 0.2126/0.7152/0.0722.
- `ratio` is `(L1+0.05)/(L2+0.05)` with the lighter first; black on white is 21.
- Thresholds: AA normal 4.5, AA large 3.0, AAA normal 7.0, AAA large 4.5. Bad level or non-bool `large` raises.
- `blend` mixes channels in sRGB space, alpha in [0, 1], returns lowercase `#rrggbb`.
- `audit` returns `foreground`, `background`, `ratio` (2 dp), `pass`.

## Tests check

Hex forms, rejects, luminance endpoints, symmetry, identical colours, the 4.54 grey boundary, AA/AAA boundaries, large mode, blending, audit output, and non-list rejection.

:::checklist
- I computed the ratio by hand for one grey.
- I checked hover, focus, and disabled states.
- I did not use colour as the only signal.
:::
