# Accessibility: the parts that are testable

> Accessibility is not a moral add-on or a compliance checkbox. It is the set of constraints that make an interface work with a keyboard, a screen reader, a zoomed viewport and a slow connection — which is most of your users, some of the time.

Accessibility (a11y) has a reputation for being vague and enormous. In practice, a small number of rules catch most real problems, and most of those rules are mechanical enough to test. This chapter is those rules, plus the maths you can automate.

## The four failure modes

1. **Not reachable.** A control that only works with a mouse.
2. **Not announced.** A control with no accessible name, or content in the wrong order.
3. **Not perceivable.** Text with insufficient contrast, or meaning carried only by colour.
4. **Not operable.** Focus lost, no visible focus ring, motion that cannot be stopped.

Each maps to a check, and the checks can be run on any page.

## Keyboard: the non-negotiables

Every interactive element must be reachable with Tab, activated with Enter or Space, and show where focus is.

- Native elements give this for free. That is the argument for `<button>` over `<div>` in one sentence.
- `tabindex="0"` adds a custom element to the tab order; `tabindex="-1"` makes it focusable only by script (correct for a dialog container or a skip-link target); positive values reorder the page and should not be used.
- **Focus management:** opening a dialog moves focus into it, closing returns focus to the trigger. A single-page navigation moves focus to the new `h1`.
- **Skip link:** the first tabbable element on a content-heavy page, jumping to `<main>`.

```html
<a class="skip" href="#main">Skip to content</a>
<main id="main" tabindex="-1">…</main>
```

A skip link that is `display: none` until focused is fine; `visibility: hidden` also works; `display: none` on the focused state does not, because the element cannot be focused. The standard pattern is off-screen positioning plus `:focus` restoring it.

## Names, roles, values

Every control exposes three things to the accessibility tree: **role**, **name**, **value**. The name comes from, in order of preference:

1. `<label for>`, or wrapping `<label>`;
2. `aria-labelledby="id"` referencing existing text;
3. `aria-label="…"` for text that has no visible equivalent;
4. the element's own content (a button's text).

Rules that follow:

- An icon-only button needs `aria-label="Search"`.
- A `div` with `role="button"` is a promise you have to keep (keyboard, disabled state, focus) — so do not make the promise.
- `aria-hidden="true"` removes an element from the accessibility tree; never put it on the only copy of a name.
- Decorative images get `alt=""`; icon fonts and SVGs get `aria-hidden="true"`.

## Contrast, and the arithmetic

WCAG contrast ratio:

```
L = 0.2126·R + 0.7152·G + 0.0722·B      (linearised channels)
ratio = (L_light + 0.05) / (L_dark + 0.05)
```

Channels are linearised first: `c/12.92` if `c ≤ 0.03928`, else `((c + 0.055)/1.055)^2.4`, where `c` is the 0–1 sRGB value. Then:

| Text | Minimum ratio |
|---|---|
| normal text (< 24 px, or < 18.66 px bold) | 4.5 : 1 |
| large text (≥ 24 px, or ≥ 18.66 px bold) | 3 : 1 |
| UI components and focus indicators | 3 : 1 |

`#767676` on white is 4.54 : 1 — the classic "just passes" grey. `#777` on white is 4.48 : 1 — just fails. That is how narrow the margin is, and why "it looks fine" is not a measurement.

## Zoom, reflow and motion

- Text must remain usable at 200% zoom without loss of content.
- Content must reflow at 320 CSS px wide without horizontal scrolling (except for genuinely two-dimensional content like a data table or map).
- `prefers-reduced-motion` must be respected for anything larger than a fade.

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
```

## Automating the audit

The lab in this part of the course builds an auditor. The checks it can do without judgement:

| Check | How |
|---|---|
| every `<img>` has `alt` | parse the DOM, look for the attribute |
| every input has a label | `id` matched by a `label[for]`, or a wrapping label, or `aria-label` |
| one `<main>`, one `<h1>` | count nodes |
| heading levels do not skip | walk the document order of `h1`…`h6` |
| `html` has `lang` | attribute check |
| link text is not "click here" | text content check |
| contrast of declared colour pairs | the formula above |

Each is a rule with a name you can put in a review. None requires a browser extension, and together they catch the majority of what an audit would flag.

:::box green "The five-minute accessibility pass"
Tab through the page; every control reachable and visible when focused. Zoom to 200%; nothing lost. Turn off CSS; reading order still sensible. Run the contrast formula on the main text. Check every image's `alt` and every input's label. That is most of it.
:::

:::practice "Audit a real page, then fix it"
1. Run the five-minute pass on a page you own. Write down each failure with the rule it breaks.
2. Compute the contrast ratio of your body text and your placeholder text. Which fails?
3. Find a dialog in any library you use. Where does focus go on open, on close, and after a validation error?
4. Add a skip link and confirm it appears on first Tab and moves focus into `main`.
:::

Accessibility is a quality attribute like performance: it is cheap when designed in and expensive when retrofitted. The rules above are the design.

:::resources
WATCH | Accessibility: the parts that are testable — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+accessibility+parts+testable | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
