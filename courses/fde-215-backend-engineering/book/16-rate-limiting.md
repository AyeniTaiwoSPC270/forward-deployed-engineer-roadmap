# Rate limits, quotas, and being a good citizen

> A rate limit is how a service survives its own success. It is also how you stop one client from consuming everything, and how you avoid taking down a dependency you do not own.

## Two directions

**Inbound**: limit what clients can call. Protects your capacity, enforces plans, and stops abuse.

**Outbound**: limit what you call. Protects a third party — and yourself, because their 429 or their ban is worse than your own throttle.

Both are the same algorithm with a different key: the client id, the API key, or the tenant.

## Algorithms

**Fixed window**: count per minute, reset at the boundary.

```python
key = f"rl:{client}:{int(time.time() // 60)}"
count = await redis.incr(key)
if count == 1:
    await redis.expire(key, 60)
if count > limit:
    raise HTTPException(429)
```

Simple, and it allows a burst of 2× at the boundary: 100 requests at 12:00:59 and 100 at 12:01:00.

**Sliding window log**: store timestamps, count those within the window. Exact, and memory grows with the limit.

**Sliding window counter**: interpolate between two fixed windows. Good approximation, constant memory. The usual production choice.

**Token bucket**: a bucket of capacity C refills at rate r; each request takes a token. Allows bursts up to C while enforcing the average r. This is what most APIs mean by "100 requests per minute, burst 20".

**Leaky bucket**: a queue drained at a constant rate. Smooths traffic rather than allowing bursts.

For an API, token bucket is usually the right semantic: clients get a burst allowance and a sustained rate.

```python
async def allow(key: str, rate: float, burst: int) -> bool:
    now = time.time()
    tokens, last = await get_state(key)
    tokens = min(burst, tokens + (now - last) * rate)
    if tokens < 1:
        await set_state(key, tokens, now)
        return False
    await set_state(key, tokens - 1, now)
    return True
```

Do the read-modify-write atomically, with a Lua script or `WATCH`/`MULTI`. Without atomicity, concurrent requests each see the same token count and the limit leaks.

## Where to enforce it

**At the edge** (nginx, API gateway, CDN): cheap, before your application does any work, and it protects everything behind it. Coarse: it knows IP and headers, not tenants or users.

**In the application**: knows the identity, can apply different limits per plan, can return a useful error with a retry-after. Costs a request's worth of work before rejecting.

**Both**: the edge stops floods, the application enforces fair use per identity.

The common mistake is enforcing only in the application, so a flood still consumes connection slots, TLS handshakes and worker time.

## What to return

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 12
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1719849600
```

`Retry-After` is the one that matters: a client that knows when to retry does not hammer. The others let well-behaved clients self-pace.

Also document the limits. An undocumented limit discovered in production is an incident for the client, and a support ticket for you.

## Keys, and the fairness problem

The key determines who shares a limit.

**By IP**: simple, and wrong behind a corporate NAT where a thousand users share one address. Also wrong for IPv6, where a client can rotate addresses.

**By API key**: the right unit for a business relationship, and the plan maps to a limit.

**By user id**: fair, requires authentication, and does not protect the login endpoint itself.

**By tenant plus endpoint**: protects a shared dependency (the search cluster) from one tenant's heavy use.

Rate limit at the level of the thing you are protecting. Protecting the login endpoint is per-IP and per-account; protecting the search cluster is per-tenant; protecting a partner integration is per-key.

## Login and abuse

A rate limit on authentication is a security control, not a performance one.

- **Per account**: 5 failed attempts, then exponential lockout. Prevents credential stuffing against one user.
- **Per IP**: 20 attempts per minute. Prevents a dictionary attack from one source.
- **Generic errors**: "invalid credentials", never "no such user" — the message itself is an enumeration oracle.
- **Constant-time comparison**, and a dummy hash when the user does not exist, so timing does not leak either.

```python
if user is None:
    verify_password(password, DUMMY_HASH)   # same work as a real check
    raise HTTPException(401, "invalid credentials")
```

## Outbound: being a good client

When calling a third-party API:

- **Respect `Retry-After`** and their documented limits, even if your code could go faster.
- **Backoff with jitter** on 429 and 5xx.
- **A circuit breaker**: after n consecutive failures, stop calling for a cooldown period. Protects them and frees your workers.
- **A semaphore** to cap your own concurrency, so a fan-out does not become a flood.
- **Batching** where the API supports it; 100 requests of one item is 100 times the overhead.
- **Caching** responses that are safe to cache.

The failure to avoid: your retry logic turning a 30-second blip at the provider into a 10-minute outage for both of you.

## Distributed limits

With ten instances, an in-process counter gives each instance its own limit, so the effective limit is 10× what you intended. Options:

**A shared store** (Redis): accurate, adds a network hop per request, and the store becomes a dependency. Mitigate by checking locally first and only consulting Redis when near the limit.

**Sticky routing**: same client to the same instance, so a local counter works. Fragile under scaling and restarts.

**A central gateway**: the limit lives in one place, and the application trusts it.

For most systems, Redis with a Lua token bucket is the pragmatic answer, and the local pre-check keeps the common case cheap.

## Testing a limit

Two tests.

**Correctness**: send limit+1 requests, assert the last gets 429 and the headers are right. Then wait for the window and assert it recovers.

**Concurrency**: fire 2× the limit simultaneously from many clients and assert the number admitted is at most the limit. This is the test that catches a non-atomic implementation, which passes the sequential test every time.

:::practice "Limit an endpoint"
1. Implement a fixed-window limiter in Redis; send limit+1 requests and observe the boundary burst.
2. Replace it with a token bucket; verify the burst allowance and the sustained rate.
3. Fire 2× the limit concurrently and check the atomicity.
4. Add `Retry-After` and the `X-RateLimit-*` headers.
5. Rate limit login per account and per IP; verify the error does not enumerate users.
6. Add a circuit breaker to an outbound call and simulate failures.
:::

:::resources
WATCH | Rate limits, quotas, and being a good citizen — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+rate+limits+quotas+being+good+citizen | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Limits are enforced at the edge as well as in the application.
- 429 responses carry `Retry-After`, and the limits are documented.
- Limit checks are atomic under concurrency, and outbound calls respect the provider's limits.
:::
