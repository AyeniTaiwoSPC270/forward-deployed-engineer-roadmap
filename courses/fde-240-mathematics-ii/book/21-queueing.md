# Queues: the mathematics of waiting

> Every system you deploy is a queue. The surprising part is not that queues form, it is how violently they grow as utilisation approaches one.

## Little's law

Three quantities, one identity:

```
L = λ · W
```

L is the average number of items in the system, λ the arrival rate, W the average time in the system. It holds for any stable system, with any distribution, with no assumptions beyond stability.

```python
def little(arrival_rate, time_in_system):
    return arrival_rate * time_in_system
```

Consequences you can use immediately. If a service handles 20 requests/s and each takes 100 ms, there are on average 2 requests in flight. If your connection pool is 2 and arrival is bursty, requests wait. If the queue holds 50 and arrival is 30/s with 1 s service, W is at least 50/30 ≈ 1.7 s before you count service.

Little's law is also how you check a dashboard: concurrency should equal throughput times latency. When the three numbers disagree, one of them is measured wrong, and that discrepancy is usually the actual bug.

## Utilisation, and the cliff

Define ρ = λ / μ where μ is the service rate. For a single server:

```
W = 1 / (μ − λ)
```

At ρ = 0.5, the wait is 2 service times. At 0.8, 5. At 0.9, 10. At 0.95, 20. At 0.99, 100.

```python
def mm1_wait(lam, mu):
    if lam >= mu:
        raise ValueError("unstable: arrivals exceed service")
    return 1 / (mu - lam)
```

This is the single most useful formula in operations, and the most ignored. "We are at 90% CPU, it is fine" is a statement that latency is ten times the service time. The last 5% of capacity costs more latency than the first 90%.

The practical rule: plan for ρ ≤ 0.7 for latency-sensitive services, and treat anything above 0.8 as a capacity incident waiting to happen.

## Why variance matters as much as the mean

The M/M/1 wait depends only on the mean. Real systems are worse, because variability inflates the queue. The Pollaczek–Khinchine formula for M/G/1:

```
W = (1/μ) + ρ · (1 + C²) / (2 · (μ − λ))
```

where C² is the squared coefficient of variation of service time. If service times are uniform (C² ≈ 0.08), the queue is much shorter than if they are heavy-tailed (C² = 4), at the same mean.

This is why a service with a p99 of 2 seconds but a mean of 100 ms behaves worse than its mean suggests: the tail *is* the variance, and the variance determines the queue.

Engineering consequences: reduce tail latency (timeouts, hedged requests), not just the mean. Shard hot keys. Avoid one slow dependency holding a worker while faster requests queue behind it.

## Multiple servers

With c servers, utilisation is ρ = λ / (cμ), and the wait falls sharply with c at the same utilisation, because a free server absorbs a burst:

```
W_q(M/M/c) ≈ (ρ^(√(2(c+1))) / (c(1 − ρ))) · (1/μ)
```

The approximation is good enough to build intuition: more servers are superlinearly better for waiting. Four small workers beat one big one at the same total capacity, and that is why horizontal scaling improves latency even when CPU utilisation is unchanged.

Counterpoint: more servers mean more coordination, more connections, more partial failures. The queue gets better and the system gets more complex, and both are real.

## Queue discipline and priorities

FIFO is fair and simple. It is also wrong when requests differ in importance: a health check queued behind a batch job is an outage.

Options.

**Priority queues.** Short or important requests first. Risk: starvation of low-priority work.

**Shortest-job-first.** Minimises average wait, requires knowing the size in advance (or estimating it), and starves long jobs.

**Admission control.** Reject early when the queue is full. A fast 503 is better than a timeout after 30 seconds, for both the user and the system.

**Load shedding by deadline.** Drop requests whose deadline cannot be met. This keeps the system useful under overload instead of uniformly slow.

The governing principle: under overload, do less work well rather than all work badly.

## Timeouts, retries, and the failure spiral

Three mechanisms interact badly.

**Retries multiply load.** If every request retries three times at 30% failure, the effective arrival rate triples just as capacity is degraded. The system that was at 80% utilisation goes to 240%.

**Timeouts release capacity late.** A request that waits 30 seconds before timing out held a worker for 30 seconds. Under load, long timeouts convert a transient slowdown into a full outage.

**Retry storms synchronise.** Without jitter, all clients retry at the same instant, and the second wave is worse than the first.

The standard defences: exponential backoff with full jitter, a retry budget (retries as a fraction of total requests), a circuit breaker that fails fast when the dependency is down, and timeouts that are shorter than the caller's timeout, cascading down the chain.

## Estimating capacity

A worked example. An endpoint serves 200 requests/s at peak, average service time 40 ms, target p99 under 300 ms.

- Required concurrency by Little's law: 200 × 0.04 = 8 workers minimum.
- To keep ρ ≤ 0.7, provision 8 / 0.7 ≈ 12 workers.
- Headroom for a 2× traffic spike: 24 workers, or autoscaling that reacts in under a minute.
- If service time has a heavy tail (p99 = 800 ms), the effective concurrency during bursts is higher; add 30–50%.

Write the arithmetic down. "We need 24 workers because 200 rps × 40 ms / 0.7 with a 2× spike margin" is a capacity plan; "we bumped it to 32" is a hope.

## What this chapter is really about

Queues are where probability meets operations. The formulas are short; the discipline is in measuring arrival rate and service time separately, noticing variance, and planning for the knee rather than the average. An FDE who can do that arithmetic prevents more incidents than one who can debug faster.

:::practice "Measure and predict a queue"
1. Measure arrival rate and service time for a service you run. Compute ρ and the M/M/1 wait. Compare with the observed p50.
2. Compute Little's law concurrency and compare with the dashboard.
3. Double the arrival rate in a load test. Measure the wait at ρ = 0.5, 0.8, 0.9. Compare with the formula.
4. Add jitter to service times and observe the change in the queue at the same mean.
5. Implement retries with and without backoff, and measure the amplification under 30% failure.
6. Write a capacity plan: required concurrency, headroom, spike margin, in five lines.
:::

:::resources
WATCH | Queues: the mathematics of waiting — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+queues+mathematics+waiting | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I compute utilisation before declaring capacity healthy, and I know the knee is near 0.8.
- I measure arrival rate and service time separately and check Little's law against the dashboard.
- My retries use jitter, a budget, and a circuit breaker.
:::
