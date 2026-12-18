# Bulkheads and isolation

> In a ship, a bulkhead stops one flooded compartment from sinking the vessel. In an integration, isolation stops one slow vendor, one heavy tenant, or one bad job from taking everything else down.

## The shared-resource failure

Most cascading failures are not caused by the failing component. They are caused by shared resources:

- One connection pool for all dependencies; the slow one takes every connection.
- One thread or worker pool for all jobs; the image resize job blocks invoice sync.
- One queue for all events; a poison message at the head blocks a partition.
- One database for all tenants; a bulk import locks a table.
- One rate limiter shared across calls; the bulk job starves interactive work.

The failing dependency is the trigger. The shared resource is the weapon.

## Isolating connections

- One pool per dependency, sized to that dependency's concurrency limit.
- A pool timeout, so waiting for a connection fails fast.
- A maximum in-flight per dependency, enforced before the request.
- Separate pools for interactive and bulk traffic, even to the same dependency.

The result: a vendor outage saturates one pool, returns errors from that integration, and the rest of the system continues.

## Isolating workers

- Separate worker pools per job class: sync, media, email, reports.
- Per-class concurrency and timeouts.
- Separate queues, so a backlog in one class does not delay another.
- A maximum runtime per job, with a kill and a retry.

If the infrastructure is a single process, at least size the concurrency per class and give each a separate queue. The isolation is logical before it is physical.

## Isolating tenants

A multi-tenant integration must not let one customer consume shared capacity:

- A per-tenant in-flight cap.
- A per-tenant queue share with fair scheduling.
- A per-tenant rate limit that draws from a global one.
- A noisy-tenant detector: usage above N standard deviations for an hour, alerted.

Bulk imports for one tenant go to a separate queue with lower priority, so their latency does not affect others.

## Isolating data

- **Schemas per tenant** or row-level security, so a query cannot cross tenants (Chapter 3).
- **Separate storage** for large blobs; a media bucket should not share a disk with the database.
- **Separate caches** per tenant where the data is sensitive, to avoid a cache-key bug leaking data.

Data isolation is a security property before it is a performance property.

## Isolating deploys

- Deploy one service per boundary, so a change to the billing integration does not restart the web app.
- Use feature flags to separate deploy from release (Chapter 6 of the mobile book has the same rule).
- Keep migrations additive and backwards compatible, so a rollback is possible.

A monolith can still be isolated logically, but the deploy blast radius is larger and should be acknowledged.

## Priority and load shedding

When capacity is short, something must wait. Decide in advance:

1. **Critical**: payments, authentication, safety data.
2. **Interactive**: pages a user is waiting for.
3. **Background**: sync, reports, exports.
4. **Bulk**: imports, backfills.

Under pressure, shed from the bottom. A system that treats all work equally fails at the wrong thing first.

Implement with separate queues and worker shares, not with an `if` in the middle of a request.

## The failure you should rehearse

Once per quarter, break one thing on purpose:

- Block one vendor's domain and confirm only that integration degrades.
- Fill one tenant's queue and confirm others are unaffected.
- Kill all media workers and confirm sync continues.
- Slow the database and confirm timeouts, not a hang.

Record what users saw. The rehearsal is the evidence that the isolation works, and it takes an hour.

## Measuring isolation

- Per-dependency error rate and latency, not a single aggregate.
- Per-tenant throughput and latency.
- Queue depth and age per class.
- Worker saturation per pool.
- Time to recover for each dependency after a failure.

An aggregate dashboard hides exactly the failure you are trying to prevent.

:::practice "Isolate one thing"
1. Split your connection pools per dependency and add a pool timeout.
2. Create a second queue for bulk jobs with lower concurrency.
3. Add a per-tenant in-flight cap.
4. Block one dependency and record what degrades and what does not.
5. Add per-dependency metrics to the dashboard.
:::

:::resources
WATCH | Bulkheads and isolation — pools, queues, and load shedding (search: bulkhead pattern isolation resilience microservices) | https://www.youtube.com/results?search_query=bulkhead+pattern+isolation+resilience+microservices | list five shared resources
READ | your architecture diagram, once, looking for shared pools | — | mark one unsafe share
:::

:::checklist
- Connection pools are per dependency, with timeouts.
- Worker pools and queues are separate per job class.
- Tenants have in-flight caps and fair scheduling.
- Work has four priority classes and sheds from the bottom.
- One isolation failure is rehearsed each quarter and recorded.
