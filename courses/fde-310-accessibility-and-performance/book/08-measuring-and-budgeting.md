# Measuring and setting budgets

> A performance number without a method is an anecdote. The method matters more than the tool, because it decides whether the number means anything.

## Lab versus field

**Field data** (Real User Monitoring) is what users actually experienced: their device, network, cache state, and location. It is the ground truth and it is delayed, sampled, and noisy.

**Lab data** (Lighthouse, WebPageTest, a synthetic run) is reproducible: fixed device profile, fixed throttle, fixed network. It is the diagnostic instrument and it is not the truth.

The professional arrangement: field data decides **what to fix and whether it worked**; lab data decides **why it is slow**. Teams that use lab data for both end up optimising a score, and teams that use field data for both cannot reproduce anything.

Minimum field instrumentation:

```js
new PerformanceObserver(list => {
  for (const e of list.getEntries()) {
    navigator.sendBeacon('/rum', JSON.stringify({
      metric: 'LCP', value: e.startTime,
      route: location.pathname, conn: navigator.connection?.effectiveType,
      device: navigator.userAgentData?.mobile ? 'mobile' : 'desktop'
    }));
  }
}).observe({type: 'largest-contentful-paint', buffered: true});
```

Send to your own endpoint (or a vendor), aggregate at p75, and segment. INP needs the `event` timing entries; CLS needs `layout-shift` entries excluding those within 500 ms of an input.

## The standard lab setup

For comparisons to be meaningful, fix the variables:

- **Device**: mid-range Android emulation — 4× CPU throttle is the common approximation of a Moto G-class phone.
- **Network**: Slow 4G or "Fast 3G" with 150 ms latency. Real mobile latency, not a simulated fast cable.
- **Cache**: cold, then warm. Report both. Most first-visit experiences are cold.
- **Viewport**: mobile first, since that is the constrained case.
- **Runs**: three to five, report the median and the spread.

Record the setup next to every number you publish. A 1.2 s LCP on an unthrottled desktop is not comparable to a 1.2 s LCP on a throttled mid-range phone, and the difference is a factor of four.

## Reading a waterfall

The waterfall is the primary diagnostic artefact. What to look for, in order:

1. **Critical path length** — the chain of requests that must complete before content renders. Shorten it by removing links, not by making each link faster.
2. **Blocking resources** — CSS and synchronous JS in the head delay first paint.
3. **Discoverability** — fonts, hero images, and API calls that only start after JS parses are late by construction. Preload them.
4. **Third parties** — count them, measure each, and be prepared to remove them.
5. **Payload sizes** — anything over 100 KB compressed deserves a question.

The single most common finding: a font or hero image that starts loading 800 ms late because the markup that references it arrives after the JavaScript bundle. Preloading it removes the whole delay for one line of HTML.

## The main thread

Time spent in JS blocks interaction, so INP is mostly a main-thread story:

- **Long tasks** over 50 ms block input handling. Find them in a trace.
- **Hydration** is a common culprit: a server-rendered page that then re-runs the whole app in the browser before it is interactive.
- **Third-party scripts** run on your main thread and you do not control their cost. Move them to a worker where possible, load them after interaction, or remove them.
- **Layout thrash** — reading layout properties in a loop — produces slow frames without a large bundle.

The practical technique for INP: reduce the work done in the first input handler, and defer non-visual work with `scheduler.postTask` or `requestIdleCallback`.

## Budgets that survive contact with a team

A budget is only real if it has four properties:

1. **A named number per metric**, e.g. LCP ≤ 2.5 s at p75 on mid-range Android over 4G.
2. **A measurement method**, so the number is comparable across people and times.
3. **An enforcement point**, ideally CI, so exceeding it fails something visible.
4. **An owner and an exception process**, so a legitimate exception is recorded, not silently ignored.

Budgets in CI, practical versions:

```bash
# size budget on the built bundle
npx bundlesize   # fails if a bundle exceeds its configured limit

# lighthouse budget against a built preview
npx lighthouse http://localhost:4173 --budget-path=budget.json \
  --chrome-flags="--headless" --output=json --output-path=./lh.json

# a small gate script
node tools/perf-gate.js lh.json   # exits non-zero if p75 LCP > 2500
```

Start with three budgets — one per Core Web Vital — and one for JS weight. More than that and the team stops looking.

## Regression detection

Performance regresses in small steps: 12 KB here, a font weight there, a tag manager. Three mechanisms catch it:

- **Bundle size limits** in CI, per entry point, with a comment on the pull request showing the delta.
- **Lighthouse CI** on the three most important pages, comparing to a baseline on the main branch.
- **Field monitoring with alerting** on p75 LCP, weekly, per route — the only one that catches real-user regressions that lab tests miss.

The third is the most valuable and the most neglected. A lab test cannot see the effect of a new third-party script on a user's actual connection.

## What to do with the data

A weekly routine, thirty minutes:

1. Look at p75 for the three metrics, segmented mobile/desktop and by the top five routes.
2. Identify the worst route that matters commercially.
3. Check whether the last week's deploys changed it; correlate with the release log.
4. Pick one fix, with an expected delta and a way to verify it.
5. Record the outcome in the same place, so the next person inherits the history.

Six months of that record is worth more than any audit: it shows what worked, what did not, and how the product's speed changed over time — which is exactly what a client's procurement team will ask about.

:::practice "Build a budget and a gate"
1. Choose three pages that matter commercially.
2. Measure each in the lab with a fixed profile, three runs, record median LCP/INP/CLS and JS weight.
3. Write a budget file with a limit for each metric, set slightly better than today.
4. Add a CI step that fails when a limit is exceeded, and prove it fails by raising a bundle's size artificially.
5. Add field instrumentation for LCP and verify data arrives with device and connection segments.
:::

:::resources
WATCH | Performance budgets and automated regression gates (search: performance budget Lighthouse CI bundle size) | https://www.youtube.com/results?search_query=performance+budget+Lighthouse+CI+bundle+size+regression | set one budget today
READ | the chapter once more after the video | — | find the untracked third-party script
:::

:::checklist
- Field data decides what to fix; lab data explains why.
- Lab runs use a fixed device, network, cache state, and three-plus runs.
- Budgets have numbers, methods, enforcement points, owners, and exception processes.
- CI fails on a bundle size increase and on a worse Lighthouse score.
- A weekly routine turns the data into one fix with a verifiable delta.
