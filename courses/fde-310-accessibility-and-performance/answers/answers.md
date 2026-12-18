# FDE-310 — Answer book

Model answers for E10. Arithmetic is shown; Section D is judged as a plan a client could execute.

---

## Section A — Concepts

### A1

- **Perceivable** — 1.4.3 Contrast (Minimum): 4.5:1 for normal text.
- **Operable** — 2.1.1 Keyboard: all functionality available from a keyboard.
- **Understandable** — 3.3.1 Error Identification: errors are described in text.
- **Robust** — 4.1.2 Name, Role, Value: every control exposes an accessible name and state.

### A2

A `div` has no role, no accessible name from its content, no keyboard activation (Enter/Space), and no focusability. A screen reader announces it as text, not a control. A native `<button>` provides: (1) the button role and name, (2) focusability in the tab order, (3) Enter/Space activation, plus disabled state and form submission semantics. Rebuilding those with ARIA and key handlers is more code and more ways to be wrong.

### A3

The focus indicator shows a keyboard user where they are; without it, they cannot tell which control will activate. `outline: none` removes the only visible signal and fails 2.4.7 (and 2.4.11/2.4.13 in WCAG 2.2 for appearance and contrast). `:focus-visible` lets you show the ring for keyboard focus while suppressing it for mouse clicks, so you can keep a strong indicator without an unwanted ring on every click.

### A4

- **Error state** shown only by a red border. Fix: add an icon, a text message, `aria-invalid`, and `aria-describedby`, and announce a summary.
- **Chart series** distinguished only by red/green lines. Fix: direct labels, distinct dash patterns or markers, and a legend that does not rely on hue.
- Also acceptable: required fields marked only with a red asterisk; fix with the word "Required" and the `required` attribute.

### A5

- **LCP** — when the largest content element becomes visible; good ≤ 2.5 s.
- **INP** — the latency of interactions across the visit, reported near the 98th percentile; good ≤ 200 ms.
- **CLS** — the sum of unexpected layout shift scores; good ≤ 0.1.

### A6

- `max-age` — freshness in any cache, including the browser.
- `s-maxage` — overrides `max-age` for shared caches (CDN).
- `no-cache` — may store, must revalidate before reuse.
- `no-store` — must not store at all.

Fingerprinted bundle: `public, max-age=31536000, immutable`. Personalised account page: `private, no-store` (or `private, no-cache` if revalidation is cheap and the data is not sensitive enough to forbid storage).

---

## Section B — Computation

### B1

`#767676`: each channel 118/255 = 0.4627. Linearised: ((0.4627+0.055)/1.055)^2.4 = (0.4907)^2.4 ≈ 0.1845. Luminance = 0.1845 (grey). White = 1.0.

Ratio = (1.0 + 0.05)/(0.1845 + 0.05) = 1.05/0.2345 ≈ **4.48**. At the commonly cited 4.54 with exact rounding; either way it is at the AA boundary and passes normal text (≥ 4.5) within rounding — state the computed value and note the boundary.

`#999999`: channel 153/255 = 0.6. Linearised = (0.655/1.055)^2.4 ≈ 0.3185. Ratio = 1.05/0.3685 ≈ **2.85**. Fails AA for normal text (needs 4.5) and fails large text (needs 3.0).

### B2

Any five:

1. `no_h1` — the page starts at `h2`, so there is no level-one heading.
2. `heading_skip:2->4` — jumps from h2 to h4.
3. `image_missing_alt` — the truck image has no `alt` attribute.
4. `input_missing_label` — the postcode input has a placeholder but no label or `aria-label`.
5. `button_missing_name` — the icon-only button has no text, `aria-label`, or `title`.
6. `div_button` — the order action is a div with `onclick`.

### B3

Sorted: 1800, 2100, 2400, 2600, 2900, 3100, 3400, 5200 (n = 8).

- p75: rank = ceil(0.75 × 8) = 6 → **3100 ms**, needs-improvement (good ≤ 2500, poor > 4000).
- p95: rank = ceil(0.95 × 8) = 8 → **5200 ms**, poor.
- Overall LCP: **needs-improvement** at p75, poor at the tail. Report both; the p95 is the risk.

### B4

