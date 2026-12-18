# Caching: layers, invalidation, and hit rates

> A cache is an admission that recomputing is expensive. The design question is not whether to cache, but what breaks when the cached copy is wrong.

## The layers

- **Client**: browser cache, mobile disk cache. Fastest, and the hardest to invalidate.
- **CDN or edge**: static assets and cacheable responses. Controlled by headers.
- **Application memory**: a process-local LRU. Fast, per-instance, inconsistent across instances.
- **Shared cache**: Redis or Memcached. Consistent across instances, one network hop.
- **Database buffer pool**: the database's own cache. Invisible, and the largest win.

Each layer multiplies hit rate; each adds a staleness window. Know which layer answered, or you cannot debug a stale read.

## What to cache

Cache data that is read often and changes rarely:

- Reference data: price lists, countries, categories.
- Rendered fragments that are expensive to compute.
- Session and authorisation lookups.
- API responses that tolerate a short staleness.

Do not cache data where a stale read causes a wrong decision: an account balance at withdrawal, stock at checkout, a permission change. Cache the *lookup*, not the *decision*.

## Cache keys

A key must include everything that affects the value:

- The entity and id.
- The tenant, always.
- The user, when the response is personalised.
- The version or locale, when the value varies.
- The query parameters that matter.

A missing tenant in the key is a data leak. A missing locale is a bug report. A missing version is a stale read that survives a deploy.

```text
product:{tenant}:{id}:v3:{locale}
```

Never use a key you cannot enumerate or debug.

## Invalidation strategies

- **TTL**: expire after N seconds. Simple, bounded staleness, no coordination.
- **Write-through**: update the cache on write, in the same path.
- **Write-behind**: update asynchronously. Fast, and can lose writes.
- **Explicit delete on change**: publish an invalidation for the key.
- **Versioned keys**: a new version creates a new key, old ones expire.

Most systems should use TTL plus explicit invalidation on write for the data that matters, and nothing else.

## The stampede

A popular key expires and 1,000 requests recompute it at once:

- **Single flight**: one request computes, others wait for it.
- **Probabilistic early refresh**: refresh slightly before expiry, at random.
- **Locking**: a short lock on the key, with a timeout.
- **Stale-while-revalidate**: serve the stale value while one request refreshes.

A cache that causes a database spike every 60 seconds is worse than no cache.

## TTLs that make sense

- Static reference data: hours to a day, with a version in the key.
- User profile: minutes, invalidated on change.
- List pages: 30–60 seconds.
- Counts and aggregates: minutes, labelled as approximate.

Write the TTL and the staleness it implies next to each cache. "Stale by up to 60 seconds" is a product decision; unknown staleness is a bug.

## Cache and consistency

- **Read-your-writes**: after a write, either update the cache or invalidate it before responding.
- **Replica lag**: a cache filled from a replica can be older than the primary.
- **Multi-instance**: an in-memory cache on instance A is not invalidated when B writes.

The pattern that works: a shared cache with explicit invalidation on write, and local caches only for data that is safe to be stale.

## Hit rate and cost

- Measure hits and misses per layer, and the latency of each.
- A 90% hit rate still means 10% of requests hit the back end at full cost.
- Track the cache's memory and eviction rate; a high eviction rate means the working set is larger than the cache.

A cache with a 40% hit rate and a 30 ms lookup may be slower than the 20 ms query it replaced.

## Caching authenticated and personalised data

- Never cache an authenticated response in a shared cache unless the key includes the user and the response is clearly private.
- Set `Cache-Control: private` for personalised responses.
- Be careful with CDNs: a misconfigured cache header can serve one user's page to another.

This is the most common cache-related security incident, and it is a one-line header away.

## Warming and cold starts

- A new instance starts with an empty local cache; the first requests are slow.
- Warm the critical keys at startup, or accept a short degradation.
- After a deploy, expect a latency spike; factor it into the deploy plan.

A rolling deploy that replaces all instances quickly causes a cache stampede on the shared tier.

## When not to cache

- When the data must be correct, always.
- When the hit rate would be low; complex keys and tiny values rarely pay.
- When invalidation would be more complex than the query.
- When the query is already fast; a 2 ms query does not need a cache.

The discipline: measure first, cache second, and write down what stale means.

:::practice "Instrument one cache"
1. Pick one expensive read and measure its hit rate and latency.
2. Add a TTL and a versioned key with the tenant.
3. Add single flight or stale-while-revalidate for the hot key.
4. Invalidate explicitly on write, and test read-your-writes.
5. Document the staleness window in the API docs.
:::

:::resources
WATCH | Caching — layers, invalidation, and stampedes (search: caching strategies invalidation cache stampede ttl) | https://www.youtube.com/results?search_query=caching+strategies+invalidation+cache+stampede+ttl | list the five layers
READ | the chapter's invalidation list after the video | — | choose one for your data
:::

:::checklist
- The cache layer is known, and each layer's hit rate is measured.
- Keys include tenant, user, version, and locale where relevant.
- Invalidation is explicit on write, with a stated staleness window.
- Stampede protection exists for hot keys.
- Personalised responses are never served from a shared cache.
