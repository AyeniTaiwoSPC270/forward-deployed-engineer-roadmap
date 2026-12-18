# Queueing and Little's law

> Latency is not a property of a request. It is a property of a request plus everything already waiting, and the waiting grows faster than the load.

## Little's law

The one equation that explains most performance surprises:

```text
L = λ × W
```

- **L**: items in the system (in flight, queued, being served).
- **λ**: arrival rate (requests per second).
- **W**: average time in the system (seconds).

Rearrange and it answers practical questions:

- At 40 rps with a 250 ms average latency, you need 10 concurrent requests (L = 40 × 0.25).
- With 10 workers and a 500 ms average, capacity is 20 rps.
- With 10 workers at 40 rps, latency is at least 250 ms and rising.

Little's law holds for any stable system. It is the reason a pool of 20 connections cannot serve 200 rps at 500 ms.

## Why latency explodes near saturation

As utilisation approaches 100%, queue length grows without bound. A useful approximation for a single server:

```text
W ≈ service_time / (1 − utilisation)
```

- At 50%: latency is 2× the service time.
- At 80%: 5×.
- At 90%: 10×.
- At 95%: 20×, and unstable.

This is why a service that responds in 50 ms with no load takes 500 ms at 90% utilisation — and why "we have 10% CPU free" is not headroom.

The practical rule: keep utilisation at or below 60–70% at peak, and treat 80% as a warning.

## Queueing in the system, not just at the server

Queues exist at every layer:

- The load balancer's connection queue.
- The app server's thread pool.
- The database's connection pool.
- The database's internal lock queue.
- The client's retry buffer.

Each has a limit, and each behaves the same way: fine until it is not, then a cliff. A request that waits in five queues accumulates five waits.

## The retry multiplier

Retries add load exactly when the system is saturated:

```text
base load          100 rps
retry rate 20%     +20 rps
retry of retries   +4 rps
total             124 rps at 100 rps of real work
```

At 90% utilisation, that 24% extra is the difference between slow and down. Retry budgets and circuit breakers exist to stop this loop (Chapter 18).

## Timeouts and queueing

A timeout does not cancel the work; it stops waiting. The server may continue processing a request whose client has gone, which consumes capacity for nothing.

- Set server-side timeouts below client timeouts, so the server abandons work first.
- Propagate deadlines so downstream services can refuse work they cannot finish.
- Reject early when the queue is long, rather than accepting and failing later.

## Little's law for pools

Connection pools are queues:

- A pool of 20 with a 20 ms query time: 1,000 queries/s theoretical, 700 practical.
- A pool of 20 with a 200 ms query: 100 queries/s, and requests wait.

The fix is not always a bigger pool. Postgres has a connection limit, and too many connections make it slower. Usually the fix is fewer, faster queries, or a pooler in front.

## Backpressure and load shedding

When the queue is long, the kindest response is a fast rejection:

- Return `503` with `Retry-After` when the queue exceeds a threshold.
- Shed low-priority work first.
- Keep a small reserve of capacity for critical requests.

Accepting everything and failing slowly is the worst outcome: users wait, then fail, and the system stays saturated.

## Autoscaling and its delay

Autoscaling reacts to a signal, with a delay:

- Metric lag (1–2 minutes).
- Instance start time (30–90 seconds).
- Warm-up (caches, connection pools).

So autoscaling helps a sustained rise and does nothing for a spike. Plan capacity for the spike, autoscale for the trend, and use a queue to absorb the difference.

## Measuring queueing

- **Concurrency**: requests in flight, per service.
- **Queue depth** and **wait time**, separately from service time.
- **Utilisation** per resource: CPU, connections, locks.
- **p95 and p99 latency** versus throughput, plotted together.

The plot of latency against throughput is the most useful capacity chart there is. The knee is where the design stops working.

## A worked story

An API at 300 rps with p95 120 ms is fine. A marketing campaign doubles traffic to 600 rps. p95 becomes 900 ms, then timeouts start, then retries.

The arithmetic: 20 workers × 1/0.12 = 166 rps capacity at that latency, already exceeded before the campaign. The service was running at 180% of its queueing capacity, and the 120 ms figure was measured at low load.

Fix: more workers (or faster queries) to raise capacity to 500 rps, a load shedder at 80% utilisation, and a retry budget. The number that mattered was concurrency, not CPU.

:::practice "Apply Little's law"
1. Measure your average latency and rps; compute in-flight requests.
2. Compare with your pool and worker counts; find the mismatch.
3. Compute latency at 50%, 80%, and 90% utilisation.
4. Add a queue-depth metric and a load shedder.
5. Plot latency against throughput in one load test.
:::

:::resources
WATCH | Queueing theory for engineers — Little's law and utilisation (search: little's law queueing theory latency utilization system design) | https://www.youtube.com/results?search_query=little%27s+law+queueing+theory+latency+utilization+system+design | state the equation
READ | the chapter's utilisation table after the video | — | compute your own
:::

:::checklist
- In-flight requests are computed from Little's law and match the pools.
- Utilisation is kept at or below 70% at peak.
- Server timeouts are shorter than client timeouts, and deadlines propagate.
- Load shedding protects critical requests at high queue depth.
- Latency versus throughput is measured, and the knee is known.
