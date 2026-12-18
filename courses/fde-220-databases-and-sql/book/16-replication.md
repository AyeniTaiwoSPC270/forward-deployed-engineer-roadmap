# Replicas, lag, and the read that lied

> Read replicas are sold as a scaling solution. They are actually a consistency trade, and the bug they introduce is the user who saves a record and cannot see it a second later.

## What replication does

A primary accepts writes and streams its changes — a write-ahead log, a binlog, an oplog — to replicas, which apply them.

**Asynchronous** (the default): the primary commits before the replica has the change. Fast writes, and a window where reads are stale.

**Synchronous**: the primary waits for at least one replica to confirm. No stale reads from that replica, but write latency includes a network round trip, and if the replica dies, writes stall unless configured with a quorum.

**Logical**: replicas apply a stream of row-level changes rather than physical blocks. Allows different schemas, selective replication, and cross-version upgrades.

## Lag, measured honestly

Lag is the delay between a commit on the primary and its visibility on a replica. Two ways to measure:

**Time-based**: the timestamp of the last applied transaction versus now. Postgres: `SELECT now() - pg_last_xact_replay_timestamp()`.

**Position-based**: how many bytes of WAL are outstanding. More accurate under load; Postgres: `pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)`.

Time-based lag lies during idle periods (nothing to replicate, so the timestamp is old) and understates during bursts. Position-based tells you the backlog; combine both.

```sql
-- on the primary
SELECT client_addr, state, sent_lsn, replay_lsn,
       pg_wal_lsn_diff(sent_lsn, replay_lsn) AS bytes_behind
FROM pg_stat_replication;
```

Alert on bytes behind and on seconds behind, with thresholds derived from what your application can tolerate. "Lag over 10 seconds" is meaningless without knowing whether a user reads their own write.

## Read-your-writes

The classic replica bug:

1. User submits a form; the write goes to the primary.
2. The app redirects to the record page; the read goes to a replica.
3. The replica has not applied the write yet. The user sees a 404 or old data.
4. They submit again. Now there are two records.

Four fixes, in increasing complexity.

**Route the user's reads to the primary for a short window** after a write. Simple, and effective: set a cookie or a session flag with a timestamp, and use the primary for reads within, say, five seconds.

**Sticky sessions by user**: hash the user id to a replica, and send that user's writes and reads to the same node... which does not help with async lag. Sticky routing helps caching, not consistency.

**Wait for the replica to catch up**: after a write, read the primary's LSN, then require the replica to have replayed at least that LSN before serving the read. Correct and precise; requires passing the LSN along.

**Read from the primary for the write path**, replicas only for analytics and list pages where staleness is acceptable.

Most production systems use the first plus the fourth, and reserve the third for critical flows.

## What replicas are good for

**Read scaling** for read-heavy workloads where slight staleness is fine: product catalogues, dashboards with a "as of" timestamp, reports.

**Analytics** on a replica so a heavy query does not affect the primary's latency. This is often the single best use, and it requires the replica to be sized for the analytical query, not the transactional load.

**Failover** to a promoted replica when the primary dies.

**Geographic locality** for read latency, at the cost of cross-region lag.

**Backups** taken from a replica, so the backup process does not load the primary.

## What replicas do not fix

**Write throughput.** Every write goes to one primary in a single-primary setup. If writes are the bottleneck, replicas do not help; you need partitioning, batching, or a different data model.

**A bad query.** A missing index hurts on every replica equally, and now on more machines.

**Consistency requirements.** Anything that must see its own writes must read the primary.

**Failover time.** Promotion takes seconds to minutes, and during it writes fail. Replicas reduce the duration, not the fact.

## Failover, and the split brain

When the primary dies, a replica is promoted. The danger is two primaries: the old one comes back, still accepting writes, and the two diverge.

Defences:

**A quorum-based consensus** (Patroni with etcd, or a managed service) so only one node can be primary at a time.

**Fencing**: revoke the old primary's ability to write — stop the process, revoke credentials, or isolate the network — before promoting.

**A defined promotion policy**: which replica, who decides, and whether it is automatic. Automatic failover that fires on a transient network blip is worse than a manual one with an alert.

Test failover deliberately, in staging, on a schedule. An untested failover is a hypothesis; the first real test is an incident.

## Connection routing in the application

The application needs to know which queries go where. Three patterns.

**Two connection strings**: a primary and a replica pool. Explicit routing at the call site, which is honest and verbose.

**A router in the data layer** with a decorator or a context manager: `with read_only():`. Cleaner, and it makes the choice visible in code review.

**A proxy** (PgBouncer, ProxySQL) that routes by statement type. Convenient, and it can get read-your-writes wrong because the proxy does not know about the user.

Whichever you choose, the rule is: **the default should be the primary**, and reads opt into a replica with a stated tolerance for staleness. The reverse default produces bugs that are hard to reproduce.

## Monitoring

Four signals.

- **Lag** in seconds and bytes, alerted at a threshold tied to your staleness tolerance.
- **Replica health**: is it streaming, is it applying, is it in recovery?
- **Replay conflicts**: on a hot standby, long-running queries can block WAL replay, causing lag that grows without bound. Set `max_standby_streaming_delay` and know the trade.
- **Divergence**: after a failover, compare row counts and checksums for critical tables.

The last one is the one teams forget, and it is how a silent data loss is discovered months later.

:::practice "Break a replica"
1. Set up a primary and one replica (containers are fine).
2. Write on the primary and read immediately from the replica; observe the stale read.
3. Measure lag in seconds and bytes under a write burst.
4. Implement read-your-writes with a five-second primary window; verify the bug is gone.
5. Run a long analytical query on the replica and watch replay lag.
6. Promote the replica, point the app at it, and measure the failover duration.
:::

:::resources
WATCH | Replicas, lag, and the read that lied — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+replicas+lag+read+lied | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Reads default to the primary, and replica reads state their staleness tolerance.
- Lag is alerted in both seconds and bytes.
- Failover has been tested deliberately, with fencing against split brain.
:::
