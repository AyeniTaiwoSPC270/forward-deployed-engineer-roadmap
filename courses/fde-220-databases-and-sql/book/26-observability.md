# Knowing what the database is doing

> A database does not usually fail suddenly. It fills a pool, accumulates bloat, and drifts from its statistics for weeks, and nobody is looking at the four numbers that would have shown it.

## The four views

**`pg_stat_activity`**: what is running right now. The first thing to check in any incident.

```sql
SELECT pid, state, wait_event_type, wait_event,
       now() - query_start AS running_for,
       left(query, 120) AS query
FROM pg_stat_activity
WHERE state <> 'idle' AND pid <> pg_backend_pid()
ORDER BY running_for DESC;
```

Long `running_for` with `wait_event_type = 'Lock'` is a lock queue. `IO` is a slow disk. `Client` means the application is not consuming results, which is often a bug in the client, not the database.

To terminate a runaway query: `SELECT pg_cancel_backend(pid)` is polite; `pg_terminate_backend` kills the connection. Both need the right role, and both should be a documented procedure rather than an improvisation.

**`pg_stat_statements`**: aggregated query statistics. The single most useful extension you can enable.

```sql
CREATE EXTENSION pg_stat_statements;
SELECT calls, round(total_exec_time::numeric, 1) AS total_ms,
       round(mean_exec_time::numeric, 2) AS mean_ms,
       rows, left(query, 100)
FROM pg_stat_statements
ORDER BY total_exec_time DESC LIMIT 20;
```

Sort by **total** time, not mean. One query at 3 ms running 200,000 times per hour costs more than one at 2 seconds running twice.

**`pg_stat_user_tables`**: sequential scans, index scans, dead rows, last vacuum and analyze.

```sql
SELECT relname, seq_scan, idx_scan, n_dead_tup, last_autovacuum, last_autoanalyze
FROM pg_stat_user_tables
ORDER BY seq_scan DESC LIMIT 20;
```

A table with millions of sequential scans and few index scans is either tiny (fine) or missing an index (not fine). A table with a large `n_dead_tup` and no recent vacuum is heading for bloat and slow queries.

**`pg_stat_replication`** and `pg_stat_archiver`: lag and backup health, covered earlier.

## Slow query logging

`pg_stat_statements` gives aggregates. For individual slow queries, log them.

```ini
log_min_duration_statement = 500ms
log_lock_waits = on
log_temp_files = 0
```

The thresholds depend on the workload: 500 ms for a transactional API is generous; for an analytics replica it is noise. Set it, review weekly, and fix the top few rather than everything.

`log_temp_files` is underused: it logs sorts and hashes that spilled to disk, which is where a query silently becomes ten times slower.

## The metrics worth alerting on

Six, each tied to a failure mode.

- **Connections used / available.** Exhaustion is the most common outage and it is entirely predictable.
- **Replication lag**, in seconds and bytes.
- **Disk used and growth rate**, with the date it will fill at the current rate.
- **Cache hit ratio**: below 95% for a transactional workload means the working set no longer fits in memory, and latency is about to change.
- **Longest transaction** and **longest running query**: both indicate a problem before users do.
- **Deadlocks per minute**, and lock waits over a threshold.

```sql
SELECT count(*) AS connections,
       (SELECT setting::int FROM pg_settings WHERE name = 'max_connections') AS max
FROM pg_stat_activity;
```

Alert at 80% of `max_connections`, not at 100%.

## Bloat and vacuum

Postgres does not reuse a deleted row's space until vacuum runs. Heavy update traffic creates dead tuples, tables grow, indexes grow, and sequential scans get slower for the same logical data.

Check bloat:

```sql
SELECT relname, n_live_tup, n_dead_tup,
       round(100.0 * n_dead_tup / greatest(n_live_tup + n_dead_tup, 1), 1) AS dead_pct
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC LIMIT 10;
```

