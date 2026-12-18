# fetch, HTTP and caching

> `fetch` does not reject on a 500. It rejects when the network fails. That single fact accounts for a surprising share of "the error handling looked fine but the page broke".

The front end talks to the server through HTTP. This chapter is the client side of that conversation: making requests, reading responses, and understanding which requests are not made at all because a cache answered.

## The shape of a request

```js
const response = await fetch("/api/invoices", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "Accept": "application/json",
  },
  body: JSON.stringify({ amount: 12000 }),
  credentials: "same-origin",
  signal: controller.signal,
});
```

`fetch` returns a promise that resolves when **headers** arrive, not when the body does. The status is on `response.status`. Only network failures, aborts and CORS rejections reject the promise.

```js
if (!response.ok) {
  const problem = await response.json().catch(() => ({}));
  throw new Error(problem.detail ?? `HTTP ${response.status}`);
}
const data = await response.json();
```

`response.ok` is `status >= 200 && status < 300`. Without that check, a 404 body gets parsed as data and the bug appears three functions later.

## Methods and idempotency

| Method | Safe | Idempotent | Use |
|---|---|---|---|
| GET | yes | yes | read; cached, bookmarkable |
| HEAD | yes | yes | metadata |
| POST | no | no | create, submit |
| PUT | no | yes | replace |
| PATCH | no | no* | partial update |
| DELETE | no | yes | remove |

"Idempotent" means repeating it has the same effect. It is why a retry policy can retry GET, PUT and DELETE automatically, and must not retry POST without an idempotency key. A network timeout after a POST leaves you not knowing whether the order was created; the idempotency key is what makes the retry safe.

## Status codes worth knowing

- **200** OK, **201** created, **204** no content.
- **301/308** permanent redirect, **302/307** temporary (307 preserves the method).
- **304** not modified — the cache wins, no body.
- **400** malformed, **401** unauthenticated, **403** authenticated but not allowed, **404** not found, **409** conflict, **422** semantically invalid, **429** rate limited.
- **500** server error, **502** bad gateway, **503** unavailable, **504** gateway timeout.

The 401/403 distinction matters: 401 means "identify yourself", 403 means "I know who you are and no". Returning 401 for a permission error sends clients into a login loop.

## CORS, in one paragraph

The browser blocks a cross-origin response from being read unless the server sends `Access-Control-Allow-Origin` matching the page (or `*`), and allows the method/headers via a preflight `OPTIONS` when needed. It is a browser policy, not server security; `curl` is unaffected. The usual fix is server headers, not a proxy — though a proxy is the right answer when you do not control the third party.

## Caching: who decides, and when

Two kinds of cache matter: the browser's HTTP cache and your application's own storage.

**HTTP caching** is controlled by response headers:

| Header | Meaning |
|---|---|
| `Cache-Control: max-age=3600` | fresh for an hour; no request at all while fresh |
| `Cache-Control: no-cache` | may store, but must revalidate before use |
| `Cache-Control: no-store` | must not store at all |
| `ETag: "abc123"` | validator; a conditional request sends `If-None-Match` |
| `304 Not Modified` | revalidation succeeded; use the stored body |
| `Age`, `Expires` | older mechanisms; `Cache-Control` wins |

A revalidated asset costs a round trip but no bytes. A `no-store` asset costs both, every time. That is the whole decision tree: fresh → use it; stale with a validator → revalidate (304 or new body); no-store → fetch.

```js
fetch("/api/invoices", { cache: "no-store" });
```

The `cache` option overrides the default for one request; `reload`, `no-cache`, `force-cache` and `only-if-cached` are the useful values.

## Client-side deduplication

Two components asking for the same data on the same page should not produce two requests. A tiny in-flight map solves it:

```js
const inflight = new Map();

function getJSON(url) {
  if (inflight.has(url)) return inflight.get(url);
  const promise = fetch(url).then((r) => {
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
  }).finally(() => inflight.delete(url));
  inflight.set(url, promise);
  return promise;
}
```

That is a cache with a five-line lifecycle, and it is the correct first optimisation before any library.

## Aborting and timeouts

```js
const controller = new AbortController();
const timer = setTimeout(() => controller.abort(), 8000);
try {
  const response = await fetch(url, { signal: controller.signal });
} catch (error) {
  if (error.name === "AbortError") { /* timeout or navigation */ }
}
```

An aborted request rejects with `AbortError`; treat it as a cancellation, not a failure to report to the user.

:::practice "Watch the network panel"
1. Make a request that returns 500 and one that returns 404. Show that `fetch` resolves both, and that only the explicit `response.ok` check catches them.
2. Add `Cache-Control: max-age=60` to a static asset and reload twice. When is the second request absent? Then change to `no-cache` with an ETag and watch the 304.
3. Trigger two identical `fetch` calls on load. Deduplicate them with the in-flight map and confirm one request in the panel.
4. Abort a slow request after two seconds and log `error.name`.
:::

The network is where the front end meets reality: latency, failures, caches and retries. The API is small; the failure modes are the curriculum.

:::resources
WATCH | fetch, HTTP and caching — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+fetch+http+caching | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
