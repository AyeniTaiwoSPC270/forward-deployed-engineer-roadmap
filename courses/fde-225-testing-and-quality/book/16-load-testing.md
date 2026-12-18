# Load, stress, and the numbers that decide

> A load test is not a benchmark. It is an experiment with a hypothesis about where the system breaks, and it is worthless without a baseline, a realistic workload, and a decision attached.

## Four kinds of test, four questions

**Load**: does it meet the target at expected peak? Run at 1× peak for longer than the peak lasts.

**Stress**: where does it break, and how? Ramp until failure, and record the failure mode — errors, timeouts, or a slow collapse.

**Soak**: does it degrade over hours? Memory leaks, connection leaks, log growth and disk fill only appear with duration.

**Spike**: what happens when traffic triples in ten seconds? Autoscaling lag, queue growth, and retry storms are spike phenomena.

Each answers a different question, and running the wrong one produces a number nobody can use. "We did a load test" without naming which question is not a result.

## The workload model

The commonest failure is a test that hammers one endpoint with uniform requests. Real traffic is a mixture with a distribution.

Model three things.

**The mix.** What fraction of requests hit each endpoint? Take it from production logs, not from intuition; the slow endpoint is rarely the one you think.

**The shape.** Arrival pattern: constant, diurnal, or spiky. A constant-rate test underestimates queueing, because queues are driven by bursts.

**The data.** Users with 10 items and users with 10,000 behave differently. Use a realistic distribution of IDs, and avoid the cache-warm single-user pattern that makes everything look fast.

```python
# a rough mix model
MIX = [("/search", 0.45), ("/product/{id}", 0.35), ("/cart", 0.15), ("/checkout", 0.05)]
```

Write the mix down and version it. When the test result changes, you need to know whether the system or the model changed.

## The metrics that matter

**Throughput** in requests per second, at a stated latency target. "3,000 rps" alone is meaningless if p99 was 4 seconds.

**Latency percentiles**: p50, p95, p99, and the maximum. Report all four; the mean hides the tail, and the tail is what users complain about.

**Error rate**, split by status code. A system that returns 503 quickly can look fast in average latency while failing a third of requests.

**Saturation**: CPU, memory, connections, queue depth, and the pool that runs out first. The bottleneck resource is the finding.

```python
def percentile(xs, p):
    xs = sorted(xs)
    if not xs:
        return 0
    k = int(round((p / 100) * (len(xs) - 1)))
    return xs[k]
```

Always report coordinated omission if you are measuring with a closed-loop tool: when the system slows, a closed-loop client sends fewer requests, which hides the latency those requests would have suffered. Use an open-loop generator (constant arrival rate) or correct the numbers.

## Reading the curve

Plot latency against throughput. It is flat, then it bends, then it goes vertical.

```
rps   p50    p99
500   12ms   40ms
1000  14ms   55ms
1500  18ms   90ms
2000  40ms   400ms
2200  300ms  3000ms
2300  errors
```

The knee is where the slope changes — here around 1,500–2,000 rps. Capacity planning happens at the knee, not at the last point before errors. Provision for peak at or below the knee, with margin.

The shape also diagnoses the cause. A sudden cliff usually means a pool exhausted or a queue saturated. A gradual rise means contention. Errors before saturation mean a timeout or a rate limit upstream.

## A test you can trust

Six requirements.

1. **A baseline.** Run against the current version first, on the same hardware, with the same data.
2. **A single change at a time** when comparing. Two changes and you cannot attribute the difference.
3. **Warm-up excluded** from the measurement window.
4. **Long enough** to reach steady state — at least several minutes, longer for soak.
5. **Isolated environment.** A shared staging box with another team's job running is not a measurement.
6. **Recorded configuration**: instance type, data volume, test script version, commit SHA.

Without these, the numbers move 30% between runs and every comparison is a coin flip.

## Interpreting a regression

Latency doubled after a deploy. Where to look, in order:

1. **Error rate and retries.** Retries inflate measured latency even when the server is fine.
2. **Saturation.** Did CPU, connections or queue depth rise at the same throughput? Then the change made work more expensive.
3. **Query count.** An N+1 added to a hot path shows up as more queries at flat CPU.
4. **Payload size.** A larger response costs bandwidth and serialisation.
5. **Dependency latency.** Check the downstream p99; your latency may be their queue.
6. **GC or memory.** A leak changes pause behaviour over the run, not at the start.

The mistake is to profile first. The metrics usually name the cause before the profiler is needed.

## Turning a load test into a regression test

A one-off load test decays. Keep a small version in CI: a fixed workload, a fixed dataset, and a threshold on p95 and throughput. Fail the build when it regresses by more than 20%.

```yaml
- name: perf smoke
  run: |
    k6 run --vus 20 --duration 60s perf/smoke.js
    python perf/check.py --max-p95 250 --min-rps 400
```

CI machines are noisy, so keep the workload small and the threshold loose; the goal is catching a 2× regression, not measuring precisely. Precise measurement happens on dedicated hardware, on a schedule, with results stored so trends are visible.

## Reporting

One page, four parts:

- **Question and configuration**: what was tested, against which commit, with what data.
- **The curve**: throughput against p95/p99, with the knee marked.
- **The bottleneck**: which resource saturated first, with evidence.
- **The decision**: the capacity limit, the headroom, and the change to make.

"We can serve 1,800 rps at p99 under 200 ms with 6 instances; the bottleneck is the database connection pool at 100; we recommend a pooler before the next traffic increase" is a load test. "p99 was 180 ms" is a data point.

:::practice "Break something on purpose"
1. Pick an endpoint and write a workload model from real access logs.
2. Run a baseline at 1× expected peak for five minutes; record p50/p95/p99 and error rate.
3. Ramp to failure and plot latency against throughput. Identify the knee.
4. Name the first saturated resource and prove it with a metric.
5. Fix one bottleneck and rerun. Measure the improvement.
6. Write the one-page report with a capacity number and a recommendation.
:::

:::resources
WATCH | Load, stress, and the numbers that decide — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+load+stress+numbers+decide | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every load test states its question, workload model, and configuration.
- I report p95/p99 and error rate, never average latency alone.
- Capacity is planned at the knee, not at the point of failure.
:::
