# 19 · Managed services and their edges

> A managed database removes the pager for disk replacement and gives you ten new limits you did not know about.

## What "managed" trades

You give up: the filesystem, the version of the engine's extensions you prefer, some query hints, and the ability to run anything on the host.

You get: patching, backups, replication, failover, monitoring, and a support contract.

The trade is worth it for almost every customer, and it still has edges. Learn the edges before the incident, not during it.

## Connection limits

A managed database has a maximum number of connections, and it is smaller than you expect. A serverless function or a container that opens a connection per request will exhaust it under load, and the error is `too many connections` — which looks like a database failure and is an application design failure.

Count what you have:

```sql
SELECT count(*), state FROM pg_stat_activity GROUP BY state;
SHOW max_connections;
SELECT usename, count(*) FROM pg_stat_activity GROUP BY usename ORDER BY 2 DESC;
```

Fixes, in order: a connection pool in the application; a pooler (`pgbouncer`, RDS Proxy) in front; then a bigger instance. A bigger instance last, because you are paying to hide a bug.

## The maximum connection is not the only queue

Every managed database has limits on storage IOPS, on concurrent connections, on the size of a single transaction, and on the duration of a query. A long-running migration can be killed by the platform at 30 minutes with an error that says nothing useful.

```sql
SELECT pid, now() - pg_stat_activity.query_start AS duration, query
FROM pg_stat_activity
WHERE state <> 'idle' ORDER BY duration DESC LIMIT 5;
```

That query is how you find the thing holding a lock before you restart anything. A `CREATE INDEX` without `CONCURRENTLY` on a busy table blocks writes for the duration; the platform's timeout kills it and rolls back, and the incident repeats on the next attempt.

## Backups, and the restore you have never tried

A managed service takes backups. Three questions decide whether they are useful:

1. How far back can I restore? (Retention window, not "backups are on".)
2. Can I restore to a point in time, and to what granularity?
3. How long does a restore take, and have we measured it?

Question 3 is the one that matters at 03:00. A 40-minute restore of a 200 GB database is fine if someone wrote it down; it is a disaster if the runbook says "restore from backup".

Test it once, on purpose, in a staging account. Restore into a new instance, point a copy of the app at it, and confirm the data is what you expect. That exercise finds more problems than any dashboard: wrong retention, missing extensions, an IAM role the restored instance cannot assume, a VPC the snapshot cannot attach to.

## Queue services, and the three bugs

Queues decouple a producer from a consumer. The three bugs are constant across every provider.

**1. At-least-once delivery.** A message can arrive twice. Your consumer must be idempotent: key the work on a message id and skip duplicates.

**2. Visibility timeout shorter than the work.** The message becomes visible again while the first consumer is still working, so two workers do the same job. Set the timeout above the p99 duration, and extend it for long jobs.

**3. The poison message.** One message that always fails is retried for ever and blocks the queue. A dead-letter queue with a maximum receive count is not optional.

```bash
aws sqs get-queue-attributes --queue-url <url> \
  --attribute-names ApproximateNumberOfMessages,ApproximateNumberOfMessagesNotVisible
```

Those two numbers, plus the age of the oldest message, are the queue health check. Depth rising with age rising means consumers are down; depth rising with age stable means you are producing faster than you consume.

## Cache services

A cache (Redis, Memcached) is a database with no promises. Design for the miss:

- Never make the cache the only place a value exists.
- Always set a TTL, unless you can prove an explicit invalidation path.
- Handle "cache is down" by degrading to the source, with a rate limit so the source does not die too.

Two operational facts: memory limits cause eviction (check `maxmemory-policy`), and a cache with persistence enabled is a database someone forgot to back up properly.

## The edge nobody reads: quotas

Every account has quotas: number of instances, total vCPU, load balancers, elastic IPs, and API request rates. A new environment can fail to launch because a quota was reached, and the error is vague.

```bash
aws service-quotas list-service-quotas --service-code ec2 | head -20
aws service-quotas request-service-quota-increase --service-code ec2 \
  --quota-code L-1216C47A --desired-value 64
```

Write the quotas you might hit into the engagement plan before a launch. A quota increase takes minutes to days depending on the provider and the size; discovering it during the go-live window is a schedule risk you created.

## The dependency inventory

For every managed service the system uses, record four lines:

```
Service:      RDS PostgreSQL 16
Endpoint:     app-db.cluster-xxx:5432
Limits:       max_connections 200; 30 min statement timeout; IOPS 3000
Owner:        platform team; on-call rota in PagerDuty "data"
Fail mode:    app returns 503 with a friendly page
```

That last line — what the system does when this dependency is unavailable — is the difference between a design and a hope. If nobody can answer it, the answer is "it fails badly", and that is your next piece of work.

:::resources
WATCH | Managed Databases Explained | https://www.youtube.com/results?search_query=managed+database+rds+explained | 30 min; what the provider runs for you
WATCH | Message Queues Explained | https://www.youtube.com/results?search_query=message+queue+explained+sqs | 25 min; at-least-once, visibility, dead letters
READ | AWS — RDS best practices | https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_BestPractices.html | the list to check on day one
:::

:::practice "Find the limits"
1. On a database you control, print `max_connections` and the current count by user.
2. Cause a connection exhaustion with a script and record the exact error a client sees.
3. Restore a backup into a new instance and time it. Write the number in a runbook.
4. Build a queue consumer that processes one message twice and prove idempotency with a test.
:::

:::checklist
- I know the connection limit of every database I touch.
- I have measured a restore.
- My consumers are idempotent and have a dead-letter queue.
- I know what each dependency's failure does to the user.
:::
