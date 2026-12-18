# Performance: the critical path and the budget

> Users do not experience your average. They experience the first second, the largest image, and every shift of the layout while they are trying to click.

Web performance is measurable, and the measurements have names. This chapter is the three metrics that matter, the resource pipeline that produces them, and the budget that keeps them honest.

## The three numbers

| Metric | Measures | Good |
|---|---|---|
| **LCP** — Largest Contentful Paint | when the main content is visible | ≤ 2.5 s |
| **INP** — Interaction to Next Paint | responsiveness: worst interaction latency | ≤ 200 ms |
| **CLS** — Cumulative Layout Shift | visual stability | ≤ 0.1 |

They correspond to the three complaints users make: "slow to show", "unresponsive", "it jumped". Measure them on a mid-range phone over a throttled connection, not on your laptop.

## What makes LCP slow

LCP is the largest text block or image in the viewport. It waits for:

1. **TTFB** — server or network latency.
2. **Render-blocking resources** — CSS in `<head>`, synchronous scripts.
3. **The resource itself** — a hero image that is 4 MB, or one that is discovered late (set by JS, or lazy-loaded above the fold).

The fixes, in order of impact: serve HTML fast, inline critical CSS or ship less of it, `preload` the hero image, give it `width`/`height` and `fetchpriority="high"`, and do not lazy-load anything above the fold.

```html
<link rel="preload" as="image" href="/hero.avif" fetchpriority="high">
<img src="/hero.avif" width="1200" height="600" alt="…">
```

## What makes INP slow

Long tasks on the main thread. The main thread runs JavaScript, style, layout and paint; a 300 ms handler delays the next paint by at least 300 ms. Culprits: big synchronous loops, heavy re-renders, third-party scripts, and `scroll` handlers doing layout reads.

Fixes: break work into chunks (`scheduler.yield()` or `setTimeout`), move heavy computation to a Web Worker, debounce input, and use `content-visibility: auto` for offscreen sections.

## What makes CLS bad

Anything inserted above existing content without reserved space: images without dimensions, ads, cookie banners, web fonts swapping with different metrics, async content.

```css
img { aspect-ratio: 16 / 9; }
```

`font-display: swap` improves text visibility but can shift layout when the font arrives. `size-adjust` or a matched fallback font reduces it; reserving height is the robust fix.

## The critical path

For a first load, the browser must: fetch HTML → parse → fetch CSS (blocking) → fetch fonts (blocking text render) → fetch and execute blocking JS → paint. Every render-blocking item is additive latency.

```
HTML 200 ms → CSS 150 ms → font 120 ms → paint
```

The goals: fewer blocking requests, smaller bytes, earlier discovery.

- Inline the critical CSS (above-the-fold) and load the rest asynchronously.
- `defer` all scripts; `module` scripts defer by default.
- `preconnect` to third-party origins you will use, `dns-prefetch` if you might.
- Compress: Brotli for text, AVIF/WebP for images, and correct `Cache-Control`.

## Measuring

```js
new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    console.log(entry.name, entry.startTime, entry.element);
  }
}).observe({ type: "largest-contentful-paint", buffered: true });
```

In practice: Lighthouse for a lab score, the Performance panel for a trace, and field data (Real User Monitoring) for the truth. Lab scores are optimistic; field data is what users get.

## The budget

A performance budget is a number agreed before the work, enforced in CI:

| Resource | Budget |
|---|---|
| HTML | 30 KB compressed |
| CSS | 50 KB compressed |
| JS (initial) | 150 KB compressed |
| Images (above fold) | 200 KB |
| LCP (p75, mobile) | 2.5 s |
| CLS (p75) | 0.1 |

Budgets work because they make trade-offs explicit: adding a 90 KB charting library is no longer "just a dependency", it is 60% of the JavaScript budget.

:::box "The four questions before optimising"
1. Which metric is bad — LCP, INP or CLS?
2. What is the p75 on a mid-range phone, not the median on your laptop?
3. Which request or task is responsible? (Network panel, Performance trace, long-task attribution.)
4. What will you remove, not add?
:::

:::practice "Measure one page, then improve one number"
1. Run Lighthouse on a page you own, mobile, throttled. Record LCP, INP, CLS, and the three largest resources.
2. Preload the LCP image and remove one render-blocking request. Re-measure and record the delta.
3. Add `width`/`height` to every image and re-measure CLS.
4. Write a budget for the project in the table's format and check the current build against it.
:::

Performance is a product feature with numbers attached. Pick the metric, find the responsible byte, remove it, and keep the budget in CI so the next feature pays its way.

:::resources
WATCH | Performance: the critical path and the budget — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+performance+critical+path+budget | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
