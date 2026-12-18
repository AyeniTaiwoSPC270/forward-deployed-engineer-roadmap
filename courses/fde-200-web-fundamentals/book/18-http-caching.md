# Cache headers, and why your deploy did not take effect

> Caching is the highest-leverage performance work on the web, and the most common source of "it works locally". The rules are four headers and one consequence.

## What happens on a request

1. The browser checks its cache for a matching entry.
2. If fresh, it uses it without touching the network.
3. If stale, it sends a conditional request (`If-None-Match` or `If-Modified-Since`).
4. The server answers `304 Not Modified` (reuse) or `200` with a new body.

Everything else follows from which of these steps you enable.

## The headers that matter

```http
Cache-Control: public, max-age=3600
ETag: "a1b2c3"
Last-Modified: Tue, 01 Dec 2026 10:00:00 GMT
```

**`Cache-Control`** is the main control.

| Value | Meaning |
|---|---|
| `no-store` | never cache (sensitive data) |
| `no-cache` | cache, but revalidate every time |
| `max-age=31536000` | fresh for a year |
| `immutable` | never revalidate while fresh |
| `private` | browser only, not shared caches |
| `public` | shared caches (CDN) may store |

**`ETag`** is a content fingerprint; the browser sends it back as `If-None-Match`.

**`Vary`** tells shared caches which request headers change the response: `Vary: Accept-Encoding, Accept-Language`. A missing `Vary: Accept-Language` serves German to an English visitor from a CDN.

## The two-file strategy

Fingerprint the assets, keep the HTML uncached.

```http
# /assets/app.7f3c9a.js
Cache-Control: public, max-age=31536000, immutable

# /index.html
Cache-Control: no-cache
```

The HTML is tiny and always revalidated, so it points at the new hashed assets immediately. The assets can be cached forever because their names change when they change.

The failure this prevents: an `index.html` cached for a day, pointing at asset hashes that were deleted by the deploy. Users see a blank page until the cache expires.

## Revalidation

`no-cache` sounds like "do not cache" and means "cache but revalidate". With a correct `ETag`, the revalidation is a 304 with no body: a few hundred bytes instead of a megabyte.

For APIs, `no-cache` plus an `ETag` gives freshness and bandwidth. Combined with `stale-while-revalidate`, the user sees the cached copy immediately while freshness is checked:

```http
Cache-Control: private, no-cache, stale-while-revalidate=60
```

## Service workers and the HTTP cache

A service worker sits in front of the network and has its own cache. It can serve the app offline, and it can also serve a stale app forever if the cache is never updated.

```js
self.addEventListener("fetch", (event) => {
  if (event.request.mode === "navigate") {
    event.respondWith(
      fetch(event.request).catch(() => caches.match("/index.html"))
    );
  }
});
```

That is **network-first** for navigation: fresh when online, cached when not. The wrong default for `index.html` is cache-first, which is how a service worker holds a deploy hostage.

Version the cache and delete old ones on activate:

```js
self.addEventListener("activate", (event) => {
  event.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))));
});
```

## Cookies and caching

A response that sets a cookie must be `private`. A shared cache storing a `Set-Cookie` response serves one user's session to another — historically a real incident, and the reason CDNs strip or refuse them.

## Debugging cache behaviour

- **Devtools Network panel**: the Size column says `(disk cache)`, `(memory cache)`, or a byte count; the Status column shows `304` for revalidations.
- **Disable cache** in devtools only affects the current tab and hides the bug from your users; use it to reproduce, not to fix.
- **`curl -I`** shows what the server actually sends, without the browser's cache in the way.

```bash
curl -sI https://example.com/index.html | grep -i cache
```

The most common real bug: the CDN adds its own caching layer with a default TTL that overrides your `no-cache` on HTML. Check the CDN's response headers, not just the origin's.

## Cache busting without hashes

If you cannot hash filenames, append a version query: `app.js?v=42`. It works, but some CDNs ignore query strings for caching, and it defeats long-lived caching for anything you forget to bump. Hashes are strictly better.

## Purges and deploys

- **Deploy order**: upload new hashed assets first, then `index.html`. The reverse window is a broken app.
- **Purge the HTML** explicitly after a deploy if the CDN caches it despite `no-cache`.
- **Keep the previous release's assets** for at least a day, so users with a cached old HTML can still load it.

## A checklist

- Hashed assets are `immutable` for a year; HTML is `no-cache`.
- The `ETag` is correct, and revalidation returns 304.
- `Vary` includes `Accept-Encoding` and `Accept-Language` for content that depends on them.
- Anything personalised is `private`, and no shared cache stores a `Set-Cookie` response.
- A service worker never serves `index.html` cache-first.
- The deploy uploads assets before HTML.

:::practice "Prove the caching"
1. Serve a page with `max-age=60`, reload, and confirm the memory cache hit.
2. Add an `ETag` and confirm a 304 with an empty body.
3. Hash an asset filename and set `immutable`; confirm no revalidation on reload.
4. Cache `index.html` for a day, deploy, and observe the breakage; then fix it.
5. Add `Vary: Accept-Language` and test with two languages through a shared cache.
6. Register a network-first service worker and verify a deploy is picked up.
:::

:::resources
WATCH | Cache headers, and why your deploy did not take effect — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+cache+headers+deploy+did+take+effect | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Asset filenames are content-hashed and cached immutably.
- HTML revalidates, and the deploy order is assets then HTML.
- Personalised responses are `private`, and `Vary` is correct.
:::
