# Rate limits and quotas

> Every API has a limit, and most limits are lower than the documentation suggests. A client that respects limits deliberately is a client that keeps working at 2 a.m.

## The kinds of limit

- **Requests per second/minute** per key, per tenant, or per endpoint.
- **Burst limits**: a token bucket allows a short spike, then enforces the average.
- **Concurrent requests**: a cap on in-flight calls.
- **Daily quotas**: a hard count, often tied to a plan.
- **Data quotas**: bytes, rows, or records.
- **Cost limits**: a monthly spend cap at the vendor.

A vendor may enforce all of these, and the response headers are the only contract.

## Reading the headers

```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1723540000
Retry-After: 12
```

- Read the remaining count on every response and slow down when it is low.
- Prefer the vendor's clock (`Reset`) to yours; device and server clocks drift.
- On `429`, obey `Retry-After` exactly, with a small jitter.
- If the vendor sends no headers, assume a conservative limit and discover it in staging, not production.

Never treat `429` as a permanent error. It is an instruction to wait.

## Client-side limiting

The most reliable rate limiter is on your side, before the request:

- **A token bucket per key and per tenant**, at or below the vendor's published limit.
- **A concurrency cap**, sized to the vendor's connection limit.
- **A queue in front of the limiter**, so work waits rather than failing.
- **Priority**: interactive requests ahead of bulk jobs.

```ts
await limiter.acquire(key, tokens = 1);   // blocks until a token is available
try { return await call(); } finally { limiter.release(key); }
```

A shared limiter prevents two workers from each believing they are within budget.

## Backpressure into the queue

When the limit binds, work should wait in a queue with visible depth, not pile into memory.

- Cap queue depth; beyond it, reject with a clear error and a retry hint.
- Separate queues per priority and per tenant.
- Measure the age of the oldest waiting item, and alert on it.

A queue that grows silently is a rate-limit outage in slow motion.

## Bulk operations

Bulk imports and backfills are where quotas die:

- **Batch** where the API supports it: 100 records per call beats 100 calls.
- **Paginate** with the smallest page that is efficient; large pages cost memory and time.
- **Checkpoint** progress, so a failed bulk run resumes instead of restarting.
- **Throttle** to a fraction of the limit, leaving headroom for interactive traffic.
- **Schedule** outside business hours, when latency matters less.

Always test a bulk job against the vendor's sandbox at production volume. A 10,000-record import that works at 10 will fail at scale.

## Quotas and the plan

Quotas are commercial as well as technical:

- Know the plan's limits in writing, including the overage behaviour (block, throttle, or charge).
- Instrument usage against the quota, with a projection for the month.
- Alert at 70% and 90% of a daily or monthly quota, to a person who can act.
- Include the cost-per-operation in the integration's documentation, so the client can plan.

A forward deployed engineer who can say "this integration costs about £0.03 per order and uses 12% of the API quota" is worth more than one who cannot.

## Multi-tenant fairness

One customer can consume the whole limit. Prevent it:

- Per-tenant buckets, each capped at a share.
- A global bucket that the per-tenant buckets draw from.
- A fair queue: round-robin across tenants rather than first-come.
- A maximum in-flight per tenant.

Fairness is a feature: a large customer's import must not make a small customer's page slow.

## Handling a limit change

Vendors reduce limits with little notice. Defend:

- Keep the limit in configuration, not hard-coded.
- Alert when `429` rates rise; that is the signal.
- Have a plan for when the new limit is below your needed rate: queue, batch, or negotiate.

The integration should survive a 50% limit reduction with degraded latency, not failure.

## Testing the limiter

- Send at exactly the limit: no 429.
- Send at twice the limit: queued, not failed.
- Return `429` with `Retry-After`: the client waits and retries once.
- Exhaust a per-tenant bucket: other tenants unaffected.
- Simulate a quota drop: the alert fires before failure.

These five tests take an afternoon and remove most rate-limit incidents.

:::practice "Build a limiter"
1. Implement a token bucket per key with a configurable rate and burst.
2. Read the vendor's headers and lower the rate when remaining is low.
3. Add a bounded queue with priority for interactive calls.
4. Add per-tenant fairness and a maximum in flight.
5. Run the five tests above against a fake that returns 429.
:::

:::resources
WATCH | Rate limits and quotas — token buckets, headers, and fairness (search: api rate limiting token bucket client side backoff) | https://www.youtube.com/results?search_query=api+rate+limiting+token+bucket+client+side+backoff | list four kinds of limit
READ | your vendor's rate limit documentation | — | write the real numbers
:::

:::checklist
- The client limits itself below the vendor's published rate.
- `429` and `Retry-After` are handled as instructions, not errors.
- Bulk jobs batch, checkpoint, and run below the limit with headroom.
- Quotas are monitored with 70% and 90% alerts.
- Fairness exists between tenants, and limits live in configuration.
