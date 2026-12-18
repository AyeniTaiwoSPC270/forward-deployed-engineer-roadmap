# When things break: errors, boundaries, and no network

> A React app that renders a white screen on one bad response has no error handling. Users on trains have no network. Both are normal conditions, not edge cases.

## Error boundaries

A render error unmounts the whole tree. An error boundary stops it.

```tsx
class Boundary extends React.Component<{ fallback: ReactNode; children: ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  componentDidCatch(error: Error, info: ErrorInfo) {
    report(error, { componentStack: info.componentStack });
  }
  render() {
    return this.state.error ? this.props.fallback : this.props.children;
  }
}
```

Three placements that cover most of the app:

**At the root**: a full-page fallback with a reload button, so a crash is not a white screen.

**Around each route**: one broken screen does not take down the shell, and the user can navigate away.

**Around risky widgets**: a chart from bad data fails alone.

Error boundaries do **not** catch: event handlers, async callbacks, `setTimeout`, and server-side errors. Those need try/catch or a promise rejection handler.

```tsx
addEventListener("unhandledrejection", (e) => report(e.reason));
addEventListener("error", (e) => report(e.error));
```

## Reporting

A report needs: the error, the stack, the release, the route, the user id (hashed or internal), and what the user was doing.

```tsx
Sentry.init({
  dsn,
  release: __BUILD_TIME__,
  beforeSend(event) { stripPii(event); return event; },
});
```

Two requirements beyond the tool: **source maps uploaded per release**, or the stack is unreadable; and **the route attached to every event**, or you cannot tell which screen broke.

Sampling: 100% of errors, a fraction of transactions. Errors are rare and valuable; performance events are numerous.

## A retry that helps

A generic "retry" button is fine; a retry that repeats the same failing call instantly is not.

```tsx
const { error, refetch } = useQuery({ queryKey: ["orders"], queryFn: getOrders, retry: 2 });
if (error) return <ErrorState onRetry={refetch} message={friendly(error)} />;
```

Rules: retry network errors and 5xx, never 4xx (a 403 will stay a 403). Exponential backoff for automatic retries, and a manual retry for the user. Show the request id when you have one, so support can find it.

**Friendly messages** are a mapping, not the raw error:

```ts
function friendly(e: unknown) {
  if (isNetworkError(e)) return "We could not reach the server. Check your connection.";
  if (isHttp(e, 403)) return "You do not have access to this record.";
  if (isHttp(e, 404)) return "This record no longer exists.";
  return "Something went wrong. The team has been notified.";
}
```

## Offline

The web is used on trains, in lifts, and in warehouses with bad Wi-Fi. Three levels of support.

**Detect and inform**: show a banner when offline, disable submit buttons that need the network, and re-enable on reconnect.

```tsx
const online = useSyncExternalStore(subscribe, () => navigator.onLine);
```

`navigator.onLine` is a hint; treat a failed request as the real signal.

**Queue writes**: store the mutation in IndexedDB and replay it on reconnect. This requires idempotency keys, or a replay creates duplicates.

```ts
await db.put("outbox", { id: crypto.randomUUID(), path: "/orders", body, createdAt: Date.now() });
```

Replay on `online`, in order, with retries, and surface anything that fails permanently.

**Work offline**: a service worker caches the app shell and the data needed for the offline flow.

```js
self.addEventListener("fetch", (event) => {
  if (event.request.mode === "navigate") {
    event.respondWith(caches.match("/index.html").then(r => r ?? fetch(event.request)));
  }
});
```

Cache strategies: **cache-first** for hashed assets, **network-first** for API data with a cache fallback, **stale-while-revalidate** for semi-static content.

The danger: a service worker that serves a stale app forever. Version the cache, delete old caches on activate, and test the update path.

## Saving the user's work

The cheapest resilience: do not lose what the user typed.

- **Persist form drafts** to `sessionStorage` or IndexedDB, debounced.
- **Restore on mount** and tell the user you did.
- **Warn before unload** when a form is dirty.

That single behaviour prevents more support tickets than any retry logic.

## Graceful degradation

Decide, per feature, what happens when its dependency is down.

| Feature | Dependency down | Behaviour |
|---|---|---|
| Recommendations | ML service | hide the section |
| Export | job queue | queue it, email when ready |
| Live prices | websocket | poll, show "as of" timestamp |
| Search | search cluster | fall back to the database `ILIKE` |

Writing the table is the work. Without it, every dependency is a hard requirement, and one outage takes the product down.

## Testing failure

- **Force a 500** on an endpoint and check the error state renders.
- **Go offline** in devtools and try the primary flow.
- **Throw in a component** and confirm the boundary catches it.
- **Return malformed JSON** and check the parser fails gracefully.
- **Kill the websocket** and confirm the reconnect and resync.

Five tests, all runnable in a browser, and they cover the states nobody designs.

:::practice "Break one screen"
1. Add a root and a per-route error boundary; throw in a child and verify.
2. Report a thrown error with its route and release; confirm the stack is readable.
3. Add an offline banner and disable a network-dependent submit.
4. Persist a form draft and restore it after a reload.
5. Queue a write offline and replay it on reconnect, with an idempotency key.
6. Fill the degradation table for three features.
:::

:::resources
WATCH | When things break: errors, boundaries, and no network — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+things+break+errors+boundaries+no+network | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every route has an error boundary, and errors are reported with release and route.
- Writes are idempotent before they are queued for offline replay.
- Each external dependency has a stated degraded behaviour.
:::
