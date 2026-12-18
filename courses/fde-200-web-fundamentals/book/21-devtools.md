# Debugging with the tools you already have

> Most "it does not work" sessions end in devtools within ten minutes. The skill is knowing which panel answers which question.

## Which panel answers what

| Question | Panel |
|---|---|
| Why is this element the wrong size or colour? | Elements → Computed / Styles |
| Why did this request fail or take 4 s? | Network |
| Why is the page slow? | Performance |
| Why did it crash or log nothing? | Console |
| Why is memory growing? | Memory |
| Why is this state wrong? | Sources + breakpoints |
| Why is this layout shifting? | Performance / Rendering |

## Elements: computed styles

The Styles pane shows matched rules, in cascade order, with overridden ones struck through. The Computed pane shows the final values.

The workflow for "the padding is wrong":

1. Select the element.
2. Computed → `padding` → expand: it names the rule and file that set it.
3. Or use the **filter box** in Styles and type `padding` to see every matching declaration.

Two details that solve most mysteries:

- **Box model diagram**: hover a box to highlight the element in the page — including margins, which the outline colour distinguishes.
- **`:hov`** toggle forces `:hover`, `:focus`, `:active`, so you can style a state you cannot hold with the mouse.

## Elements: layout badges

The **flex** and **grid** badges next to `display: flex` open an overlay showing gaps, tracks, and alignment. The overlay is the fastest way to understand why a grid item is the wrong width.

## Network

The columns that matter:

- **Status**: `200`, `304`, `4xx`, `5xx`, `(failed)`, `(blocked)`.
- **Size**: bytes transferred, or `(disk cache)`, which proves a cache hit.
- **Time**: total, and the Timing tab, which breaks down DNS, TCP, TLS, TTFB, content download.
- **Initiator**: which line of code caused the request — indispensable for finding the component that fetches twice.

Filters worth using: `Fetch/XHR`, `Doc`, `Img`, `JS`, and a text filter for a URL fragment. Right-click a request → **Copy as cURL** to reproduce outside the browser.

## Console

- **Errors** first, always. A single red error often explains three symptoms.
- **`console.table(array)`** for lists, `console.group` for structure.
- **`$0`** is the selected element, `$1` the previously selected; `$$("selector")` is `querySelectorAll`.
- **`copy(obj)`** puts a JSON representation on the clipboard.
- **`console.time`/`timeEnd`** for a quick measurement, `performance.now()` for precision.

The console is also where you check assumptions: `document.querySelector(".x")` returning `null` settles "is it there" in one second.

## Sources and breakpoints

- **`debugger;`** in code pauses when devtools is open.
- **DOM breakpoints**: right-click an element → Break on subtree modification, to catch what is rewriting it.
- **XHR/fetch breakpoints**: pause on a URL pattern, to see the code that fires it.
- **Event listener breakpoints**: pause on `click`, `setTimeout`.
- **Conditional breakpoints**: `order.id === "8821"`, so you stop only where it matters.
- **Logpoints**: log without editing the source.

## Performance panel

Record, interact, stop. Then:

- **The flame chart**: main thread work over time. Long yellow blocks are JavaScript; purple is layout; green is paint.
- **Long tasks**: anything over 50 ms; the source is in the bottom-up view.
- **Bottom-Up / Call Tree**: where the time actually went, sorted by self time.
- **Screenshots**: a filmstrip of what the user saw, which is how you spot a blank frame.

Throttle the CPU 4× and the network to Slow 4G before recording. A trace on a fast laptop is not the user's experience.

## Lighthouse

An automated audit for performance, accessibility, SEO, and best practices. Treat the score as a rough index, not a target; the **opportunities** list is the actionable part.

Run it on the built site, in an incognito window with no extensions (extensions distort results).

## Rendering panel

- **Paint flashing**: which areas repaint.
- **Layout shift regions**: a blue flash wherever CLS happens.
- **Frame rendering stats**: an FPS meter.
- **Emulate `prefers-reduced-motion`** and `prefers-color-scheme` from the Rendering tab.

## Device emulation

- **Responsive mode** (Ctrl+Shift+M) with a device preset, a custom viewport, and touch simulation.
- **Throttling** lives there too: CPU and network.
- **Sensor emulation** for geolocation and orientation.

Emulation is not a phone: it does not reproduce touch latency, a mid-range CPU, or Safari. Test on a real device before declaring a mobile fix done.

## Application panel

- **Cookies**, **localStorage**, **sessionStorage**, **IndexedDB**: inspect and edit live. Editing a cookie is often the fastest way to test a logged-out state.
- **Service workers**: unregister, update, and see the cache contents.
- **Cache storage**: what the service worker holds.

A stale service worker is the cause of "my change is not showing" more often than the HTTP cache.

## A debugging method

1. **Reproduce** deterministically. If you cannot, you do not yet understand the bug.
2. **Narrow** the surface: does it happen in incognito? With the network throttled? On another route?
3. **Observe** before theorising: console, network, breakpoint on the failing line.
4. **Change one thing**, then re-test.
5. **Write it down**: the symptom, the cause, the fix. That note is worth more than the fix.

The failure mode is changing three things at once and learning nothing.

## Useful snippets

```js
// every element wider than its container
[...document.querySelectorAll("*")].filter(el => el.scrollWidth > el.clientWidth + 1);

// what is blocking the main thread right now
performance.getEntriesByType("longtask");

// all listeners on an element (Chrome, devtools only)
getEventListeners(document.querySelector("#save"));
```

:::practice "Debug five bugs"
1. Find why a padding value is wrong using the Computed pane.
2. Find the duplicate request with the Network initiator column.
3. Caught a DOM rewrite with a subtree-modification breakpoint.
4. Record a trace and name the longest task's source.
5. Fix a layout shift found with shift regions.
6. Clear a stale service worker that was hiding a deploy.
:::

:::resources
WATCH | Debugging with the tools you already have — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+debugging+tools+already+have | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- The right panel is chosen before changing code, and throttling is on when measuring.
- Breakpoints or logpoints confirm the cause, rather than guessing.
- Findings are written down as symptom, cause, fix.
:::
