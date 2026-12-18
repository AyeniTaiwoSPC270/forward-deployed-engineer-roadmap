# Third-party failure

> Your vendor's uptime is in your product's uptime, unless you build the boundary so that it is not. The circuit breaker is how you stop making a bad situation worse.

## The three behaviours under failure

When a dependency slows or fails, most systems do one of three things, and two are wrong:

1. **Keep trying at full rate.** Retries pile up, threads block, queues fill, and your service fails too. This is a cascading failure.
2. **Fail everything immediately.** Users lose access to features that do not need the vendor.
3. **Degrade deliberately.** Some features work, some are queued, some show an honest message, and the rest of the system stays up.

The third is the design goal, and it requires deciding, in advance, what is essential.

## The circuit breaker

A breaker has three states:

- **Closed**: calls pass through. Count failures.
- **Open**: calls fail fast without touching the dependency. Start a timer.
- **Half-open**: after the timer, allow a few trial calls. Success closes the breaker; failure reopens it.

```ts
const breaker = {
  state: 'closed', failures: 0, openedAt: 0,
  threshold: 0.5, window: 20, openMs: 30_000,
};
```

Rules that make breakers work:

- **Per dependency, per operation type.** One breaker for "read products" and another for "create order".
- **Fail fast**: throw a typed error immediately, so callers can fall back.
- **Half-open with a small number of trials**, not full traffic.
- **Reset the counter on success**, and use a rolling window rather than a lifetime count.
- **Expose the state** as a metric and on a status page.

A breaker without a fallback just fails faster. The value comes from what the caller does next.

## Fallbacks that are honest

For each dependency, decide:

- **Serve stale data** from a cache, labelled with its age.
- **Queue the write** and confirm later (the outbox).
- **Disable the feature** with a clear message and a retry.
- **Use a degraded path**: manual entry, a different provider, a batch process later.

Never invent data. A discount calculated locally when the pricing service is down is a financial incident. A "price unavailable, retry in a minute" is a product.

## Timeouts as a first defence

The breaker depends on calls failing in bounded time. Without timeouts, calls hang, connections exhaust, and the breaker never gets a failure signal.

- Set timeouts shorter than the caller's patience.
- Use a connection pool with a bounded size; a hung dependency should not consume every connection.
- Reject work when the pool is exhausted rather than queueing indefinitely.

## Retry storms and load amplification

A retry multiplies load exactly when the dependency is weakest. Control it:

- Retry budgets (Chapter 9), not unlimited retries.
- Retry only at one layer.
- Circuit breakers to stop retries entirely when the dependency is down.
- Jitter to avoid synchronised retries.
- Shed load at the edge when queues grow.

The measure: when the vendor is down, your request rate to them should fall, not rise.

## Bulkheads

Isolate resources so one dependency cannot consume everything:

- **Separate connection pools** per dependency.
- **Separate worker pools** for different job classes; a slow image job must not block invoice sync.
- **Tenant limits**, so one client's bulk import does not starve others.
- **Queue separation** per priority.

A bulkhead turns a total outage into a partial one. It is cheap to implement with separate pools and expensive to retrofit under pressure.

## When the vendor is down and you cannot wait

Some integrations cannot be queued: a card authorisation, a stock reservation at checkout. Options:

- **A fallback provider** for the same capability, with a routing rule. Complex, and requires the provider's consent and testing.
- **A local decision with later reconciliation** when the business allows it (offline-capable field work).
- **A clear stop**: do not take the order, and say why. Sometimes the correct product decision is to stop.

Deciding this in advance, with the client, is the whole job. Deciding it during an outage produces a bad patch.

## Dependency health

Know the state of each dependency before your users tell you:

- Call success rate, latency p50/p95/p99, timeouts, breaker state.
- Vendor status pages, subscribed and routed to a channel.
- Synthetic checks from a different network, so your own VPC does not hide the problem.
- Contract tests on a schedule, to catch a silent change.

A vendor status page alone is insufficient: it says "operational" while your specific endpoint fails. Your own numbers are the truth.

## The post-incident question

After an outage, ask four questions:

1. What did our users see, minute by minute?
2. Which features degraded, and which stayed up?
3. Did our retries amplify the vendor's problem?
4. What would have made this invisible to users?

The answers become the next design change. An integration that has never had this conversation has never been tested.

:::practice "Break a dependency on purpose"
1. Add a breaker around one vendor call with a threshold and an open duration.
2. Implement a fallback: stale cache, queued write, or a clear message.
3. Block the vendor's domain at the network level and watch what users see.
4. Add a separate connection pool for the slow dependency.
5. Write the four post-incident questions and answer them for the drill.
:::

:::resources
WATCH | Third-party failure — circuit breakers, fallbacks, and bulkheads (search: circuit breaker pattern fallback bulkhead resilience) | https://www.youtube.com/results?search_query=circuit+breaker+pattern+fallback+bulkhead+resilience | draw the three breaker states
READ | your client's vendor contract, SLA section | — | note the actual remedy
:::

:::checklist
- Each dependency has its own breaker with a typed fail-fast error.
- Every breaker has a defined fallback that does not invent data.
- Timeouts and bounded pools exist, so failures are bounded in time and resources.
- Dependencies are isolated by pool, worker, and queue where it matters.
- Dependency health is measured independently of the vendor's status page.
