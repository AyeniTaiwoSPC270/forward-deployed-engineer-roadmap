# When one table gets too big

> Scaling a database is a sequence of decisions, and most teams jump to the last one. Exhaust the cheap options first; sharding is the expensive one.

## The ladder

In order of cost, cheapest first:

1. **Fix the queries.** Missing index, bad plan, N+1. This is free and often sufficient.
2. **Add memory.** More cache means fewer disk reads. Cheap and reversible.
3. **Add replicas** for read traffic. Cheap, with a consistency cost.
4. **Partition** large tables. Moderate, transparent to the application in most cases.
5. **Archive** old data out of the hot table. Moderate, and often the real answer.
6. **Cache** hot results in Redis or the application. Moderate, with invalidation risk.
7. **Shard** across multiple primaries. Expensive, and it changes the application.
8. **Change the database technology.** Most expensive; it changes the team.

The failure mode is jumping to 7 or 8 because it is interesting. Most "we need to shard" problems are a missing index and a table holding six years of data nobody queries.

## Partitioning

Split one logical table into physical pieces by a key, usually time or tenant.

```sql
CREATE TABLE events (
  id bigint, tenant_id int, created_at timestamptz, payload jsonb
) PARTITION BY RANGE (created_at);

CREATE TABLE events_2027_01 PARTITION OF events
  FOR VALUES FROM ('2027-01-01') TO ('2027-02-01');
```

Benefits: queries with a date filter touch one partition; old partitions can be dropped instantly instead of a slow `DELETE`; indexes are smaller and fit in memory; vacuum is per-partition.

Costs: a query without the partition key scans all partitions; unique constraints must include the partition key; too many partitions (thousands) slows planning; cross-partition joins are less efficient.

The rule of thumb: partitions of 10–100 GB, tens to low hundreds of partitions. A partition per day for a high-volume table, per month for a moderate one.

```sql
-- retention becomes instant
DROP TABLE events_2026_01;
```

That single line replaces a `DELETE` that would take hours, bloat the table, and hold locks. For time-series data, partitioning is usually the highest-value schema decision available.

## Archiving

Before partitioning, ask whether the data needs to be in the hot table at all.

A support tool querying the last 90 days does not need five years inline. Move older rows to an archive table or object storage, keep a union view for the rare historical query, and the hot table shrinks by 80%.

The cost is a second place to look and a policy for retention. That is usually cheaper than sharding, and it is reversible.

## Sharding

Splitting rows across independent databases by a shard key. Each shard is a full database with its own primary, replicas and backups.

Choose the key by asking what queries must be single-shard:

- **By tenant** for multi-tenant SaaS: every query for a customer hits one shard. The natural choice, and it aligns with data residency.
- **By user** for consumer apps: same benefit, but cross-user queries (leaderboards, search) become fan-outs.
- **By hash of id**: even distribution, but almost every query fans out.

The consequences, all permanent:

- **Cross-shard joins are application-level.** You fetch from both and merge in code.
- **Transactions do not span shards.** You need sagas or two-phase commit, and both are hard.
- **Unique constraints are per shard.** Global uniqueness needs a separate service.
- **Rebalancing is a project.** Consistent hashing or a lookup table, plus a migration.
- **Aggregates are approximate or expensive.** `COUNT(*)` across shards is a fan-out every time.

Shard when writes exceed one primary and partitioning, archiving and caching are exhausted. Not before.

## Connection pooling

A subtler scaling problem: too many connections.

Postgres forks a process per connection; each costs memory and context switches. Two hundred application instances with a pool of twenty is 4,000 connections, and the database will spend its time context-switching.

The fix is an external pooler (PgBouncer, pgpool) in transaction mode: the application's connections are multiplexed onto a small number of real connections.

```ini
; pgbouncer.ini
pool_mode = transaction
default_pool_size = 25
max_client_conn = 1000
```

Caveats: transaction mode breaks session-level features — prepared statements in some drivers, `SET` persisting across statements, advisory locks held across transactions, `LISTEN/NOTIFY`. Check your driver; most modern ones have a compatible mode.

The sizing rule: `pool_size ≈ cores × 2 + effective_spindle_count`, and fewer than you think. A hundred connections to one Postgres is usually worse than twenty.

## Caching, honestly

A cache is a second source of truth with a expiry. Three patterns.

**Cache-aside**: read the cache, miss, read the database, populate. Simple; the invalidation is on you.

**Write-through**: write the cache and the database together. Consistent, slower writes.

**Write-behind**: write the cache, flush later. Fast, and loses data on a crash.

The hard part is always invalidation. A TTL is the honest approach: accept bounded staleness, choose the bound, and write it down. Explicit invalidation on every write path is correct until someone adds a write path and forgets.

The stampede: a popular key expires and a thousand requests hit the database simultaneously. Fix with a lock on the miss, or probabilistic early expiry.

## Measuring before choosing

The numbers that decide which rung of the ladder you are on:

- **Table size and row count**, per table.
- **Read/write ratio.**
- **Query latency by query**, from `pg_stat_statements`.
- **Cache hit ratio**: buffer cache and your own cache.
- **Connections in use versus available.**
- **Growth rate**: when does this table double?

```sql
SELECT relname, pg_size_pretty(pg_total_relation_size(oid)) AS size,
       n_live_tup
FROM pg_stat_user_tables ORDER BY pg_total_relation_size(oid) DESC LIMIT 10;
```

Five minutes of measurement usually shows that one table is 90% of the data and one query is 80% of the time. That finding changes the plan, and it is not the plan anyone expected.

:::practice "Scale one table"
1. Create a 10-million-row events table and measure a date-range query.
2. Partition by month; measure the same query.
3. Time a bulk delete of one month versus dropping a partition.
4. Add a connection pooler and compare connections and throughput under load.
5. Introduce a cache with a TTL; measure hit rate and staleness.
6. Write the ladder decision for your case: which rung, why, and what would change your mind.
:::

:::resources
WATCH | When one table gets too big — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+table+gets+too+big | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I fix queries and add memory before considering partitioning or sharding.
- Partitioning is by a key the queries actually filter on, sized 10–100 GB per partition.
- Sharding is a last resort with a named shard key and an accepted list of losses.
:::
