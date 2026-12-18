# Caching, and the two hard problems

> Caching is not a performance trick; it is a second copy of the truth with an expiry. Every decision is about how stale that copy may be, and who is responsible when it is wrong.

## Start with the header

Before adding Redis, check what HTTP already gives you. A response with the right headers is cached by browsers, CDNs and proxies without any server-side state.

```python
@app.get("/products/{id}")
async def product(id: int, response: Response):
    p = await repo.get(id)
    if p is None:
        raise HTTPException(404)
    etag = hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()[:16]
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304)
    response.headers["ETag"] = etag
    response.headers["Cache-Control"] = "public, max-age=60, stale-while-revalidate=300"
    return p
```

Four headers, four behaviours:

**`Cache-Control: public, max-age=60`**: any cache may keep it for 60 seconds.

**`private`**: only the browser, not a CDN, for user-specific data.

**`no-store`**: never cache. Correct for anything with a security or freshness requirement.

**`ETag` + `304`**: revalidate cheaply; the client keeps its copy unless the hash changed.

Most "we need a cache" problems for read-heavy endpoints are solved here, and the invalidation is automatic because the ETag changes with the data.

## Server-side caching patterns

**Cache-aside**: read cache, miss, read database, write cache, return.

```python
async def get_product(pid: int):
    key = f"product:{pid}"
    if (cached := await redis.get(key)) is not None:
        return json.loads(cached)
    p = await repo.get(pid)
    await redis.set(key, json.dumps(p), ex=60)
    return p
```

**Write-through**: write cache and database together. Consistent, slower writes, and a partial failure leaves them disagreeing.

**Write-behind**: write cache, flush later. Fast and lossy.

**Read-through**: the cache library loads on miss. Same as cache-aside with the code in a library.

The default is cache-aside with a TTL. It is simple, and the failure mode (stale for at most the TTL) is understood.

## Invalidation

Three strategies, in order of increasing correctness and cost.

**TTL only.** Stale for up to the TTL, and no coordination. Right for product catalogues, config, and anything where a minute of staleness is invisible.

**Explicit delete on write.** After updating the record, `DEL` the key. Correct until a write path forgets, which happens the moment a second service writes the table.

```python
await repo.update(pid, data)
await redis.delete(f"product:{pid}")
```

**Versioned keys.** Include a version or the updated_at in the key: `product:42:v7`. Old entries expire naturally, and there is no delete to forget. Requires knowing the version when reading, which is usually one extra lookup — often from the same row you are caching, which defeats it unless the version is in the URL.

**Delete, do not update**, on write: writing a new value from an application that has a stale read is how caches get poisoned. Delete and let the next read populate.

## The stampede

A popular key expires; a thousand requests miss simultaneously and hit the database at once. The database, sized for the cached rate, falls over.

Three fixes.

**A lock on the miss**: one request recomputes, the others wait or serve stale.

```python
lock_key = f"lock:{key}"
if await redis.set(lock_key, "1", nx=True, ex=10):
    try:
        value = await compute()
        await redis.set(key, value, ex=60)
    finally:
        await redis.delete(lock_key)
else:
    await asyncio.sleep(0.05)
    return await get_product(pid)   # retry the cache
```

**Probabilistic early expiry**: refresh slightly before expiry, with randomness, so one request refreshes while others still hit.

**Serve stale while revalidating**: return the stale value and refresh in the background. `stale-while-revalidate` does this at the HTTP layer.

## What not to cache

**Authorisation decisions**, unless the cache is keyed by user and invalidated on permission change. A cached "allowed" outliving a revocation is a security incident.

**Anything with a per-user view of shared data.** The classic bug: caching a response that includes the current user's name, served to the next user.

**Data that must be exact**: balances, inventory counts at checkout, anything that decides money. Cache the display, not the decision.

**Writes.** A cache in front of a write path adds a failure mode without a speed benefit.

**Results of expensive queries that change constantly.** A cache with a 5-second TTL on a query that takes 4 seconds saves nothing.

## Cache keys

The key is the contract. It must include every input that changes the output.

```python
def key(*parts) -> str:
    return "v3:" + ":".join(str(p) for p in parts)
```

Include a version prefix so a schema change can invalidate everything at once by bumping it. Include the tenant, the locale, the user where relevant, and the query parameters that matter.

The bug to avoid: `f"user:{id}"` for a response that also depends on the `Accept-Language` header. Two users with different locales share a cached page, and one of them sees the wrong language.

## Measuring

A cache is worth having only if you can state three numbers.

**Hit rate**: hits / (hits + misses). Below 50% is usually a key or TTL problem.

**Latency saved**: (miss latency − hit latency) × hits.

**Staleness**: how often a read returns data older than the tolerance. Sample and compare against the source.

If the hit rate is 20%, the cache adds a network hop to 80% of requests and makes things slower. That is a common outcome of caching something with a low repeat rate.

## Redis, specifically

- **Persistence**: `appendonly yes` if losing the cache on restart is unacceptable — but then it is a database, with database obligations.
- **Eviction**: `maxmemory-policy allkeys-lru` for a cache; without a policy, writes fail when memory fills.
- **TTL on everything**: a key without a TTL is a leak.
- **Namespaces and versions**: one Redis for several services needs key prefixes.
- **Do not use it as a queue** unless you accept the delivery semantics; `BRPOPLPUSH` is a queue with sharp edges.

## The decision record

For each cache, write four lines: what is cached, the key, the TTL, and what goes wrong when it is stale. If the fourth line is "money is wrong", the TTL is wrong.

That record is the difference between a cache and an intermittent bug that nobody can reproduce.

:::practice "Cache one endpoint"
1. Add `ETag` and `Cache-Control` to a read endpoint; verify a 304 on revalidation.
2. Add a Redis cache-aside layer with a 60-second TTL; measure the hit rate under a realistic mix.
3. Delete the key on write and verify the next read is fresh.
4. Simulate a stampede by expiring a hot key under load; measure database QPS.
5. Add a per-key lock and repeat.
6. Write the four-line decision record for the cache.
:::

:::resources
WATCH | Caching, and the two hard problems — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+caching+two+hard+problems | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- HTTP caching headers are used before any server-side cache is added.
- Every key includes all inputs that change the output, and every key has a TTL.
- I can state the hit rate and the staleness tolerance for every cache I run.
:::
