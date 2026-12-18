# Speed that users can feel

> Performance is not a benchmark; it is what happens on a four-year-old phone on a train. Measure the three vitals, fix the largest one, and stop when the budget is met.

## The three numbers

**LCP — Largest Contentful Paint**: when the main content becomes visible. Target under 2.5 s. Usually an image, a hero, or a big block of text.

**INP — Interaction to Next Paint**: the delay between a click and the next frame showing the result. Target under 200 ms. Caused by long tasks on the main thread.

**CLS — Cumulative Layout Shift**: how much the page jumps while loading. Target under 0.1. Caused by images without dimensions, late fonts, and injected banners.

Everything else — TTFB, FCP, bundle size — is a means to these three.

## Measure before changing anything

**Lab**: Lighthouse or the Performance panel, on a throttled CPU (4×) and network (Slow 4G). Lab numbers are reproducible and not real.

**Field**: `web-vitals` reported from real users, segmented by device and connection.

```ts
import { onLCP, onINP, onCLS } from "web-vitals";
onLCP(send); onINP(send); onCLS(send);
```

Field data is the truth: a page that scores 98 in the lab can be slow for half the users on mid-range Android. Use lab to reproduce, field to prioritise.

## Fixing LCP

Order of impact:

1. **Serve the hero image properly**: correct size (`srcset`), modern format (AVIF/WebP), `fetchpriority="high"`, and no lazy loading on the LCP element. Lazily loading the hero is the most common self-inflicted LCP regression.
2. **Reduce TTFB**: CDN, caching, a faster server render.
3. **Preconnect** to the image and API origins.
4. **Inline critical CSS** or ship less CSS so first paint is not blocked.
5. **Defer non-critical JavaScript**: analytics, chat widgets, and tag managers should not be in the critical path.

```html
<img src="/hero-800.avif" srcset="/hero-400.avif 400w, /hero-800.avif 800w, /hero-1600.avif 1600w"
     sizes="100vw" width="800" height="450" fetchpriority="high" alt="...">
```

That one tag, done correctly, is often a two-second improvement.

## Fixing INP

Long tasks block the main thread, so the click waits behind them.

**Find them**: the Performance panel, or `PerformanceObserver` for `longtask` entries over 50 ms.

**Fix them**:

- **Break up work**: `scheduler.yield()` or `setTimeout(0)` between chunks of a large render.
- **Virtualise long lists**: render 20 rows, not 5,000.
- **Memoise expensive computations** with `useMemo`, and move them to a worker if they exceed ~50 ms.
- **Debounce input handlers** that filter or fetch per keystroke.
- **Avoid layout thrash**: batch reads (`offsetHeight`) then writes (styles), never interleaved.
- **`startTransition`** for non-urgent state updates, so typing stays responsive while a list re-renders.

```tsx
const [query, setQuery] = useState("");
const [results, setResults] = useState<Item[]>([]);
const onChange = (v: string) => {
  setQuery(v);                                   // urgent: the input
  startTransition(() => setResults(filter(v)));  // deferred: the list
};
```

## Fixing CLS

- **Width and height on every image and video**, or a CSS aspect ratio.
- **Reserve space for ads, embeds, and banners** rather than inserting them into flow.
- **`font-display: swap`** plus a fallback with similar metrics (`size-adjust`) so text does not reflow.
- **Do not insert content above existing content** after load — a "new version available" bar at the top is a CLS generator.

```css
.thumb { aspect-ratio: 16 / 9; width: 100%; object-fit: cover; }
```

## Loading strategy

The mental model is a budget, split by route and by moment.

- **First screen**: shell, critical CSS, LCP image, the JS for interactive parts.
- **On idle**: prefetch the next likely route, analytics, non-critical widgets.
- **On intent**: hover, focus, or viewport entry.
- **Never on the critical path**: chat widgets, A/B testing scripts, consent banners above the fold.

```tsx
useEffect(() => { const id = requestIdleCallback(() => import("./Analytics")); return () => cancelIdleCallback(id); }, []);
```

## A performance budget in CI

Numbers that fail a build are the only numbers that survive a deadline.

```json
{
  "budgets": [
    { "path": "/", "resourceSizes": [{ "resourceType": "script", "budget": 200 }] },
    { "path": "/", "resourceCounts": [{ "resourceType": "third-party", "budget": 5 }] }
  ]
}
```

Lighthouse CI or `bundlesize` in the pipeline, with a comment on the pull request when a budget is exceeded. A budget nobody enforces is a wish.

## React-specific costs

- **Re-rendering**: profile with the React DevTools flamegraph; fix with memo, stable props, and state placed close to where it is used.
- **Context**: a context whose value changes on every render re-renders every consumer. Split contexts by change frequency.
- **Lists without keys or with index keys**: correct keys prevent remounts.
- **Large dependency imports**: `import { debounce } from "lodash-es"` not `lodash`.
- **Suspense waterfalls**: nested data fetching that waits for parents. Start independent requests in parallel.

## What not to optimise

Do not memoise everything, do not add `useCallback` by reflex, and do not chase a perfect score. Optimise the LCP element, the longest task, and the biggest shift, then re-measure. A 100 in the lab with a 4 s LCP for real users is a failed optimisation.

:::practice "Make one page fast"
1. Record field or throttled lab vitals for the worst page.
2. Fix the LCP image: `srcset`, AVIF, priority, explicit size; measure again.
3. Find the longest task in the Performance panel and break it up.
4. Fix every layout shift, including the font swap.
5. Add a budget for JS size and third-party count to CI.
6. Compare before and after on a throttled profile, and write down both numbers.
:::

:::resources
WATCH | Speed that users can feel — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+speed+users+can+feel | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- LCP, INP, and CLS are measured on throttled hardware, and before/after numbers are recorded.
- The LCP element is never lazy-loaded and has explicit dimensions.
- A size and third-party budget fails the build when exceeded.
:::
