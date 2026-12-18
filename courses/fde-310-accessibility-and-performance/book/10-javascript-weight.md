# JavaScript weight, hydration, and interaction

> JavaScript is the most expensive byte you can ship: it must be downloaded, parsed, compiled, and executed on the user's device. A kilobyte of JS costs several times what a kilobyte of image costs.

## Why JS is different

| Resource | Cost |
|---|---|
| Image | download, decode, paint |
| CSS | download, parse, style |
| Font | download, parse, render |
| JavaScript | download, parse, compile, execute, memory, plus everything it triggers |

The 4× rule of thumb is conservative: on a mid-range phone, 100 KB of compressed JS can cost 300–600 ms of main-thread time. The same 100 KB as a WebP image costs a few milliseconds of decode.

That asymmetry explains most performance work: **the largest wins come from shipping less JavaScript**, not from making JavaScript faster.

## Where the weight comes from

Audit a typical slow app and you find:

1. **Framework runtime** — 40–90 KB for React plus router plus state plus data layer, before any feature code.
2. **UI libraries** — a component kit that imports the world. A single `import { Button } from 'kit'` that pulls 300 KB is a configuration problem, not a library problem.
3. **Date and utility libraries** — moment.js at 70 KB with locales; `date-fns` with per-function imports at 5 KB. Same task.
4. **Polyfills for browsers you do not support.**
5. **Everything on every route** — no code splitting, so the marketing page ships the admin dashboard.
6. **Third parties** — analytics, chat, tag manager, A/B testing, heatmaps. Often 40% of the total, and invisible in your bundle analysis.
7. **Duplication** — three copies of the same utility because of dependency conflicts.

## Analysing the bundle, honestly

A bundle analyser (webpack-bundle-analyzer, Vite's `rollup-plugin-visualizer`, `next build` output) shows compressed sizes per module. Read it with three questions:

- **What is the largest module I did not intend to ship?** Usually a transitive dependency.
- **What is duplicated?** Check for two major versions of the same library.
- **What is in the initial route but only used later?** Move it behind a dynamic import.

Also measure what the analyser cannot see: request the page in the browser, filter the network panel to JS, and add up the total, third parties included. The difference between the two numbers is often larger than the bundle.

## Code splitting that helps

Splitting is not free: every split point is a new request and a new chance for a waterfall.

What works:

- **Route-level splitting** — every route a separate chunk. Almost always correct.
- **Heavy, rarely used components** — a rich text editor, a charting library, a map. Load on interaction or on viewport entry.
- **Feature flags and admin surfaces** — do not ship admin code to customers.
- **Vendors split from app code** for cache stability, so an app deploy does not invalidate the vendor chunk.

What does not: splitting into twenty tiny chunks that each need a round trip, or lazy-loading a component that is above the fold on every page.

The measure: number of requests before interactive, and total bytes. Splitting should reduce bytes on first load without increasing the critical chain.

## Hydration: the tax on server rendering

Server-rendered HTML is fast to display and inert until JavaScript runs. Hydration is the process of attaching behaviour, and it re-executes the component tree in the browser. The costs:

- **Duplicate work** — the same rendering logic runs twice.
- **Blocking** — until hydration completes, clicks do nothing. On a mid-range phone with a large tree, this is 1–3 seconds of dead UI after the page looks ready.
- **INP damage** — the user's first tap lands during hydration and is queued or dropped.

Mitigations, in order of effect:

1. **Ship less interactive surface.** Most pages need interactivity in one region, not the whole shell.
2. **Islands / partial hydration** — hydrate only the components that need it (Astro's model, React Server Components, Qwik's resumability).
3. **Progressive enhancement** — make the server-rendered markup work without JS where possible: links, forms, native `<details>`.
4. **Selective hydration** — hydrate on visibility or interaction, so below-the-fold widgets cost nothing until needed.
5. **Reduce the tree** — fewer components, less state, smaller props serialised into the HTML.

Measuring the tax: record a trace, find the hydration task, and measure the gap between "page looks ready" and "first click works". That gap is the number to report and to reduce.

## Interaction cost

INP is about individual interactions, so the question is what happens in the handler:

- **Keep the first handler short.** Update the visual state immediately, then do the work.
- **Avoid synchronous layout** in the handler (reading `offsetHeight` then writing styles).
- **Move heavy work off the main thread** — a Web Worker for parsing, encryption, large sorts, or image processing.
- **Debounce inputs that trigger fetches**, and cancel superseded requests (`AbortController`) so a stale response cannot overwrite a newer one.
- **Virtualise long lists** — a table with 5,000 rows in the DOM costs on every keystroke.

## Third-party JavaScript

The most common source of unexplained weight. Policy:

1. **Inventory** every script in production, with its bytes and its main-thread cost. Do this quarterly; the list grows silently.
2. **Load non-essential scripts after interaction** or on idle.
3. **Sandbox iframes** where a vendor allows it.
4. **Set a budget per third party**, and a review for adding one: who asked, what it does, what it costs, when it can be removed.
5. **Remove what nobody uses.** Analytics tools with no dashboard, A/B tools with no experiments, chat widgets with no agent.

A tag manager is a hole in your performance budget through which anyone in marketing can ship JavaScript to production. The mitigate: tag management changes go through review, and the total tag budget is enforced.

## The reduction playbook

When a page must get substantially faster, in this order:

1. Delete code. Remove features nobody uses, dead experiments, unused dependencies.
2. Replace heavy dependencies with native APIs (`fetch`, `Intl.DateTimeFormat` instead of a date library, CSS instead of JS animation).
3. Split routes and defer heavy components.
4. Reduce hydration scope.
5. Move work to the server.
6. Then, and only then, micro-optimise.

Most teams start at step 6, which is why performance projects stall at a 10% improvement.

:::practice "Halve the JavaScript"
1. Run a bundle analyser on a real app. List the top ten modules by size and the total third-party bytes.
2. Identify one dependency replaceable by a native API, one route that should be split, and one third party that can be deferred.
3. Make those three changes.
4. Measure: total JS on first load, and the gap between "looks ready" and "first click works".
5. Write a bundle size budget for the entry point and wire it into CI.
:::

:::resources
WATCH | Reducing JavaScript and the cost of hydration (search: JavaScript bundle size hydration performance islands) | https://www.youtube.com/results?search_query=reduce+javascript+bundle+size+hydration+performance+islands | list your five heaviest modules
READ | the chapter once more after the video | — | find the third-party script nobody owns
:::

:::checklist
- JS weight is budgeted per route, including third parties.
- Routes are split; heavy components are deferred; admin code is not shipped to customers.
- Hydration cost is measured as the gap between looks-ready and first-click-works.
- Interaction handlers are short, and heavy work runs in a worker.
- Every third party has an owner, a measured cost, and a review date.
