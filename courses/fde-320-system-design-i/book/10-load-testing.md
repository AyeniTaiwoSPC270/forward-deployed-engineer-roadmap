# Load testing that reports a number

> A load test is an experiment with a hypothesis. Without a hypothesis it is a demo that makes everyone feel good for an afternoon.

## The questions a load test answers

- What is the maximum throughput at an acceptable p95?
- Where does latency knee, and which resource saturates first?
- What happens at 2× the expected peak?
- What happens when one dependency is slow?
- How does the system recover after the load stops?
- Does the design meet the capacity page's claims (Chapter 7)?

Each question needs a test. "We load tested it" answers none.

## Types of test

- **Baseline**: a small, steady load, to confirm the system works and to calibrate.
- **Load**: expected peak, sustained for 30–60 minutes, to see steady-state behaviour, memory, and leaks.
- **Stress**: ramp until failure, to find the ceiling and the failure mode.
- **Spike**: jump from low to high in seconds, to test autoscaling and queues.
- **Soak**: 4–24 hours at moderate load, to find leaks and degradation.
- **Chaos**: normal load with a dependency broken, to test degradation.

Most teams run baseline and load. The valuable ones are stress and chaos, because they find the failures.

## Realistic traffic

A load test that hits one endpoint with identical requests measures a cache, not the system:

- Use a mix matching production proportions.
- Vary payload sizes and parameters, so caches do not serve everything.
- Authenticate realistically; do not reuse one token if auth is on the path.
- Include writes, not only reads, with unique keys.
- Use a realistic think time between requests per user.

Record the traffic mix in the test definition, so a later run is comparable.

## The environment

- Test on production-like hardware and data volume.
- Seed enough data that indexes and caches behave realistically: a table of 1,000 rows tests nothing.
- Disable or isolate side effects: no real emails, no real payments, no real vendor calls.
- Test through the same load balancer and TLS path as production, if possible.

A test on a laptop against an empty database produces a number that means nothing, and it is the most common mistake.

## What to measure

- Throughput achieved and errors.
- Latency p50, p95, p99, and max, over time.
- Resource utilisation: CPU, memory, connections, disk, network.
- Queue depth and wait time.
- Database: slow queries, lock waits, replication lag.

Plot them on a timeline. A single summary hides the moment the system changed behaviour.

## Reading the result

- **Linear region**: throughput rises, latency flat. Healthy.
- **Knee**: latency rises sharply with small throughput gains. The practical ceiling.
- **Collapse**: throughput falls while errors rise. Usually a queue, a lock, or a retry storm.

Find the knee. The capacity number you want is just below it, with headroom (Chapter 8).

## Common artefacts

- **Connection exhaustion**: the pool is the limit, not the CPU.
- **GC pauses**: sawtooth latency.
- **Cache warming**: a ramp-shaped latency curve at the start.
- **Test client saturation**: the generator, not the server, is the bottleneck. Check the generator's CPU.
- **Data skew**: one hot tenant dominates; test with realistic distribution.

Each artefact misleads unless you look at the resource metrics alongside the throughput.

## Testing failure under load

The most valuable run: normal load, one dependency slow or dead.

- Vendor latency at 2 seconds: does the app time out, queue, or degrade?
- Database replica lag at 30 seconds: do reads go stale?
- One instance killed: does the load balancer recover without errors?

Run it in staging, monthly. The result is a number too: "with the vendor at 2 s, p95 is 1.4 s and errors are 0.3%".

## Making it repeatable

- A script in the repository, with parameters for rate and duration.
- A seeded dataset, reproducible with one command.
- A stored report per run: date, commit, numbers, and the chart.
- A comparison against the previous run, in the same place.

Repeatability is what turns a load test into a regression test.

## Load testing in CI

A full load test is too slow for every commit. A smaller version works:

- A smoke load test on a preview environment, at 10% of peak, for two minutes.
- Fail if p95 is above the budget or errors exceed 0.1%.
- Run the full test before a major release and after any change to the data layer.

## The report

One page per run:

```text
Run: 2027-09-14, commit 4f21a9c
Load: 400 rps mixed, 60 min
p95: 182 ms (budget 200)   p99: 410 ms
Errors: 0.02% (all 503 at the shedder)
Bottleneck: database CPU at 68%
Knee: ~620 rps
Notes: cache hit 91%; connection pool peaked at 88/100
```

That paragraph is what a client or an on-call engineer needs, and it is what makes the next capacity decision possible.

:::practice "Run one honest test"
1. Write the hypothesis and the traffic mix before running anything.
2. Seed a realistic dataset.
3. Run baseline, load, and stress on production-like hardware.
4. Plot throughput and p95 on a timeline; find the knee.
5. Write the one-page report with the bottleneck and the next limit.
:::

:::resources
WATCH | Load testing — traffic mix, the knee, and honest reports (search: load testing methodology k6 throughput latency knee) | https://www.youtube.com/results?search_query=load+testing+methodology+k6+throughput+latency+knee | list the test types
READ | k6 or Locust documentation, "Scenarios" | — | write one scenario
:::

:::checklist
- Every load test starts from a written hypothesis.
- Traffic mix, data volume, and environment are production-like.
- Throughput, latency percentiles, and resources are plotted over time.
- The knee and the bottleneck are identified, with a capacity number.
- Failure-under-load is tested monthly, and reports are stored per run.
