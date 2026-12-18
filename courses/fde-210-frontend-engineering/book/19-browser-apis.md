# What the browser already does

> Half the dependencies in a typical frontend reimplement something the platform now ships: dialogs, popovers, date pickers, clipboard, file access, workers. Knowing the platform is a smaller bundle and fewer bugs.

## Storage

Three places, three purposes.

**`localStorage`**: synchronous, string-only, ~5 MB, persists until cleared. Fine for a theme preference or a dismissed banner. Never for tokens you would not want in an XSS, and never in a hot path (it blocks the main thread).

**`sessionStorage`**: same API, cleared when the tab closes. Good for a multi-step form draft.

**IndexedDB**: asynchronous, structured data, hundreds of MB. The right choice for offline caches, drafts, and large datasets.

```js
const db = await new Promise((res, rej) => {
  const req = indexedDB.open("app", 1);
  req.onupgradeneeded = () => req.result.createObjectStore("drafts", { keyPath: "id" });
  req.onsuccess = () => res(req.result);
  req.onerror = () => rej(req.error);
});
```

Always wrap storage in try/catch: Safari in private mode throws on `localStorage.setItem`, and quotas are finite. A failed write should degrade, not crash the app.

## Clipboard

```js
await navigator.clipboard.writeText(text);
```

Requires a secure context (HTTPS) and, in some browsers, a user gesture. The fallback for older browsers is a hidden textarea and `document.execCommand("copy")`, which is deprecated but still works.

Reading the clipboard requires permission and a gesture; do not design a flow that depends on it.

## File access

**Upload with a preview**: `URL.createObjectURL(file)` gives an image a local URL without uploading.

**Download a generated file**:

```js
const blob = new Blob([csv], { type: "text/csv" });
const url = URL.createObjectURL(blob);
const a = Object.assign(document.createElement("a"), { href: url, download: "orders.csv" });
a.click();
URL.revokeObjectURL(url);
```

**Drag and drop**: prevent `dragover` default, read `event.dataTransfer.files`. Validate size and type before reading.

**The File System Access API** (`showOpenFilePicker`, `showSaveFilePicker`) gives real file handles in Chromium browsers. Progressive enhancement only; it does not exist in Firefox or Safari.

## Dialogs and popovers

`<dialog>` handles focus trapping, Escape, and the backdrop.

```jsx
const ref = useRef<HTMLDialogElement>(null);
<dialog ref={ref} onClose={onClose}>
  <form method="dialog"><button>Close</button></form>
</dialog>
// open: ref.current?.showModal()
```

`showModal()` gives a true modal with an inert background. `show()` does not; it is a non-modal dialog and you keep focus management yourself.

The Popover API (`popover` attribute, `popovertarget`) does the same for menus and tooltips in modern browsers, with light-dismiss and top-layer rendering that solves the z-index problem.

## Observers

**IntersectionObserver**: know when an element enters the viewport. Use it for lazy-loading images, infinite scroll, and analytics on visibility.

```js
const io = new IntersectionObserver(([entry]) => {
  if (entry.isIntersecting) { loadMore(); io.disconnect(); }
}, { rootMargin: "200px" });
io.observe(sentinel);
```

The `rootMargin` prefetches before the sentinel is visible, which hides the loading delay.

**ResizeObserver** for container-driven layout, and **MutationObserver** rarely (it is usually a sign of fighting the framework).

## Web workers

Anything CPU-heavy over ~50 ms blocks the UI. Move it to a worker.

```js
// worker.js
self.onmessage = ({ data }) => {
  const result = heavyParse(data);
  self.postMessage(result);
};

// main
const worker = new Worker(new URL("./worker.js", import.meta.url), { type: "module" });
worker.postMessage(text);
worker.onmessage = ({ data }) => setParsed(data);
```

Good candidates: CSV/JSON parsing of large files, image resizing, diffing big documents, encryption, syntax highlighting of a large file.

Rules: workers do not share memory (except `SharedArrayBuffer`), communicate by structured clone, and cannot touch the DOM. Terminate them when done, or they leak.

## Permissions and capability detection

```js
if ("geolocation" in navigator) { /* ... */ }
```

Detect capabilities, do not sniff the user agent. `navigator.userAgent` lies, and every browser pretends to be the others.

For permissions, query and handle all three states — granted, denied, prompt — and design for denied. A notification permission that is denied must not break the flow.

```js
const state = await navigator.permissions.query({ name: "notifications" });
```

## Network awareness

```js
addEventListener("online", () => refetch());
addEventListener("offline", () => showBanner());
```

`navigator.onLine` is unreliable: it means "has a network interface", not "the internet works". Use it as a hint, and let failed requests be the truth. For real offline support, a service worker and a cache strategy are the mechanism.

## Performance APIs

```js
performance.mark("render-start");
// ...
performance.mark("render-end");
performance.measure("render", "render-start", "render-end");
```

`PerformanceObserver` with `entryTypes: ["largest-contentful-paint", "layout-shift"]` gives field data on real users, which is the only measurement of the experience that matters.

## A shortlist of what to stop installing

| Dependency | Platform replacement |
|---|---|
| modal library | `<dialog>` |
| tooltip library | Popover API |
| clipboard library | `navigator.clipboard` |
| date formatting | `Intl.DateTimeFormat` |
| number formatting | `Intl.NumberFormat` |
| virtualised list (sometimes) | `content-visibility: auto` |
| drag-and-drop helper | native HTML5 DnD for simple cases |

Each removal is a smaller bundle, fewer CVEs, and behaviour that matches the platform's accessibility.

:::practice "Use the platform"
1. Replace a modal library with `<dialog>`, including Escape and focus restoration.
2. Implement a CSV export with Blob and `URL.createObjectURL`.
3. Parse a 20 MB JSON file in a worker and measure main-thread blocking before and after.
4. Add IntersectionObserver infinite scroll with a 200 px root margin.
5. Store a multi-step form draft in IndexedDB with a try/catch fallback.
6. Detect an unsupported capability and render a fallback instead of a broken feature.
:::

:::resources
WATCH | What the browser already does — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+browser+already | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Storage writes are wrapped and degrade gracefully on quota or private mode.
- Heavy parsing runs in a worker, not on the main thread.
- Capability detection replaces user-agent sniffing.
:::
