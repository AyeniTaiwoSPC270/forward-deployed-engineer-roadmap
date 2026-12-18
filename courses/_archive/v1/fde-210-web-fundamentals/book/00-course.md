# Web Fundamentals: HTML, CSS, JavaScript

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 3 (72 hours) |
| **Weeks** | 27–32 · 24 May – 4 Jul 2027 |
| **Prerequisites** | FDE-120 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

Every tool an FDE ships ends up with a screen: an admin panel, a status page, a review UI for a data pipeline. You are not becoming a designer, but you must be able to build a clean, responsive, accessible page from scratch and debug the browser's side of a failed request. That is the entire brief.

## Learning outcomes

1. Write semantic HTML that a screen reader can navigate.
2. Build responsive layouts with Flexbox and Grid — no framework.
3. Use the DOM API to read, create and update elements from JavaScript.
4. Fetch JSON from an API, handle loading/error states, and render the result.
5. Read the Network and Console tabs to diagnose a broken request (CORS, 404, 500, bad JSON).
6. Meet WCAG basics: contrast, focus states, labels, keyboard navigation.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **27** | Semantic HTML, forms, accessibility basics | MDN **Learn HTML** (developer.mozilla.org) | — |
| **28** | CSS: box model, Flexbox, Grid, responsive | MDN **Learn CSS** · Flexbox Froggy · Grid Garden | `A1` |
| **29** | JavaScript: types, functions, arrays, objects | javascript.info **Part 1** ch. 1–6 | `L1` |
| **30** | DOM, events, forms, validation | javascript.info ch. 7–8 · MDN "Introduction to events" | `A2` |
| **31** | Fetch, async/await, JSON, error states | javascript.info ch. 11 · MDN "Using Fetch" | `Q1`, `E1` |
| **32** | Build week — interactive page | Chrome DevTools docs | `P1` |

**Deload week:** week 30 (6 hours).

## Method

- **Rebuild, don't copy.** After each tutorial, close it and rebuild the page from memory, then diff against the original.
- **DevTools always open.** Every page you read this month, inspect one element and one request.
- **No frameworks.** Using Tailwind or Bootstrap now hides the thing you're being tested on.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W28 | W28 Sun | Responsive 3-page static site (semantic, accessible, no CSS framework) |
| `L1` | Lab | 10 | W29 | W29 Wed | Timed 45-min: 6 small JS functions against a test suite |
| `A2` | Assignment | 20 | W30 | W30 Sun | Form with client-side validation + accessible error messages |
| `Q1` | Quiz | 10 | W31 | W31 Fri | 12 questions: HTML semantics, CSS layout, JS basics |
| `E1` | Exam | 15 | W31 | W31 Fri | 60 min practical: fix a broken page (layout + 2 JS bugs) |
| `P1` | Project | 25 | W30 | W32 Sun | **`opsboard-lite`** — ticket list UI fetching from a mocked JSON API, with filters, loading and error states |
| | | **100** | | | |

## Auto-graded tests

`tests/` runs DOM tests (jsdom) for `L1`, `A2` and the data layer of `P1`:

```bash
npm install && npm test
```

Visual and accessibility criteria are graded by rubric in the briefs in this volume.

## Passing criteria

- ≥70/100, **and**
- `P1` passes a keyboard-only walkthrough (tab to every control, no traps), **and**
- zero `console.error` on the happy path.

## Portfolio artefact

**`opsboard-lite`** — the front end of what becomes OpsBoard in FDE-230. Keeping one product across courses makes the portfolio read as a product, not a pile of homework.

## Next

`FDE-220 Frontend Engineering: React + TypeScript` — week 33.
