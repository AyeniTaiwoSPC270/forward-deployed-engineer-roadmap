# How this lab manual works

## What you are building

Four standard-library modules that turn accessibility and performance from opinions into checks. Each corresponds to a defect you can find in a real page this week.

- **Lab 1 — Contrast.** WCAG luminance and ratio, AA/AAA boundaries, alpha blending.
- **Lab 2 — Semantic audit.** Headings, alt text, button names, input labels, div buttons.
- **Lab 3 — Performance budget.** Percentiles, Core Web Vitals ratings, budget breaches.
- **Lab 4 — Cache policy.** `Cache-Control` parsing, freshness, ETags, unsafe combinations.

85 hidden tests across the four. All offline, all deterministic.

## The rules

1. **Fixed interface.** Exact names and signatures in each `lab.md`; the hidden tests import your module.
2. **Validate at the boundary.** Bad input raises `ValueError` naming the argument. Booleans are not numbers.
3. **Test on real material.** After the suite passes, run each tool on a real page or a real response header. A contrast checker that has never checked a real design has not been used.
4. **No browser automation.** These labs parse strings and compute; the manual checks are yours to perform with a keyboard and a screen reader.
5. **Do not edit the tests.** Build in `solution/`, copy to `submission/`.

## Running

```bash
rm -rf submission && cp -r solution submission
python -m pytest tests/ -q -p no:cacheprovider
```

## Marking

| Component | Weight | Evidence |
|---|---|---|
| Hidden tests | 40% | All green is full marks; 70% passes |
| Audit report | 25% | One real page: contrast table, semantic findings, budget numbers |
| Manual drill | 15% | Keyboard-only walkthrough and a screen-reader session, with notes |
| Fix and retest | 10% | One defect fixed and the check that proves it |
| Public artefact | 10% | One tool published with a README |

## What "done" looks like

- Tests green.
- One real page audited with all four tools and one defect fixed.
- You completed a task with the keyboard only and with a screen reader.
- A performance budget exists for one route and fails the build when exceeded.
- You can explain a cache header decision to a client without hand-waving.
