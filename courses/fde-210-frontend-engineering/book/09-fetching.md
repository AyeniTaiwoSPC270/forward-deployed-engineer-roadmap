# Chapter 9 — Fetching, races, and cancellation

Fetching in a component looks trivial and is not, because a request is the one thing in a React app that finishes in a different order from the one it started in.

## The race

```tsx
useEffect(() => {
  fetch(`/api/invoices/${id}`)
    .then((r) => r.json())
    .then(setInvoice);
}, [id]);
```

Select invoice A, then B quickly. A's request is slow; B's is fast. B renders, then A resolves and overwrites it: the detail pane shows A while the header says B. No error, no warning, and it reproduces only on a slow network.

The fix is to make the effect's result conditional on the render that requested it:

```tsx
useEffect(() => {
  const controller = new AbortController();
  let alive = true;

  setState({ status: "loading" });

  fetch(`/api/invoices/${id}`, { signal: controller.signal })
    .then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    })
    .then((data) => { if (alive) setState({ status: "ready", data }); })
    .catch((err) => {
      if (alive && err.name !== "AbortError") setState({ status: "error", error: err });
    });

  return () => { alive = false; controller.abort(); };
}, [id]);
```

Both guards matter. `abort` stops the bytes and rejects the promise; `alive` stops a response that already arrived from setting state after cleanup. And `AbortError` is not a failure — it is the cleanup working, so it must not be rendered as one.

## Model the states explicitly

`data`, `loading` and `error` as three independent booleans produce four impossible combinations. One discriminated union produces none:

```tsx
type Load<T> =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "ready"; data: T }
  | { status: "error"; error: Error };
```

The render switches on `status`, and the type checker refuses to let you read `data` while loading. This is the same narrowing discipline as FDE-205, applied where it pays most.

## Check `r.ok`

`fetch` resolves for 404 and 500. It rejects only for network failures. A client that calls `.json()` on an error page produces a JSON parse error, which is not the error the user needs to see. Treat non-2xx as a failure with the status code and, where the API provides one, the problem document.

## Where fetching belongs

In a small app, an effect per screen is acceptable. At scale, three problems appear immediately: every mount refetches, nothing is shared between screens, and there is no retry or invalidation story. That is when a data layer earns its place — a cache keyed by request, with staleness rules and background revalidation. The course uses a small hand-written cache in the capstone, and TanStack Query or SWR at work.

The decision rule: **do not build a cache in an effect.** If two components need the same data, the cache is shared state, and shared state belongs above them or in a library.

## Requests are effects on the server too

A POST that creates an invoice and does not invalidate the list is a UI that lies until refresh. After a successful mutation, update the cached entity or invalidate its key. "Refetch everything" is honest but heavy; "update the one entity" is fast but must handle the server's version of it (totals, ids, timestamps).

:::practice "Reproduce the race"
Throttle the network to "Slow 3G" in DevTools, click through three invoices quickly, and watch the detail pane. Then add the abort and the `alive` flag and repeat. Write down which of the two guards was necessary for the visible bug.
:::

:::resources
WATCH | Chapter 9 — Fetching, races, and cancellation — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+9+fetching+races+cancellation | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
