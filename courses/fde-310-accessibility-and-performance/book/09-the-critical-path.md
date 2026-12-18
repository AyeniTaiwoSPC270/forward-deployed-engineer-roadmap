# The critical rendering path

> Everything before first paint is a queue, and you control the order. Most slow pages are slow because the browser is waiting for something it did not need yet.

## What the browser does, in order

1. Fetch HTML, stream-parse it.
2. Discover CSS; CSS blocks rendering.
3. Discover synchronous JS; JS blocks parsing and may block rendering.
4. Build the render tree, lay out, paint.
5. Fetch images, fonts, and data referenced by what was painted, then repeat.

Each step can be interrupted by a discovery. The critical path is the longest chain of dependent fetches that must complete before the largest element appears. Your job is to make that chain short and to make the browser discover things early.

## The four levers

**Reduce the number of round trips.** Each is 100–300 ms on mobile. Inline the critical CSS, preconnect to origins you will need, and do not chain a fetch behind a parse.

**Make critical resources discoverable.** Anything referenced only from JavaScript is discovered late. Use `<link rel="preload">`, `<link rel="preconnect">`, and put the hero image in the HTML.

**Shrink the critical bytes.** Critical CSS under about 14 KB fits in the first TCP round trip. Above that, you have added a round trip for styling.

**Defer what is not critical.** Non-critical CSS, below-the-fold components, analytics, chat widgets: load after the page is usable.

## Critical CSS, concretely

```html
<style>/* inlined: the subset of CSS needed to render above the fold */</style>
<link rel="preload" href="/app.css" as="style" onload="this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="/app.css"></noscript>
```

The build step extracts the above-the-fold rules (tools do this per route), inlines them, and loads the rest asynchronously. The caution: hand-maintained critical CSS drifts and produces flashes of unstyled content. Automate the extraction or accept a single small stylesheet for the whole app — with modern gzip and a lean design system, one 20 KB stylesheet is often better than a fragile split.

## JavaScript and the parse

A synchronous `<script>` in the head stops parsing until it is fetched and executed, which is why it is the worst possible default:

- `defer` — fetch in parallel, execute after parsing, in order. Correct for application code.
- `async` — fetch in parallel, execute as soon as it arrives, order undefined. Correct for independent third parties, dangerous for app code.
- `type="module"` — deferred by default.

The render-blocking audit: view source, list everything in `<head>`, and ask of each item "would the page be wrong without this before first paint?" The answer is yes for critical CSS, no for almost everything else.

## Fonts

Fonts are the classic invisible delay: text is either invisible while the font loads (`font-display: block`), or it flashes in a fallback (`swap`). The practical setup:

```css
@font-face {
  font-family: 'Inter';
  src: url('/fonts/inter-var.woff2') format('woff2');
  font-display: swap;
  unicode-range: U+0000-00FF, U+0131, U+2000-206F;
}
```

- **Subset** to the languages you support. A full Latin-extended font is often 3× the bytes you need.
- **Preload** the one font used above the fold; never preload four weights.
- **Variable fonts** replace multiple weights with one file, but a variable font with a huge axis range can be larger than two static weights. Measure.
- **Match the fallback metrics** (`size-adjust`, `ascent-override`) so `swap` does not cause layout shift — the main source of CLS on text-heavy pages.

## Images: the largest single win

Three decisions per image:

**Format.** AVIF, then WebP, then JPEG. AVIF is typically 30–50% smaller than JPEG at equal quality.

**Dimensions.** Serve the size needed. `srcset` with widths, `sizes` with the layout's real breakpoints:

```html
<img src="/hero-800.avif"
     srcset="/hero-400.avif 400w, /hero-800.avif 800w, /hero-1600.avif 1600w"
     sizes="(max-width: 600px) 100vw, 50vw"
     width="800" height="450" alt="..." loading="eager" fetchpriority="high">
```

**Priority.** The LCP image should be `eager` with `fetchpriority="high"` and ideally preloaded. Everything below the fold gets `loading="lazy"`. Lazy-loading the hero is a common and severe self-inflicted wound: it delays the element that defines LCP.

Explicit `width` and `height` (or `aspect-ratio`) prevents layout shift and is the cheapest CLS fix available.

## Data fetching on the critical path

Server-rendering the first view removes a client request from the critical path entirely. Where that is not possible:

- **Start the request as early as possible** — in the HTML via a preload with `as="fetch"`, or in a server component.
- **Avoid request waterfalls:** a page that fetches a user, then their orders, then their invoices, has three serialised round trips. Batch or parallelise.
- **Stream** the response so the shell renders before the data arrives, and mark slow regions with Suspense boundaries.
- **Cache aggressively at the edge** for content that is not personalised.

## A worked before/after

A dashboard page, mid-range Android, Slow 4G:

| Stage | Before | After |
|---|---|---|
| HTML TTFB | 180 ms | 180 ms |
| Critical CSS (render-blocking) | 2 round trips, 240 KB | inlined 11 KB, 0 extra trips |
| Font (2 weights, preloaded) | discovered after JS, 400 ms late | preloaded, subset, 28 KB |
| Hero image (unoptimised PNG) | 1.4 MB, lazy-loaded | AVIF 180 KB, eager, priority high |
| JS bundle | 640 KB, blocking | 210 KB, deferred, route-split |
| **LCP** | **5.8 s** | **1.9 s** |

Nothing in that table required an architectural change. It required knowing the order the browser does things.

## The audit routine

Ten minutes per page:

1. Open the network panel, throttled, cache disabled.
2. Sort by start time. Find the first paint and the LCP element.
3. List everything that starts before first paint and ask whether it must.
4. List everything that starts late but was needed early (fonts, hero, data) and mark it for preload.
5. Note the size of the three largest resources.

Do it on the page that matters most, every quarter. It is the highest-return ten minutes in front-end performance work.

:::practice "Cut a critical path in half"
1. Pick a page with an LCP over 3 seconds on a throttled profile.
2. Record the waterfall and mark the critical chain.
3. Apply the four levers: fewer round trips, earlier discovery, smaller critical bytes, deferred non-critical work.
4. Re-measure with the same profile, three runs, and record both medians.
5. Add a guard so the regression cannot return: a size limit, a preload in the template, a lint rule.
:::

:::resources
WATCH | Critical rendering path, preload, and render-blocking resources (search: critical rendering path optimize web performance) | https://www.youtube.com/results?search_query=critical+rendering+path+optimize+render+blocking+preload | trace one page's waterfall
READ | the chapter once more after the video | — | find the lazy-loaded hero image
:::

:::checklist
- The critical chain is identified, and its round trips counted.
- Critical CSS is inlined or small; non-critical CSS is deferred.
- Fonts are subset, preloaded once, and metric-matched to the fallback.
- The LCP image is eager, priority-high, correctly sized, and dimensioned.
- Data for the first view is server-rendered, preloaded, or parallelised.
