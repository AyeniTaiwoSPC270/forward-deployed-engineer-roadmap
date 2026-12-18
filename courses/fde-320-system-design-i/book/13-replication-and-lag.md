# Replication, lag, and read routing

> Replication is how one database serves many readers and survives a lost machine. It is also how a user sees their own edit disappear.

## What replication gives you

- **Read scaling**: many replicas serve reads.
- **Availability**: a replica can be promoted if the primary dies.
- **Locality**: a replica near the users.
- **Backups and analytics**: a replica can absorb heavy queries.

What it does not give you: a stronger consistency model, free writes, or an easy life. Writes still go to one place, and every read from a replica is potentially stale.

## The shapes

- **Single primary, many replicas**: the default. Writes on the primary, reads anywhere.
- **Multi-primary**: writes on several nodes, with conflict resolution. Rare and difficult.
- **Log shipping**: a replica replays a write-ahead log. Postgres streaming replication, MySQL binlog.
- **Logical replication**: row-level changes, usable across versions and for selective tables.
- **Sharded with replicas**: each shard has its own primary and replicas.

For a client system, single primary with two replicas is almost always right. Multi-primary is a decision to own conflict resolution forever.

## Synchronous versus asynchronous

- **Asynchronous**: the primary commits and returns; replicas catch up later. Fast, and a failover can lose recent commits.
- **Synchronous**: the primary waits for one replica to confirm. Slower, and no data loss on failover.
- **Semi-synchronous**: wait for one of N replicas. The common compromise.

Choose by data: money and audit logs deserve synchronous replication; a feed does not. Write the choice down with the reason.

## Measuring lag

- **Time lag**: how many seconds behind the replica is.
- **Byte lag**: how much WAL is unreplayed.
- **Transaction lag**: how many commits behind.

Time lag is what users feel; byte lag is what predicts a problem. Alert on both, and plot them with write volume, because a batch write causes a lag spike that is not a fault.

## Read routing

- **Primary for critical reads**: balances, permissions, anything a decision depends on.
- **Replica for expensive reads**: reports, search, feeds.
- **Sticky for a user's own data**: for a short window after a write.
- **Fallback**: if all replicas are lagging, route to the primary, carefully, or serve stale with a label.

Routing logic belongs in one place, with a name per class of read. Scattered `useReplica: true` flags produce inconsistency you cannot reason about.

## The failover

- A replica is promoted; clients must reconnect.
- In-flight transactions on the old primary are lost unless synchronous.
- The old primary must be fenced, or it will accept writes as a zombie.
- The application must retry, and must not assume the same host.

Test a failover in staging, quarterly. The first failover in production should not be the first one anyone has seen.

## Replicas and heavy queries

An analytics query on a replica can lag it for minutes. Protect:

- A dedicated replica for analytics, never the one serving users.
- Statement timeouts on the analytics replica.
- Resource limits per role.

A single `SELECT *` on a 100-million-row table is a lag incident waiting for a Tuesday.

## Replication and backups

Replication is not backup:

- A replica copies a mistake, including a `DELETE` without a `WHERE`.
- Backups must be separate, tested, and restoreable.
- Point-in-time recovery needs WAL archiving.
- Test a restore, not just a backup.

State the recovery point objective (how much data you can lose) and the recovery time objective (how long to restore) in the requirements page.

## Multi-region reads

- A replica in another region reduces read latency and increases lag.
- A read from a distant replica can be seconds behind.
- Route by user region only for data that tolerates it.
- Writes crossing regions cost 50–150 ms per round trip; batch them.

Chapter 20 covers multi-region in more depth.

## What users see

- A new record missing from a list: usually a replica read.
- An edit that reverts: monotonic read violation.
- A count that jumps: cached or replicated aggregate.
- A duplicate: a retry without idempotency, not replication.

Naming the symptom to the mechanism is half of the diagnosis.

## The replica budget

- Replicas cost money and add operational surface.
- Two replicas are the minimum for a failover with a spare.
- More than four usually means a routing or query problem, not a capacity one.

Measure whether the replicas are actually carrying the read load. An unused replica is a bill, not a design.

:::practice "Design the routing"
1. Classify five reads as primary, replica, or sticky.
2. Measure current replica lag and set an alert.
3. Test a failover in staging and time the recovery.
4. Put a statement timeout on the analytics replica.
5. Write the RPO and RTO in the requirements page.
:::

:::resources
WATCH | Replication and lag — read routing and failover (search: database replication lag read replica failover design) | https://www.youtube.com/results?search_query=database+replication+lag+read+replica+failover+design | explain synchronous replication
READ | your database's replication documentation | — | find the lag metric
:::

:::checklist
- Read classes are defined and routed in one place.
- Lag is measured in time and bytes, with alerts.
- Synchronous replication is used where data loss is unacceptable.
- Analytics has a dedicated replica with timeouts.
- Failover and restore are tested, with RPO and RTO stated.
