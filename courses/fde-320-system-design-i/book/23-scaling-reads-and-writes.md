# Scaling reads and writes

> Scale has two directions with different fixes. Reads replicate, writes partition, and confusing the two is how teams buy a sharding project they did not need.

## The order of attempts

Before adding machines, in this order:

1. **Make the query faster**: an index, fewer round trips, no N+1.
2. **Cache** the result, with a staleness budget.
3. **Add replicas** for read capacity.
4. **Move work off the request path** to a queue.
5. **Partition** the data.
6. **Shard** across machines.

Most systems stop at step 2 or 3. A shard is a permanent complexity, and it should be the last resort in a five-year plan, not the first.

## Reads

- Replicas for read capacity, with lag understood (Chapter 13).
- Cache at the CDN for anything public.
- Cache in memory for hot keys, with a version.
- Denormalise a read model for an expensive join, with one writer.

Measure hit rate and lag after each step. A replica that is idle means the bottleneck was elsewhere.

## Writes

Writes are harder:

- **Batch**: combine many small writes into one transaction.
- **Queue**: accept and process asynchronously.
- **Partition**: split a large table by time or tenant, keeping one database.
- **Shard**: split across databases by a key.

Each changes the consistency story, and the client should be told.

## Partitioning

Partitioning splits a table inside one database:

- **Range by time**: one partition per month. Old partitions are cheap to archive or drop.
- **Hash by tenant**: even distribution, with per-tenant queries hitting one partition.
- **List by status**: rarely useful, but good for archival.

Benefits: smaller indexes, faster vacuum, cheap retention. Costs: queries across partitions are slower, and unique constraints need the partition key.

Time partitioning plus a retention policy is the highest-value change for most growing systems.

## Sharding

Sharding splits data across independent databases:

- Choose the key with care: tenant id is usually right, user id if single-tenant users dominate.
- Ensure most queries hit one shard; cross-shard joins are painful.
- Plan for resharding from the start: a mapping table, not a hash mod N.
- Keep a routing layer so application code does not know the shard.

A shard key that spreads a single tenant across shards breaks the isolation that made sharding attractive.

## The hot key

Even a good shard key can concentrate load:

- One large tenant.
- One popular product.
- One viral item.

Fixes: a dedicated shard for the large tenant, a cache for the hot item, or splitting the hot item's counters. Detect with per-key metrics, not averages.

## Connection scaling

- Thousands of connections to Postgres is slower, not faster.
- Use a pooler (PgBouncer) with a small pool per service.
- Set maximum connections per instance, and alert before the limit.
- Prefer fewer, larger transactions over many tiny ones.

Connection exhaustion is a common "we need a bigger database" that is really a pool configuration.

## Caching tiers for scale

- Edge cache for static and public content.
- Application cache for computed responses.
- Database cache (buffer pool) sized to the working set.

Adding a cache to hide a bad query is a temporary fix; it becomes a permanent dependency.

## The scale test

At each step, ask:

- What is the new bottleneck?
- What is the cost per request now?
- What breaks at 10×?
- Can a single tenant still take the whole system down?

Write the answers into the capacity page (Chapter 7). Scaling is a sequence of bottlenecks, each removed in turn.

## The client conversation

- "We can serve 10× the current traffic with replicas and caching; the cost is X."
- "Beyond that, we shard by tenant, which takes N weeks and changes some reporting."
- "The current design is not the limit; the limit is the write path at Y per second."

Numbers and dates turn a scary word into a plan.

:::practice "Find the next bottleneck"
1. Measure reads and writes per second, and the current headroom.
2. Add a replica and measure whether read latency improves.
3. Partition one large table by month and measure vacuum and query time.
4. Identify the shard key you would use if forced, and why.
5. Write the three-line client conversation with numbers.
:::

:::resources
WATCH | Scaling reads and writes — replicas, partitioning, sharding (search: scaling database reads writes partitioning sharding) | https://www.youtube.com/results?search_query=scaling+database+reads+writes+partitioning+sharding | list the order of attempts
READ | the chapter's order of attempts after the video | — | place yourself in it
:::

:::checklist
- Query optimisation and caching come before replicas, and replicas before shards.
- Partitioning by time is used for retention and vacuum.
- A shard key is chosen in advance, with a mapping table for resharding.
- Connection pools are sized, not maximised.
- The next bottleneck and its date are written in the capacity page.