| Header | Cacheable at CDN | Lifetime | Risk |
|---|---|---|---|
| `public, max-age=3600, immutable` | Yes | 3600 s | Safe only because the filename is fingerprinted; reusing the URL would pin stale code for an hour |
| `no-store` | No | 0 | None — correct for a sensitive PDF; costs origin load |
| `private, max-age=60` | No (shared) | 60 s in the browser | A CDN that ignores `private` leaks the profile; verify the configuration |
| `public, s-maxage=300, max-age=30` | Yes | 300 s | A price can be five minutes stale; purge on price change |
| `public, max-age=600, stale-while-revalidate=60` | Yes | 600 s (+60 s stale) | Serves a stale image for up to a minute while refreshing; acceptable for a category image |

### B5

- LCP 2.8 s: **needs-improvement** (good ≤ 2.5, poor > 4.0).
- INP 340 ms: **needs-improvement** (good ≤ 200, poor > 500).
- CLS 0.18: **needs-improvement** (good ≤ 0.1, poor > 0.25).
- Overall: **needs-improvement**.

First change: **reduce and defer JavaScript on the critical path** (code-split, remove unused dependencies, defer non-critical scripts). INP is 70% above the good threshold and is dominated by main-thread work; the same change usually improves LCP by freeing the main thread and reducing render-blocking. LCP is only 12% above its threshold and may also need an image/font fix, but JS is the larger, shared cause.

---

## Section C — Diagnosis

### C1

**Cause.** The dropdown implements only pointer events. There is no `keydown` handling for Enter/Space/arrows/Escape, no focus management, and the close-on-blur behaviour fights keyboard navigation.

**Impact.** Keyboard and switch users cannot operate the control at all; screen-reader users may not perceive the options or the expanded state.

**Fix.** Use a native `<select>` where possible. Otherwise implement the ARIA combobox/listbox pattern: focusable trigger with `aria-expanded`, arrow keys to move, Enter to select, Escape to close and restore focus, `aria-activedescendant` or roving `tabindex`, and visible focus on the active option. Test with keyboard only and a screen reader.

### C2

**Cause.** The error exists only as visual styling. There is no text associated with the field, no `aria-invalid`, no live announcement, and no summary, so a screen-reader user receives no feedback.

**Impact.** The user resubmits repeatedly, cannot tell which field failed, and may abandon the purchase.

**Fix.** Add a text error per field, `aria-invalid="true"`, and `aria-describedby` pointing at the message. Add an error summary at the top with links to each field, focus it on submit, and announce it with `role="alert"`. Keep the entered values. Test with a screen reader.

### C3

**Cause.** Lighthouse lab data is a single synthetic run on a fast profile; field data is the 75th percentile of real devices, networks, and geographies. A 98 lab score says the page is efficient under ideal conditions, not that users experience it as fast.

**Impact.** The team optimises for the score and misses the users who matter; mobile LCP stays at 4.6 s and conversion suffers.

**Fix.** Prioritise field data (RUM/CrUX) at p75 by device and connection. Use lab data to diagnose causes, then verify the fix in the field. Add a synthetic mobile-throttled check to CI so the lab profile is at least representative.

### C4

**Cause.** A personalised response is marked `public`, and the cache key is only the URL. Any shared cache may store it and serve it to the next requester.

**Impact.** A cross-account data leak — a security and privacy incident, not a performance bug.

**Fix.** Mark personalised responses `private, no-store` (or `private, no-cache` with a correct `Vary`), purge the affected objects immediately, audit cache keys for auth/tenant dimensions, and add a test that asserts the header on authenticated routes. Never cache an authorisation decision at the edge without a key that includes the user.

### C5

**Cause.** The hero image has no intrinsic dimensions, so the browser reserves no space; when the image loads, the layout shifts. Lazy-loading the hero also delays the largest paint.

**Impact.** Content moves under the user's finger, causing mis-taps and abandonment; CLS 0.28 is poor, and LCP worsens because the hero is deferred.

**Fix.** Set explicit `width`/`height` (or `aspect-ratio`) on the image container, do not lazy-load the hero (use `fetchpriority="high"`), serve a responsive `srcset` in AVIF/WebP, and reserve space for any dynamic content above it. Verify CLS in the field, not only in the lab.

