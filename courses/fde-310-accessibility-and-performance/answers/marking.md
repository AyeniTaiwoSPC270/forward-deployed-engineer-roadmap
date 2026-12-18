# Marking guide — E10

100 marks · pass 70. Section A 25, B 25, C 25, D 25.

## Bands

| Band | Mark | Descriptor |
|---|---|---|
| Distinction | 85–100 | Fix plan ordered by user risk with tests that prove each fix; names the field-versus-lab distinction unprompted; cache policy distinguishes personalised data. |
| Merit | 70–84 | Correct criteria and fixes, one missing acceptance test or a vague performance cause. |
| Pass | 55–69 | Recognises obvious defects; fixes are "add ARIA" without roles or states; budget has no CI enforcement. |
| Fail | below 55 | Treats accessibility as alt text only; confuses lab score with field performance; caches private data publicly. |

## Section A

- **A1** 1 mark per principle + criterion pairing, 1 for a coherent explanation. A principle with no testable criterion: 0.5.
- **A2** 3 for the three native behaviours, 2 for the accessibility-tree explanation.
- **A3** 2 for purpose, 1 for `outline:none` consequence, 2 for `:focus-visible`.
- **A4** 2 per example with a structural fix. A colour change alone is not a structural fix.
- **A5** 1 per definition, 2 for correct thresholds.
- **A6** 2 for the four directives, 2 for the two correct choices, 1 for why.

## Section B

- **B1** 2 for each luminance, 2 for each ratio, 1 for the AA conclusion. A ratio derived without showing luminance: 3 max.
- **B2** 1 per defect, max 5. Accept any five of the six. `no_h1` and `heading_skip` are distinct; listing only one loses a mark.
- **B3** 2 for p75 = 3100, 2 for p95 = 5200, 1 for the rating. An interpolated percentile is acceptable if the method is stated.
- **B4** 1 per row for cacheable + lifetime, 1 for two credible risks. Marking `private` as CDN-cacheable loses the row.
- **B5** 3 for the three ratings, 1 for overall, 1 for a justified first fix. Naming a fix without the metric it improves: 0.5.

## Section C

Each 5: 2 cause, 1 impact, 2 fix. "Add ARIA" without a role, name, or state earns at most 1 for the fix.

- **C1** Must mention keyboard handlers and focus management, or a native select.
- **C2** Must mention association (`aria-describedby`) and announcement (live region/summary), not just "make the error text visible".
- **C3** Must distinguish lab from field; fix must prioritise RUM at p75.
- **C4** Must name the leak as a security incident and fix the header plus the cache key. "Clear the cache" alone: 2.
- **C5** Must mention intrinsic dimensions/reserved space and not lazy-loading the hero.

## Section D

- **D1** 10: seven fixes with criterion/metric (3), user impact (2), concrete change (3), acceptance test (2). Order justified by task completion: +1. A plan ordered by effort caps at 7.
- **D2** 8: keyboard 2, screen reader 2 (script with expected announcements), zoom/reflow 1, reduced motion 1, throttled measurement 2. "Test with a screen reader" with no script: 1.
- **D3** 7: metrics and thresholds 2, CI enforcement 1, images/fonts 1, three cache policies 2, trade-off 1. A budget with no enforcement caps at 5.

## Oral defence (separate 15%)

Fifteen minutes: the candidate demonstrates one keyboard flow, one screen-reader announcement, and one field-versus-lab comparison, then defends the first fix in their plan. Full marks require a live demonstration and an honest statement of what was not fixed.

## Integrity

Closed book. The audit in D may use the lab tools conceptually but must be written for this checkout page with its specific defects and numbers. A generic WCAG checklist with no ordering or tests scores at most 12/25 in D.
