# Performance is user experience

> Speed is not an engineering metric that users tolerate; it is the product. A page that takes four seconds has been designed, built, and shipped to take four seconds.

## Why performance is a UX property

Users do not experience "p95 latency" or "total blocking time". They experience:

- **Whether the page responds when they tap.** A 300 ms delay before visual feedback makes an interface feel broken, and people tap again.
- **Whether they can read while it loads.** Content shifts under a thumb and the tap lands on the wrong link.
- **Whether it works on their connection**, which is often 3G in a lift, on a train, or on a client's site with poor Wi-Fi.
- **Whether their four-year-old phone can run it**, which is the device most of the world actually uses.

The research is consistent across studies: conversion, engagement, and retention fall as load time rises, and the fall is steepest between roughly one and four seconds. The exact numbers vary by product; the direction does not.

## The three numbers that matter most

**Largest Contentful Paint (LCP)** — when the main content has rendered. Target: under 2.5 s at p75. This is "when does it feel loaded".

**Interaction to Next Paint (INP)** — the worst-case responsiveness across interactions, effectively. Target: under 200 ms at p75. This is "does it feel responsive when I use it".

**Cumulative Layout Shift (CLS)** — how much the page moves unexpectedly. Target: under 0.1 at p75. This is "does it stay where I put my thumb".

Note the p75: performance is a distribution, and the average hides the users who suffer. If you tune for the median, you tune for your own laptop.

Older metrics you will still meet: First Contentful Paint (context), Time to Interactive (superseded by INP), and Speed Index. Learn LCP/INP/CLS first; they map to what users notice.

## Perceived performance

Real duration and experienced duration differ, and the difference is designable:

- **Immediate feedback on interaction** — a pressed state within 100 ms makes a 900 ms operation feel acceptable.
- **Skeletons that match the final layout** reduce the shock of content appearing and prevent layout shift, though a skeleton that is wrong is worse than a spinner.
- **Progressive rendering** — show the header and the first rows, not a blank screen until the whole query returns.
- **Optimistic UI** — apply the change locally, reconcile later. It must be correct when the server rejects it, and the rollback must be visible.
- **Navigation that preserves context** — a full white flash between pages reads as slow even when it is fast; a route transition that keeps the shell reads as fast even at the same duration.

The trap: perceived-performance tricks used to hide genuinely slow backends. A skeleton over a nine-second query is a lie with a timer on it. Fix the query; use the skeleton for the last 300 ms.

## The long tail, and why averages lie

Averages and medians describe your developers' machines. The distribution matters:

- **p75** is the standard field metric, because it captures the experience of a large minority.
- **p95** is where the users on old phones and bad networks live, and it is where churn concentrates.
- **Geographic and device segmentation** reveals the real story: a page that is 1.2 s on a MacBook in London may be 6 s on a mid-range Android in Nairobi.

Segment your data by device class, connection type, and country before concluding anything. "The site is fast" is a claim about a population; state which one.

## The budget as a design decision

A performance budget is a number you will not exceed, agreed before work starts, and enforced automatically. In practice:

| Asset | Budget |
|---|---|
| LCP on mid-range Android over 4G | ≤ 2.5 s |
| INP | ≤ 200 ms |
| CLS | ≤ 0.1 |
| JS shipped to first page | ≤ 170 KB compressed |
| CSS | ≤ 50 KB compressed |
| Fonts | ≤ 2 families, ≤ 4 weights, subset |
| Hero image | ≤ 200 KB (AVIF/WebP, responsive) |

Budgets force decisions at design time: a third-party tag is not free, a carousel costs, a font weight costs. Without a budget, every feature adds weight and nobody chooses what to leave out.

## Where the time actually goes

Typical mobile page load, roughly:

- **Network** — connection setup, HTML, then the dependency waterfall (CSS, fonts, JS, data).
- **Parse and compile** — HTML, CSS, JavaScript, proportional to size and complexity.
- **Execution** — the framework, hydration, the app's own code.
- **Rendering** — layout, paint, compositing.
- **Third parties** — analytics, chat, tag managers, A/B tools, each adding requests and main-thread work.

Most slow pages are slow for three reasons: too much JavaScript, a request waterfall that could be parallel, and images that are far larger than their slot. All three are fixable and all three are invisible in development on a fast machine.

## Performance work as a loop

The loop that produces results, in order:

1. **Measure in the field** (real users) to know what is broken and for whom.
2. **Measure in the lab** (throttled, reproducible) to reproduce it.
3. **Find the cost** — a trace, a waterfall, the main-thread profile.
4. **Fix the largest single cost.** Not all of them; the largest.
5. **Re-measure and record the before/after number.**
6. **Add a guard** so the cost cannot come back: a size limit, a CI check, a review rule.

Step 6 is the one that distinguishes performance engineering from a cleanup. Without it, the same regressions return within two quarters, and the next engineer repeats the loop.

## What "fast enough" means for the client

For a client-facing conversation, translate to their units:

> On a mid-range Android phone on a typical mobile connection, the order list is usable in 1.8 seconds and the search responds in 150 ms. Before this work it was 5.4 seconds and 900 ms. Our budget is 2.5 seconds; the check runs in CI and the build fails if a page exceeds it.

That paragraph is worth more than a dashboard. It says what the product does, what it used to do, and what will stop it regressing.

:::practice "Measure your own product honestly"
1. Take your main page. Record LCP, INP, and CLS on a throttled mid-range profile in Lighthouse or WebPageTest.
2. Repeat three times; note the variance. If variance is high, the measurement, not the page, is the first problem.
3. Break the load into: network, parse, execute, render. Identify the largest.
4. Write a one-line budget for LCP, JS weight, and hero image size, and state how it will be enforced.
5. Fix one cost, re-measure, and record the number.
:::

:::resources
WATCH | Core Web Vitals and performance as user experience (search: Core Web Vitals LCP INP CLS explained) | https://www.youtube.com/results?search_query=Core+Web+Vitals+LCP+INP+CLS+explained | write the three thresholds from memory
READ | the chapter once more after the video | — | find the third-party script you cannot account for
:::

:::checklist
- LCP, INP, and CLS are measured at p75, segmented by device and geography.
- Perceived performance is designed, not faked over a slow backend.
- A written budget exists for each major asset class, with an enforcement mechanism.
- Optimisation targets the largest measured cost, not the easiest one.
- Every fix has a before and after number and a guard against regression.
