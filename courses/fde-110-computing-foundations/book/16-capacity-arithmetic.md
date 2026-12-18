# Capacity: doing the arithmetic

> "Will it hold?" is a maths question with a small number of terms. Most engineers answer it with adjectives, and then discover the answer in production.

Capacity planning has a reputation for being advanced. In practice, for the systems in this programme, it is four multiplications and one division, and the value is not precision — it is knowing which term dominates.

This chapter gives you the arithmetic, three worked examples, and the habit of writing the numbers down before the design is final.

## The four quantities

| Quantity | Symbol | Unit | Where it comes from |
|---|---|---|---|
| Arrival rate | λ | requests/second | product estimate or measurement |
| Service time | S | seconds/request | measurement, or a profile |
| Concurrency | L | requests in flight | λ × S (Little's law) |
| Capacity | C | requests/second | workers ÷ service time |

**Little's law** is the whole of queueing theory you need this year:

```
L = λ × S
```

If 50 requests arrive per second and each takes 0.2 s, there are on average 10 requests in the system. That number is what you size connection pools, worker counts and memory for. It is exact for any stable system, and it is embarrassingly useful.

**Utilisation** is `λ × S / workers`. At 70% utilisation, queues are short. At 90%, they grow quickly and non-linearly. At 100%, they grow forever, and the system does not slow down gracefully — it fails.

:::box amber "The knee"
Response time stays flat as utilisation rises to about 70%, then bends upward sharply. The bend is called the knee, and systems sized for "average load" sit just past it. Plan for peak at 60–70% utilisation, and you get graceful behaviour under surprise; plan for 95% and a single slow query becomes an outage.
:::

## Worked example 1: a web app on one VPS

The app serves 20 requests/second at peak. Each request takes 40 ms of CPU and 15 ms waiting on the database.

- CPU concurrency: `20 × 0.040 = 0.8` cores. One core is enough, barely.
- Database concurrency: `20 × 0.015 = 0.3`, so a pool of 5 connections is ample.
- Memory: 80 MB per worker × 4 workers = 320 MB, plus the OS and Postgres at 300 MB → about 700 MB. A 1 GB VPS fits.

Now double the traffic: 40 rps needs 1.6 cores of CPU, so two cores, and the single-core VPS becomes the bottleneck before memory does. That is the answer to "what breaks first", and it is a sentence, not a shrug.

## Worked example 2: the dashboard that "needs 8 GB"

A customer asks for 8 GB because "the dashboard is slow". Measurement says: 12 queries per page load, each 30 ms; 30 concurrent users; the app uses 150 MB per worker.

- Database concurrency: `(30 users / 5 s think time) = 6 rps × 0.030 = 0.18`. Trivial.
- App concurrency: `6 × 0.4 s = 2.4`, so 4 workers.
- Memory: `4 × 150 MB = 600 MB`, plus Postgres shared buffers 512 MB → 1.2 GB.

The dashboard does not need 8 GB. It needs 2 GB and a cache in front of the twelve queries, because twelve round trips per page is the actual problem. The arithmetic turned a hardware request into a design fix — which is usually cheaper and always more honest.

## Worked example 3: the nightly job

A job reads 4 million rows, transforms them, writes 400,000. It must finish in the 6-hour window.

- Reading: 4M rows × 200 bytes = 800 MB. At 100 MB/s from disk, 8 seconds. Not the problem.
- Transforming: measured at 20 µs per row → 80 seconds. Not the problem.
- Writing: 400k inserts at 0.5 ms each = 200 seconds. Fine.
- **But**: a naive implementation opens a transaction per row, at 5 ms each → 2,000 seconds, 33 minutes. Still fine. And a Python loop over 4M rows with an ORM at 40 µs per row → 160 s.

The arithmetic says the job fits in 10 minutes, so if it takes 5 hours in production, the cause is not volume; it is an N+1 query or a missing index. The numbers give you the right question.

## The memory budget is the design

On this programme's machines, memory is the constraint that decides architecture. The budget is a table you write before coding:

| Component | Per unit | Units | Total |
|---|---|---|---|
| App worker | 120 MB | 4 | 480 MB |
| Postgres | 300 MB | 1 | 300 MB |
| Redis | 80 MB | 1 | 80 MB |
| OS + SSH | 250 MB | 1 | 250 MB |
| Headroom (30%) | — | — | 330 MB |
| **Total** | | | **1.44 GB** |

If the target machine has 1 GB, this design does not fit, and the answer is fewer workers or a smaller database buffer — decided now, on paper, instead of at 03:00 in a container that gets killed.

## Cost arithmetic

Cloud bills are `quantity × price`, and the quantities are the three from chapter 12:

```
monthly compute  = hours × vCPU × price_per_vCPU_hour
monthly memory   = hours × GB × price_per_GB_hour
monthly egress   = GB out × price_per_GB
```

A small app on a $6 VPS: $6. The same app on a managed platform with 2 instances at $7 each plus a $19 database: $33. Serverless at 1 million requests/month with 200 ms and 256 MB: about $0.20 of compute, but a cold start on every quiet period. The arithmetic does not say which is better; it says what each costs, which is the beginning of a decision you can defend.

Egress is the term that surprises: 500 GB/month of images at $0.09/GB is $45 — more than the server. Compress, cache, or move the images to a provider with cheaper egress, and the bill changes shape.

## Why 70% utilisation is not "30% spare"

A server at 70% CPU sounds comfortable. It is not, and the reason is the single most counter-intuitive fact in capacity planning: **waiting time grows faster than utilisation, and it explodes near the limit.**

The simplest model is a queue with random arrivals and random service times (M/M/1). The average time in the system is

```
W = S / (1 − ρ)
```

where S is the average service time and ρ is utilisation (arrival rate divided by capacity). Put numbers in it:

| Utilisation ρ | W as a multiple of S |
|---|---|
| 50% | 2× |
| 70% | 3.3× |
| 80% | 5× |
| 90% | 10× |
| 95% | 20× |
| 99% | 100× |

If one request takes 50 ms of CPU and the server is 90% busy, the average time from arrival to completion is 500 ms, not 55 ms. Nothing in the server is slow. The queue is.

This is why a service that is fine in testing falls over in production at the same nominal load: testing was at 30% utilisation, production peaks at 85%, and the same code produces a tenfold difference in latency. It is also why autoscaling on CPU utilisation is a trap — by the time you are at 80%, the queue has already formed, and new instances take thirty seconds to appear.

### Little's law

The other half of the arithmetic is exact arithmetic, and it holds for any stable system:

```
L = λ × W
```

The number of requests in the system (L) equals the arrival rate (λ) multiplied by the average time each spends in it (W).

Three uses. **Predict concurrency**: 50 requests per second with a 200 ms average response means 10 requests in flight, which is the number of workers or connections you need. **Diagnose**: if you measure 200 requests in flight and the arrival rate is 50 per second, the average time in system is 4 seconds, which tells you where to look. **Sanity-check a claim**: a service promising 1,000 requests per second at 100 ms needs 100 concurrent workers, and if it has 8, the promise is false.

### Worked example 4: the API that needed four workers, not forty

An internal API serves 40 requests per second at peak. Each request spends 20 ms on the CPU and 100 ms waiting on a database query. The team has 40 worker processes, one per concurrent request they measured, and the CPU is at 90%.

The diagnosis is not "add workers". The CPU time per second is 40 × 20 ms = 0.8 CPU-seconds, so fewer than one core is genuinely busy. The 90% figure is per-worker runaway accounting, or the measurement is of a single-core container throttling. Either way, the queue is the problem, not the worker count.

By Little's law, concurrency is 40 × 0.12 s = 4.8 requests in flight. Four to six workers suffice if the database call is asynchronous; forty workers are forty database connections competing for the same pool, which is why the query time is drifting up. Reducing workers would, counter-intuitively, reduce latency.

The fix: a connection pool sized to the database's capacity, async I/O so a worker is not blocked while waiting, and a timeout on the query so a slow one cannot hold a worker forever. The capacity plan becomes: 40 rps × 0.02 s of CPU = 0.8 cores, so two cores with headroom; 40 rps × 0.12 s = 4.8 in flight, so a pool of eight. That is a plan someone can review, and it is four lines long.

### The utilisation target

What utilisation should you run at? It depends on the cost of a slow response and the cost of spare capacity, but the honest default for a request-serving system is **50–70% at peak**, with the peak measured over a short window, not a monthly average. Above 80%, queueing dominates and every variance in traffic becomes an incident. Below 30%, you are paying for idle hardware and should probably consolidate.

The same arithmetic applies to databases, connection pools, thread pools and disk. Anywhere requests queue for a shared resource, the curve is the same: flat, then steep, then vertical. The engineering skill is to know which side of the knee you are on, and to measure rather than assume.

## The three questions to answer on paper

Before any design review, write these three lines:

1. **Peak requests per second**, and where the number came from.
2. **Service time per request**, measured or estimated, and what dominates it.
3. **The first thing to break at 2×**, with the arithmetic that shows it.

A design with those three lines is reviewable. A design without them is a preference. The difference shows up in interviews, in code review, and in the 03:00 call.

:::practice "Size your own project"
Take the app you will build in FDE-200 (a page, an API, a database). Assume 50 users, 5 requests each per minute, 100 ms per request, 100 MB per worker. Compute the concurrency, choose a worker count, and write the memory budget. Then double the users and say what breaks first. Put the three lines in your log; they will be the first three lines of your first design document.
:::

## Where this goes next

Term 2 builds the software; Term 3 deploys it under load. The arithmetic in this chapter is the bridge: it is how you turn "it should be fine" into "it will be fine at 40 requests per second, and the database is the bottleneck at 80". The difference between those two sentences is the difference between a demo and an engineer.

The appendix after this chapter is the printed reference: latency numbers, ports, status codes, the diagnostic ladder and the glossary. Print it, and keep it where you work.

:::resources
WATCH | Capacity: doing the arithmetic — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+capacity+doing+arithmetic | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
