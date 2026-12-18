# Failure modes

> Big systems rarely fail because one component broke. They fail because the response to a broken component was worse than the component.

## The catalogue

- **Timeout cascade**: A waits for B, B waits for C, all timeouts expire together.
- **Retry storm**: every client retries, multiplying load at the worst moment.
- **Thundering herd**: a cache expires and every request recomputes.
- **Metastable failure**: the system stays broken after the trigger is removed, because queues and retries keep it saturated.
- **Poison message**: one message fails forever and blocks a partition.
- **Hot partition**: one shard takes most of the traffic.
- **Connection exhaustion**: a slow dependency holds every connection.
- **Cascading deploy**: a bad release rolls out to all instances before anyone notices.
- **Silent data loss**: writes acknowledged but not durable.

Each has a pattern that bounds it, and each pattern has a cost.

## The metastable failure

The most dangerous, because restarting does not help:

1. A dependency slows.
2. Queues fill, workers block.
3. Clients retry; the queue grows faster.
4. The dependency recovers, but the backlog and retries keep the system at 100%.
5. Only shedding load or dropping the backlog restores it.

Defences: bounded queues, retry budgets, circuit breakers, and a documented "stop the inflow" operation.

## Timeouts and deadlines

- Every call has a timeout.
- Downstream timeouts are shorter than upstream ones.
- Deadlines propagate, so a service knows it has 200 ms left and refuses work it cannot finish.
- A timeout does not cancel the work; the server should stop when the client is gone.

Without deadlines, a chain of 5-second timeouts becomes 25 seconds of waiting and holding resources.

## Retry, carefully

- Retry only idempotent operations, or operations with a key.
- Jitter the backoff.
- Budget the retries per request and per dependency.
- Retry at one layer, not three.
- Stop retrying when a breaker is open.

The arithmetic from Chapter 8: at 90% utilisation, a 20% retry rate is an outage.

## The hot partition

- One tenant, one celebrity, one popular product.
- Caused by a key that concentrates traffic.
- Fixed by a better key, a cache for the hot item, or a dedicated lane.

Detect it: per-key metrics, not just per-endpoint. A p99 by tenant reveals what an average hides.

## Poison messages

- One message fails parsing or validation forever.
- It blocks a partition if processed in order.
- Fix: attempt count, then dead-letter, with an alert and a replay path.

Never retry forever; a poison message plus unlimited retries is a partition outage.

## Deploys as a failure mode

- A rolling deploy replaces instances one by one; new code must work with old data and old clients.
- A bad config change is faster and worse than a bad code change.
- A migration that locks a table stops the app.

Defences: backwards-compatible changes, canary releases, feature flags, and a rollback that is one action.

## Silent loss

The worst kind, because it is discovered late:

- Acknowledging a write before it is durable.
- A fire-and-forget publish with no error handling.
- A queue with no dead-letter and no age metric.
- A batch job that logs an error and continues.

Detection: reconciliation (Chapter 17 of the integrations book) and a metric for "expected versus actual".

## The failure matrix

For each dependency, write what happens at each severity:

| Dependency | Slow | Failing | Down |
|---|---|---|---|
| Payment provider | queue, show pending | fail clearly | disable checkout |
| Email provider | queue | retry with backoff | queue and alert |
| Search | fall back to SQL | degrade results | hide search |
| Database replica | route to primary | route to primary | serve stale |

The matrix is the design; the code is its implementation.

## Game days

Once a quarter, break something in staging and watch:

- What alerted, and how fast.
- What the user saw.
- How long to recover.
- What the runbook got wrong.

A game day that finds nothing is either too gentle or too late in the project.

## The review questions

- What is the timeout chain, and where does it exceed the user's patience?
- What happens to retries when a dependency is at 100%?
- Which queue can grow without bound?
- Which write is acknowledged before it is durable?
- What does the runbook say to do first, and is that still right?

:::practice "Break it on purpose"
1. Write the failure matrix for your dependencies.
2. Add a deadline header and propagate it.
3. Set a bounded queue with a shedder.
4. Kill one dependency in staging and record the user impact.
5. Update the runbook with what you learned.
:::

:::resources
WATCH | Failure modes — cascades, retries, and metastable states (search: cascading failures retry storm metastable failure patterns) | https://www.youtube.com/results?search_query=cascading+failures+retry+storm+metastable+failure+patterns | list five failure modes
READ | the chapter's failure matrix after the video | — | fill it in
:::

:::checklist
- Every dependency has a defined behaviour when slow, failing, and down.
- Timeouts and deadlines propagate, and downstream is shorter.
- Queues are bounded, with a shedder and a dead-letter path.
- No write is acknowledged before it is durable.
- A game day is run quarterly, and the runbook is updated from it.