---

## Section D — Audit and fix plan

### D1 — Prioritised fixes

| Priority | Defect | Criterion / metric | Change | Acceptance test |
|---|---|---|---|---|
| 1 | Card number has no label | 1.3.1, 3.3.2, 4.1.2 | Visible `<label for>`, correct `autocomplete="cc-number"`, `inputmode="numeric"` | Screen reader announces "Card number"; label persists while typing |
| 2 | Primary button is a div | 2.1.1, 4.1.2 | Replace with `<button type="submit">`, keep styling | Tab reaches it; Enter and Space activate; role announced as button |
| 3 | Errors are colour-only and unassociated | 1.4.1, 3.3.1, 4.1.3 | Text message, icon, `aria-invalid`, `aria-describedby`, error summary in `role="alert"` | Submit invalid form; focus moves to summary; each error is announced |
| 4 | Multiple h1s | 1.3.1, 2.4.6 | One h1 for the page, sections at h2 | Heading outline reads as a table of contents |
| 5 | 480 KB JS, LCP 4.2 s | LCP, INP | Code-split by route, defer non-critical JS, preload the hero, inline critical CSS | LCP ≤ 2.5 s at p75 on a throttled mid-range profile |
| 6 | CLS 0.22 | CLS | Set width/height or aspect-ratio on images and embeds; reserve ad/banner space | CLS ≤ 0.1 in field data over one week |
| 7 | 2000 px images | LCP, bytes | `srcset`/`sizes`, AVIF/WebP, compress, CDN transform | Mobile downloads ≤ 400 KB for the hero; visual check |

Order rationale: label and button defects block task completion for assistive-technology users (highest risk); error handling blocks recovery; heading structure is next; performance and image weight are conversion risks but do not make the task impossible.

### D2 — Manual verification

- **Keyboard walkthrough:** unplug the mouse; Tab from the top; record focus order, every visible focus ring, any trap, and whether the purchase completes. Record: step, expected focus, actual, defect id.
- **Screen reader:** NVDA + Firefox or VoiceOver + Safari. Script: hear the page title, navigate by headings to the card field, hear the label and required state, submit empty, hear the summary and the field error, correct it, complete. Record: announcement text and any missing name/state.
- **Zoom and reflow:** 200% zoom and 320 px width; check no horizontal scroll for content, no clipped text, no overlap. Record: viewport, element, failure.
- **Reduced motion:** enable `prefers-reduced-motion`; check that non-essential animation stops and nothing disappears. Record: animation, behaviour.
- **Throttled device:** Slow 4G, 4× CPU; record LCP, INP, CLS, JS bytes, and the first interaction. Compare with field p75.

### D3 — Budget and delivery policy

**CI budgets (per route, p75 field target):**

- LCP ≤ 2.5 s; INP ≤ 200 ms; CLS ≤ 0.1.
- Initial JS ≤ 170 KB compressed; total ≤ 1 MB on checkout.
- Lighthouse CI assertions on a pinned mobile profile; bundle-size check fails on any increase above 5%.
- A ratchet: budgets may tighten automatically; loosening requires a decision record.

**Images:** responsive `srcset`/`sizes`, AVIF with WebP/JPEG fallback, explicit dimensions, lazy-load below the fold, `fetchpriority="high"` on the hero, CDN resizing.

**Fonts:** subset to the required glyphs, `font-display: swap`, preload one critical face, no more than two weights, self-host or preconnect.

**Cache headers:**

- HTML: `no-cache` (revalidate) so asset references update.
- Fingerprinted assets: `public, max-age=31536000, immutable`.
- API: `private, no-store` for account data; `public, s-maxage=60` for non-personal catalogue data with purge on change.
- CDN: cache key excludes tracking parameters, includes locale/currency; purge by surrogate key on publish; `stale-if-error` for static assets.

**Trade-off to tell the client:** the checkout will ship less JavaScript and defer analytics and personalisation until after first interaction. Some above-the-fold content will be server-rendered rather than client-rendered, which costs a little engineering time and may delay a few non-critical widgets by a few hundred milliseconds. In exchange, LCP and INP improve for the majority of mobile users, and the page remains usable when third-party scripts are slow or blocked.
