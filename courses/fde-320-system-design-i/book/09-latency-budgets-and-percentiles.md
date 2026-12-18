# Latency budgets and percentiles

> Averages hide the users who leave. Latency is a distribution, and the design target is a percentile with a budget behind it.

## Why the average lies

Averages are dominated by the fast majority and hide the tail where the pain is:

- 100 requests: 99 at 50 ms, 1 at 5,000 ms. Average is 99 ms; one user waited five seconds.
- A p50 of 80 ms with a p99 of 2,000 ms means 1 in 100 requests is broken for a person.

For user-facing work, track p50, p95, and p99, and sometimes max. Set targets on p95 and p99, not on the mean, because the mean is the one number that is always improving while the product gets worse.

## The budget

Start with the user's tolerance and divide it:

```text
target p95 total       300 ms
  client network       40 ms
  TLS + edge           20 ms
  auth                 10 ms
  app logic            50 ms
  db (3 queries)       90 ms
  render/serialise     30 ms
  margin               60 ms
```

Each number is a commitment. When a query takes 150 ms instead of 30, the budget shows which item broke and by how much, and the review has a fact instead of an opinion.

## The three latency paths

Different operations have different physics:

- **In-memory or cached**: 1–10 ms. A cache miss should still be under 50 ms.
- **Database read**: 5–50 ms for indexed access; 100–500 ms for a scan.
- **Network call to another service or vendor**: 50–500 ms, and the tail is worse.

Never put a third-party call inside a latency-critical path without a cache, a timeout, and a fallback. Its p99 becomes your p99.

## Percentiles across services

Latency adds across serial calls, and percentiles do not simply add. A rough rule: if each stage has a p99 of X, the combined p99 is worse than X and less than the sum.

The practical consequence: a chain of five services with p99 100 ms each will not have p99 500 ms — it will be better at p50 and worse at the tail, because the chance that any stage is slow compounds.

Reduce the chain length before optimising any single link.

## Instrumenting correctly

- Record a histogram, not an average, with buckets that fit your target (1, 5, 10, 25, 50, 100, 250, 500, 1000 ms).
- Label by endpoint, method, status, and tenant class.
- Separate **queue time** from **service time**; they have different fixes.
- Measure from the client for the true user experience, and from the server for diagnosis.

A p95 computed from a histogram with 1-second buckets tells you nothing at a 200 ms target.

## The tail

- **Slow queries**: missing indexes, N+1, lock waits. Usually the top cause.
- **GC pauses**: language-dependent; watch memory pressure.
- **Cold caches**: after a deploy, latency spikes.
- **Noisy neighbours**: one tenant's batch job.
- **Retries**: a retry adds its own latency to the tail.
- **Connection acquire time**: the queue before the work.

Measure each. The tail has a small number of causes and they are fixed one at a time.

## Latency and load

Latency is a function of load (Chapter 8). Report them together:

- p95 at 20% utilisation and at 60% are different numbers.
- A target met at low load may be unreachable at peak.

State the load when you state the latency. "p95 200 ms at 300 rps" is a claim; "p95 200 ms" is a wish.

## Client-side latency

Users experience more than the server sees:

- DNS, TLS, connection setup.
- Download of assets.
- Parse and render.
- Main-thread blocking.
- Third-party scripts.

For web and mobile, the server's 100 ms can be a 2-second experience. Measure the user-perceived metric (LCP, TTI, time to interactive) alongside the server's.

## Latency budgets in the contract

- Publish a target per endpoint, with the load it assumes.
- Note the timeout the client should use.
- Note which endpoints are asynchronous and return `202`.
- Note the degradation behaviour: what the client sees when the budget is exceeded.

A client that knows the budget can design a loading state instead of a spinner.

## The review questions

- What is the p95 and p99 at peak, not at idle?
- Which stage dominates the p99?
- What is the budget, and which line is over it?
- What does the user see when a stage exceeds its budget?
- What is the latency after a cold start or a deploy?

:::practice "Budget one page"
1. Set a p95 target and decompose it into six stages.
2. Instrument a histogram with buckets around your target.
3. Separate queue time from service time in the metrics.
4. Find the dominant tail cause with one trace.
5. Write the latency claim with the load it assumes.
:::

:::resources
WATCH | Latency budgets and percentiles — tails, budgets, and load (search: percentile latency p95 p99 tail latency budget) | https://www.youtube.com/results?search_query=percentile+latency+p95+p99+tail+latency+budget | explain why the average lies
READ | the chapter's budget table after the video | — | build yours
:::

:::checklist
- Targets are set on p95 and p99, with the load stated.
- The budget is decomposed per stage and reviewed.
- Histograms have buckets around the target, and queue time is separate.
- The dominant tail cause is known and being fixed.
- Client-perceived latency is measured alongside server latency.
