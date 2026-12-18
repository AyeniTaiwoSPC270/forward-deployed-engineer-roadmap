# FDE-200 Examination — model answers

**Marker's copy. 100 marks. Pass 70.**

> Numbers must be exact. Reasoning marks are separate from value marks; a correct value with no reason earns at most half.

## Section A — Short answers (20 marks, 2 each)

**A1 (2).** `#nav .item a:hover` → `(1, 2, 1)`; `.item a` → `(0, 1, 1)`. One mark each.

**A2 (2).** `372`. Visible = 300 + 24·2 + 2·2 = 352; occupied = 352 + 10 + 10 = 372. One mark for 352 with the right components, one for the margins.

**A3 (2).** `24px`: adjacent vertical margins collapse to the larger. One mark for the value, one for the rule.

**A4 (2).** Any two: a link is focusable and activates with Enter; it exposes the destination to assistive technology; the context menu offers "open in new tab"; crawlers follow it; and it works without JavaScript. One mark each.

**A5 (2).** `no-cache` may store the response but must revalidate before reuse; `no-store` must not store it at all (no bytes kept on disk). One mark each; "no-cache means do not cache" earns 0 for the first.

**A6 (2).** Card capture → button listener → card bubble. All three in order; partial order earns 0 unless the phase order is right.

**A7 (2).** The accessible name is "Close dialog", from `aria-label`. The SVG alone has no text, so without the label the button would be announced as "button" with no name. One mark for the name, one for the reasoning.

**A8 (2).** The stored response is stale (`age 90 > max-age 60`), so the browser sends a conditional request with `If-None-Match: "v1"`; if unchanged, the server returns `304 Not Modified` and the browser reuses the body. One mark for revalidation, one for the 304/reuse.

**A9 (2).** Largest Contentful Paint: when the largest text block or image in the viewport becomes visible. Causes: slow server/TTFB and render-blocking resources; or a large/late-discovered image. One mark for the definition, one for two causes.

**A10 (2).** 401: the request has no valid authentication — identify yourself. 403: the identity is known and is not allowed. One mark each; swapping them earns 0.

## Section B — Read the code (25 marks)

**B1 (9).**

1. `p` `(0,0,1)`; `.note` `(0,1,0)`; `#intro` `(1,0,0)`; `p.note` `(0,1,1)`; the second `p` also `(0,0,1)`. (3)
2. **red** — `#intro` has the highest specificity. (3)
3. **purple** (`p.note`, `(0,1,1)`), because it beats `.note` `(0,1,0)` and the two `p` rules `(0,0,1)`. (3)

**B2 (9).** Three marks each: defect, explanation, corrected markup.

1. The email input has no label; a placeholder is not an accessible name and disappears on typing. Fix: `<label for="email">Email</label><input id="email" type="email" name="email">`.
2. The reference input has no label at all. Fix: add `id="reference"` and `<label for="reference">Reference</label>`.
3. The image has no `alt`. Fix: `<img src="/help.png" alt="Help">` (or `alt=""` if decorative).

**B3 (7).**

1. Listeners are added to each new button, so the handler must be re-attached for every row and cannot be removed reliably; with many rows it is many listeners. Delegate on the list: `list.addEventListener("click", e => { const b = e.target.closest("button[data-action='delete']"); if (!b) return; remove(b.dataset.id); })`. (4: problem 2, delegation code 2)
2. `innerHTML` parses the string, so a user-supplied value can inject markup or scripts; and insertAdjacent `innerHTML` on a row rebuilt each time replaces nodes, which loses focus and any listeners inside. Use `textContent` for data and create elements explicitly. (3)

## Section C — Diagnose (25 marks)

**C1 (8).** Under `content-box`, `width: 100%` sets the **content** width, and the 24 px padding on each side is added outside it: 100% + 48 px, which is the overflow. Fixes: (a) `* { box-sizing: border-box }` (or `.card { box-sizing: border-box }`), so padding is inside the 100%; (b) `width: auto` (a block fills its container and padding is inside the used width), or `max-width: 100%` combined with `box-sizing: border-box`. Marks: cause 4, each fix 2.

**C2 (9).** Flex items have `min-width: auto` by default, which resolves to the content's min-content size; `flex: 1` sets the base to 0 but cannot shrink below that minimum, so a long unbreakable string sets the floor and the row overflows. Fix: `.row .body { min-width: 0; }` (or `overflow: hidden` / `overflow-wrap: anywhere` on the text). Marks: cause 5, fix 2, reason 2.

**C3 (8).** Two causes: `addEventListener` adds a new listener on every `open()`, so the second open has two; and the delegated handler on `#modal` also matches the click, so the action runs twice even with one direct listener. Fix: use one delegated handler (on `#modal`, filtered by `closest("[data-close]")`), or register the direct listener once outside `open()` and remove it on close; never both. Marks: duplicate listener 3, delegated double-handling 3, corrected approach 2.

## Section D — Write code (20 marks)

**D1 (12).**

```js
function channel(v) {
  const c = v / 255;
  return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
}

function luminance(hex) {
  const m = /^#([0-9a-f]{6})$/i.exec(hex);
  if (!m) throw new Error(`bad colour: ${hex}`);
  const n = parseInt(m[1], 16);
  const r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
  return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
}

function contrast(fg, bg) {
  const a = luminance(fg), b = luminance(bg);
  const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
  return {
    ratio: Math.round(ratio * 100) / 100,
    passesNormal: ratio >= 4.5,
    passesLarge: ratio >= 3,
  };
}
```

Thresholds: **4.5 : 1** for normal text, **3 : 1** for large text (≥ 24 px, or ≥ 18.66 px bold). Marks: linearisation 4, luminance 3, ratio and ordering 3, thresholds and return shape 2.

**D2 (8).**

```js
list.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-action='delete']");
  if (!button || !list.contains(button)) return;
  remove(button.dataset.id);
});
```

Marks: delegation on the container 3, `closest` on `event.target` 2, guard for clicks elsewhere 2, works for later rows and no `stopPropagation` 1.

## Section E — Judgement (10 marks)

**E1 (5).** In impact order: (1) defer or remove the analytics script — it blocks parsing and often costs more than the CSS; (2) inline or trim the render-blocking CSS; (3) resize and convert the hero to AVIF/WebP with `width`/`height`, `preload` and `fetchpriority="high"`. Measure LCP and the waterfall after each, on a throttled mobile profile. *Marks:* three ordered changes (3), measurement per step (1), one sentence on why the order (1).

**E2 (5).** Removing focus outlines makes keyboard navigation unusable for sighted keyboard users — they cannot see where they are, and WCAG requires a visible focus indicator. Accept instead: a custom focus style with sufficient contrast (e.g. `:focus-visible` outline of 2–3 px at ≥ 3 : 1), and `:focus-visible` so mouse users do not see it. Prove it by tabbing through the page and checking the indicator is visible on every interactive element (plus a contrast measurement). *Marks:* consequence (2), two acceptable changes (2), the check (1).

---

**End of model answers.** Distribution: A 20, B 25, C 25, D 20, E 10. Pass 70.
