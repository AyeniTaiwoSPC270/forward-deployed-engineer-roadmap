# Capacity: QPS, storage, and the working set

> Capacity planning is not predicting the future. It is knowing which number breaks first, and by how much.

## Three numbers per system

- **Throughput**: requests per second, sustained and at peak.
- **Storage**: bytes per day, bytes total, and the hot slice.
- **Working set**: the data that must be fast, usually recent plus active.

Everything else — replicas, shards, cache sizes — is derived from these three.

## Throughput

Compute from users, not from ambition:

```text
daily active users           250,000
sessions per user per day    1.4
requests per session         30
total requests/day          10,500,000
÷ 100,000 s/day             105 average rps
× peak factor 3             315 rps peak
```

Then split by endpoint, because a single average hides the hot path: 60% of requests are one list endpoint, and that endpoint is the one to optimise.

Also compute **reads per write**. Consumer systems are often 20:1 or more. That ratio decides whether you replicate, cache, or both.

## Storage

```text
writes/day        315 rps × 86,400 × 0.3 (write share) ≈ 8.2M rows/day
bytes per row     1.2 KB (with indexes)
per day           9.8 GB
per year          3.6 TB
hot window (30 d) 294 GB
```

Then decide:

- What is retained and for how long.
- What is archived to object storage.
- What is deleted, and by what job.

Retention is a design decision that saves more capacity than any optimisation.

## The working set

The working set is the part that must be served from memory or fast disk:

- Recent records (the last 30 days).
- Active tenants.
- The current day's events.

If the working set fits in RAM, the design is simple: one large machine with a warm cache. If it does not, you need partitioning, and the partition key becomes the most important decision in the system.

```text
working set 294 GB → one 512 GB machine with 128 GB cache is plausible
working set 3 TB   → shard by tenant, 8 shards of 400 GB
```

## The headroom rule

Plan for a load that leaves room:

- Target 50–60% utilisation at peak on the CPU, and 60–70% on the database.
- At 80%+ utilisation, queueing latency rises sharply (Chapter 8).
- During deploys, a replica is unavailable; the remaining capacity must absorb the load.

"Running at 90% to save money" is how a routine traffic spike becomes an outage.

## Capacity per component

For each tier, know the ceiling:

| Tier | Typical ceiling | Notes |
|---|---|---|
| App server | 1,000–10,000 rps | depends on work per request |
| Postgres (single) | 5,000–20,000 simple queries/s | writes are the real limit |
| Redis | 100,000+ ops/s | single-threaded per shard |
| Object storage | effectively unbounded | latency, not throughput |
| Third-party API | their limit | the real constraint |

Write your own numbers from a load test, not from a blog. Chapter 10 is how.

## The bottleneck, in order

Capacity problems appear in a predictable order:

1. **The database write path** — locks, indexes, WAL.
2. **The slowest query** — usually a missing index or an N+1.
3. **A third-party limit** — the vendor's rate limit.
4. **Network bandwidth** — for media or large payloads.
5. **CPU on the app tier** — for serialisation or crypto.
6. **Connection pools** — the classic hidden ceiling.

Know which one you are at now, and which one is next. The next one is where the design effort goes.

## Capacity and cost

- Cost per request, per GB stored, and per GB transferred.
- The cost curve at 10× volume: some services are linear, some step at a tier.
- The cost of a cold cache after a deploy or a failure.

A design that is cheap at 1× and unaffordable at 10× is a design for a different company. Say so in the review.

## Growth planning

- Track the growth rate monthly, not annually.
- Forecast the date when the current design hits 70% of a known ceiling.
- Put that date in the plan, with the work needed before it.
- Re-check quarterly; growth rates change.

"Six months before we need to shard" is a plan. "It will scale" is not.

## The capacity page

One page, in the repository:

```text
Peak rps:      315 (list: 190, detail: 60, write: 40)
p95 latency:   180 ms reads, 420 ms writes
Storage:       3.6 TB/year, 30-day hot window 294 GB
Working set:   294 GB, one primary + 2 replicas
Bottleneck:    write path, 22% of ceiling
Next limit:    connection pool at 400 rps
Growth:        +9%/month → revisit in 7 months
Cost:          £1,240/month, 68% database
```

That page answers most capacity questions in a review and prevents a lot of guessing.

## What capacity work is not

- Not a benchmark of your laptop.
- Not a projection five years out.
- Not a reason to build for a scale you will never reach.

It is the discipline of knowing your numbers, with a margin, and knowing what to do when they change.

:::practice "Build the capacity page"
1. Compute peak rps from users and sessions.
2. Compute storage for a year, and the 30-day hot window.
3. Estimate the working set and decide if it fits in memory.
4. Find your current bottleneck with one load test.
5. Write the capacity page and the date of the next limit.
:::

:::resources
WATCH | Capacity planning — QPS, storage, and bottlenecks (search: capacity planning system design qps storage working set) | https://www.youtube.com/results?search_query=capacity+planning+system+design+qps+storage+working+set | compute your peak rps
READ | your database's connection limit, once | — | find the real ceiling
:::

:::checklist
- Peak rps, storage, and the working set are known numbers.
- Reads per write inform the replication and caching plan.
- The design runs at 50–60% of peak capacity.
- The current bottleneck and the next one are named.
- A capacity page exists with a growth forecast and a review date.