Above about 20% dead tuples, investigate: a long-running transaction is holding back the vacuum horizon, or autovacuum is too conservative for the write rate. The fix is usually tuning autovacuum per table (`autovacuum_vacuum_scale_factor`), not running `VACUUM FULL`, which locks the table.

## The application side

The database can be healthy and the application slow. Three things to measure in the app.

**Query count per request.** An N+1 shows up here first.

**Query time distribution**, labelled by query name, so a dashboard shows which query regressed.

**Pool wait time**: how long a request waited for a connection. If this is high, the pool is too small or queries are too slow; the two have different fixes.

```python
with metrics.timer("db.query", tags={"query": "orders_by_customer"}):
    rows = conn.execute(SQL, params).fetchall()
```

Instrument the data layer once, and every endpoint gets visibility.

## A weekly review

Fifteen minutes, four questions:

1. Which query consumed the most total time this week? Is it indexable?
2. Which table had the most sequential scans on a large table?
3. Is replication lag trending up?
4. Is any table's dead-tuple percentage above 20%?

That routine catches the slow drift that turns into an incident, and it costs less than one hour a month.

## Incident triage

When the database is the suspect, in order:

```sql
-- 1. what is blocked?
SELECT pid, wait_event_type, wait_event, now() - query_start AS wait
FROM pg_stat_activity WHERE wait_event_type IS NOT NULL;

-- 2. who is blocking them?
SELECT blocked.pid AS blocked, blocking.pid AS blocking, blocking.query
FROM pg_stat_activity blocked
JOIN pg_locks l1 ON l1.pid = blocked.pid AND NOT l1.granted
JOIN pg_locks l2 ON l2.locktype = l1.locktype AND l2.relation IS NOT DISTINCT FROM l1.relation
                AND l2.granted AND l2.pid <> l1.pid
JOIN pg_stat_activity blocking ON blocking.pid = l2.pid;
```

Three outcomes: a long transaction holding a lock (cancel it), a missing index making everything slow (fix after), or connection exhaustion (find the leak). Each has a runbook entry, written before the incident.

:::practice "Instrument one database"
1. Enable `pg_stat_statements` and list the top five queries by total time.
2. Enable slow query logging at 500 ms and review a day of logs.
3. Find the table with the most sequential scans in `pg_stat_user_tables`.
4. Measure dead tuples and cache hit ratio.
5. Instrument the application's data layer and find an N+1.
6. Write the four-question weekly review as a checklist you will actually run.
:::

:::resources
WATCH | Knowing what the database is doing — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+knowing+database+doing | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- `pg_stat_statements` is enabled, and I review the top queries by total time.
- Alerts cover connections, replication lag, disk growth and long transactions.
- There is a written triage procedure for a blocked query.
:::

## A five-minute health check

A script you can run before a client call, during a handover, or after a deploy catches most of the drift that becomes an incident.

```sql
-- 1. connections
SELECT count(*), (SELECT setting::int FROM pg_settings WHERE name='max_connections')
FROM pg_stat_activity;

-- 2. longest transaction
SELECT max(now() - xact_start) FROM pg_stat_activity WHERE xact_start IS NOT NULL;

-- 3. blocked queries
SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock';

-- 4. cache hit ratio
SELECT round(100.0 * sum(blks_hit) / nullif(sum(blks_hit + blks_read), 0), 2)
FROM pg_stat_database;

-- 5. worst table by dead tuples
SELECT relname, n_dead_tup FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC LIMIT 5;

-- 6. top query by total time
SELECT round(total_exec_time::numeric,1), calls, left(query,80)
FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 5;
```

Six numbers, one screen. Each has a threshold, and each threshold has an action: raise the pool, cancel the transaction, add the index, tune autovacuum, schedule the fix.

Run it weekly and the picture becomes a trend rather than a snapshot. A cache hit ratio drifting from 99% to 94% over a month is a memory problem that has not yet become a latency problem, and that is exactly the kind of finding an FDE is paid to notice before the client does.

Write the numbers into the operational handover document, with the date. A client inheriting a system with six measured baselines is in a far better position than one inheriting a diagram and a promise.
