# Caching and delivery

> Caching is the only optimisation that makes a page faster without making it smaller. It is also the only one that can serve yesterday's price to today's customer.

## The four caches

Requests pass through several layers, each with its own rules:

1. **Browser cache** — private, controlled by response headers, the fastest possible hit.
2. **CDN / edge** — shared, near the user, controlled by `Cache-Control` and surrogate keys.
3. **Application cache** — Redis, in-process memory, query caches. Fast, and the source of most stale-data bugs.
4. **Database caches** — buffers, materialised views, read replicas.

Each one needs an explicit policy: what is cached, for how long, and what invalidates it. Undefined policies default to "whatever the framework did", which is how a client sees a price from three hours ago.

## The headers that matter

```http
# Immutable, content-hashed asset: cache for a year
Cache-Control: public, max-age=31536000, immutable

# HTML: revalidate every time, serve stale while checking
Cache-Control: public, max-age=0, must-revalidate

# Personalised API response: no shared caching
Cache-Control: private, no-store

# Semi-static API response with background refresh
Cache-Control: public, max-age=60, stale-while-revalidate=300
```

Two rules underneath:

**Fingerprint anything with a long max-age.** `app.9f3ac1.js` can be cached for a year because a change produces a new name. `app.js` with a one-year cache is a deploy you cannot undo.

**Never cache HTML for long.** The HTML references the fingerprinted assets; caching it means users keep loading old asset URLs, which defeats the whole scheme.

## What the client will notice

| Cache decision | What can go wrong |
|---|---|
| Long HTML cache | A price change takes hours to appear; a client calls |
| No cache on assets | Slow repeat visits; every page load re-downloads 400 KB |
| Unversioned assets | A deploy leaves users with mismatched JS and API |
| Shared cache on personalised data | One user sees another's data — a security incident |
| Cache without invalidation on write | Stale reads after a user edits their own record |

The last two are the ones that cause real damage. They are prevented by being explicit: `private` on anything user-specific, and an invalidation path for every write.

## Invalidation strategies

Four, in order of reliability:

**Content hashing.** Change the content, get a new URL. No invalidation needed. Correct for assets.

**Time-based expiry (TTL).** Simple, predictable staleness. Choose the TTL from the business tolerance: prices 30 seconds, product descriptions 10 minutes, static pages an hour.

**Event-based purge.** On write, purge the specific key. Precise and fragile — a missed event means permanent staleness, and purge bugs are hard to see.

**Versioned keys.** Prefix the key with a schema or version; a deploy changes the prefix, and the old entries expire naturally. Good for caches you cannot purge reliably.

The professional default for client work: content hashing for assets, short TTLs for data, and event-based purge only where the TTL is unacceptable.

## The CDN layer

A CDN does three things beyond caching: it terminates TLS near the user, it absorbs traffic spikes, and it can transform and compress.

Configuration worth checking on every engagement:

- **Compression**: Brotli for text, enabled at the edge, not just at origin.
- **HTTP/2 or 3**: multiplexing matters most with many small assets.
- **Cache rules per path**: assets immutable, HTML revalidate, API per endpoint policy.
- **Origin shielding**: one edge-to-origin connection instead of thousands.
- **Security headers** at the edge: HSTS, CSP, `X-Content-Type-Options`. Edge is the right place because it applies to every route, including errors.
- **Analytics and logs** available to you; without them you cannot diagnose a delivery problem.

For a client whose CDN is managed by another team, get the configuration in writing. "We think it is caching" is how a launch day goes wrong.

## Edge rendering and the personalisation line

Pushing rendering to the edge shortens TTFB dramatically for cached content. It cannot serve personalised pages without a cache key that includes the user, which turns the edge into a private cache with all the invalidation problems that implies.

The clean split:

- **Public content** — cached at the edge, rendered at the edge, personalised with client-side fetching or islands.
- **Authenticated pages** — rendered at origin or in a regional server, `private` caching, session-scoped.
- **Per-user fragments** — fetched after the shell renders, from a small endpoint, cached briefly.

Getting this wrong produces either a slow authenticated app or a security incident, and the choice belongs in the design document, not in a header someone copies from a blog.

## Application-level caching

Where most stale-data bugs live. Three rules:

1. **Cache the thing that changes least.** Cache a rendered fragment, not a page; a computed aggregate, not raw rows.
2. **Name the invalidation.** Every cached value has a written answer to "when is this wrong?" If there is no answer, the value is not cacheable.
3. **Watch the hit rate.** A cache with a 20% hit rate is a complexity cost with no benefit. Instrument hits, misses, and evictions, and delete caches that do not pay for themselves.

The classic failure: a cache keyed only by resource id, ignoring the tenant, the user's permissions, or the requested fields. Two users, one key, one data leak. Cache keys must include every input that changes the output — and if that list is long, the cache is in the wrong place.

## Measuring delivery

Three numbers to watch:

- **TTFB at p75, segmented by region.** High TTFB in one region means a CDN or origin placement problem.
- **Cache hit ratio** at the edge for cacheable paths. Under 80% on static assets means something is misconfigured.
- **Repeat-visit load time**, which is where browser caching pays off. If repeat visits are not much faster than first visits, headers are wrong.

## A delivery checklist for a new deployment

- Assets fingerprinted, `immutable`, one-year cache.
- HTML `no-cache` or short TTL with revalidation.
- Compression enabled at the edge; verified with `curl -H 'Accept-Encoding: br' -I`.
- Personalised responses marked `private`.
- A purge path exists for the three pages the client edits most (prices, banners, policies).
- Security headers set at the edge.
- Region-segmented TTFB measured before launch, not after.

:::practice "Design a cache policy"
1. For a project you know, list five kinds of response: hashed asset, HTML shell, public API, personalised API, and an edited-by-client page.
2. Write the headers for each, and the invalidation method.
3. Implement the policy in the edge configuration and verify with `curl -I`.
4. Break it deliberately: deploy a change to the fingerprinted asset and confirm the HTML references the new hash.
5. Measure cache hit ratio and repeat-visit load time before and after.
:::

:::resources
WATCH | HTTP caching and CDN configuration for production (search: HTTP caching headers CDN cache control stale while revalidate) | https://www.youtube.com/results?search_query=HTTP+caching+headers+CDN+cache+control+stale+while+revalidate | write the four header policies from memory
READ | the chapter once more after the video | — | find the response that is cached without invalidation
:::

:::checklist
- Every cached resource has a written policy and a named invalidation method.
- Assets are fingerprinted and immutable; HTML is revalidated.
- Personalised responses are `private`, and cache keys include tenant and permissions.
- Edge compression, HTTP/2+, and security headers are verified, not assumed.
- TTFB and hit ratio are measured by region, with repeat-visit time as the proof.
