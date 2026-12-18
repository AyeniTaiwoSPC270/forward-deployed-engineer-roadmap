# Resilience patterns and their cost

> Resilience is not a library you add. It is a set of decisions about what to do when a dependency is not there, and each decision costs something.

## The patterns

- **Timeout**: bounded waiting.
- **Retry with backoff**: handle transient failures.
- **Circuit breaker**: stop calling a failing dependency.
- **Bulkhead**: isolate resources.
- **Load shedding**: reject work rather than queue it forever.
- **Fallback**: serve a degraded but useful answer.
- **Hedged request**: send a second copy after a delay, use the first response.
- **Queue**: accept and process later.

Each has a failure mode of its own when misapplied.

## Timeout

- Cost: a legitimate slow request is killed.
- Risk: set too low, and you fail work that would have succeeded.
- Rule: set at the p99.9 of the dependency plus margin, and shorter downstream.

## Retry

- Cost: extra load, and duplicates without idempotency.
- Risk: retry storms and cascades.
- Rule: only transient errors, jittered, budgeted, one layer.

## Circuit breaker

- Cost: a recoverable dependency is not tried while open.
- Risk: without a fallback, it fails faster with no benefit.
- Rule: per dependency and operation, half-open trials, metrics exposed.

## Bulkhead

- Cost: idle capacity in some pools.
- Risk: too many pools, each too small to be efficient.
- Rule: separate the classes that matter (interactive, bulk, per critical dependency), and size them.

## Load shedding

- Cost: some users get an error.
- Risk: shedding the wrong work, or too early.
- Rule: priority classes, shed from the bottom, return `503` with `Retry-After`.

## Fallback

- Cost: complexity, and data that may be stale or partial.
- Risk: inventing data, which is worse than an error.
- Rule: only fallbacks that are honest; label the staleness.

## Hedged requests

- Cost: more load on the dependency, by design.
- Risk: doubles traffic on a struggling service.
- Rule: only for idempotent reads, with a small percentage, and a cap.

## Combining them

The standard stack for a third-party call:

```text
timeout 2s → retry 2× with jitter → breaker → fallback (cache or queue)
```

In that order, because a retry inside a timeout is bounded, a breaker stops retries when the dependency is down, and the fallback decides what the user sees.

## The cost table

| Pattern | Protects against | Costs |
|---|---|---|
| Timeout | hanging calls | false failures |
| Retry | transient errors | load, duplicates |
| Breaker | cascades | skipped recovery |
| Bulkhead | resource starvation | idle capacity |
| Shedding | collapse | rejected users |
| Fallback | unavailability | staleness, complexity |
| Queue | spikes | latency, backlog |

A review should name which rows the design uses and why. A design that claims all seven has probably not thought about any.

## Resilience is not free

Each pattern adds:

- Configuration to tune.
- Metrics to watch.
- Failure modes of its own.
- Code that must be tested.

Add the ones that address a real failure you have seen or expect, and write down the expected behaviour. A timeout you cannot explain in a review is a timeout that will be tuned by rumour.

## The dependency budget

A page that calls five dependencies, each with retries and fallbacks, is hard to reason about. Limit the chain:

- Aggregate where possible (one call returning what the page needs).
- Cache the parts that do not change per request.
- Move non-critical work off the request path.

Fewer dependencies is the most effective resilience pattern there is.

## Testing resilience

- Each pattern has a unit test: timeout fires, breaker opens, shedder rejects.
- Each has an integration test with a failing fake.
- Each has a runbook entry: what it looks like in production.
- One game day exercises them together.

Patterns without tests are decorations.

## The honest claim

A client will ask: "is it resilient?" The honest answer is a list:

- "If payments are down, checkout is disabled with a message; orders already placed are queued."
- "If search is down, we fall back to database search with a banner."
- "If the vendor is slow past 2 seconds, we serve cached data labelled as such."

That list is worth more than a diagram, and it is the output of the cost table above.

:::practice "Justify three patterns"
1. Pick three dependencies and choose a pattern for each.
2. Write the failure behaviour and the cost.
3. Implement the timeout-breaker-fallback stack for one.
4. Test each with a failing fake.
5. Write the three-line honest claim for the client.
:::

:::resources
WATCH | Resilience patterns and their costs (search: resilience patterns timeout retry circuit breaker bulkhead tradeoffs) | https://www.youtube.com/results?search_query=resilience+patterns+timeout+retry+circuit+breaker+bulkhead+tradeoffs | list the seven patterns
READ | the cost table once more after the video | — | pick three rows
:::

:::checklist
- Each pattern in use has a stated cost and a test.
- The stack is ordered: timeout, retry, breaker, fallback.
- The dependency chain is short, and non-critical work is off the request path.
- No fallback invents data; staleness is labelled.
- The resilience claim is a list of behaviours, not an adjective.
