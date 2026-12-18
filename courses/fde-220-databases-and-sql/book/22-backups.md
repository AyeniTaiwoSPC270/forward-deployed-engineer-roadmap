# Backups, restores, and the day it matters

> A backup is a hypothesis until you have restored from it. The only number that matters is how long it takes to get the data back, and most teams discover it during an incident.

## Two numbers and a decision

**RPO** (recovery point objective): how much data you can afford to lose, in time. An RPO of 5 minutes means a backup or a log archive at least that recent.

**RTO** (recovery time objective): how long you can be down. This determines whether you restore in place, restore to a new instance, or fail over.

Both come from the business, not from the DBA. An internal tool may tolerate a day of data loss and four hours down; a payments ledger tolerates neither.

```text
RPO 5 min → continuous WAL archiving
RTO 30 min → automated restore to a warm standby, tested monthly
```

Write the numbers down. Every design choice follows from them.

## Three kinds of backup

**Logical dump**: `pg_dump`, SQL statements or a custom format. Portable across versions and platforms, slow to restore for large databases, and consistent only if taken with the right flags.

```bash
pg_dump -Fc -f backup.dump mydb          # custom format, compressed
pg_restore -d mydb_new backup.dump       # restore into a new database
```

**Physical backup**: a copy of the data directory plus WAL, via `pg_basebackup` or a tool like pgBackRest or Barman. Fast restore, same version and architecture, and supports point-in-time recovery.

**Snapshot**: a storage-level copy. Fast, cheap, and only as consistent as the snapshot mechanism; a crash-consistent snapshot of a running database requires the WAL to recover.

The practical setup for most teams: physical backups plus continuous WAL archiving for point-in-time recovery, and a logical dump weekly for portability and for recovering a single table.

## Point-in-time recovery

The mechanism: a base backup plus every WAL segment since. To recover to 14:32:10, restore the base and replay WAL up to that timestamp.

```bash
# recovery.conf / postgresql.conf
restore_command = 'cp /archive/%f %p'
recovery_target_time = '2027-03-14 14:32:10+00'
recovery_target_action = 'promote'
```

This is how you undo a bad migration or a mistaken `DELETE`: restore to one second before it. It requires WAL archiving to have been working, which is why the archive is monitored and alerted on.

The gap that catches teams: WAL archiving silently stops when the archive destination fills, and nobody notices until the restore is needed. Alert on `pg_stat_archiver.failed_count` and on the age of the last archived segment.

## Restoring a single table

The common request is not "restore everything" but "restore the orders table as of yesterday".

Two approaches.

**Restore to a temporary database at the target time**, then copy the table across with `COPY` or a foreign data wrapper. Safe, and needs space for a full copy.

**Logical dump extraction**: `pg_restore -t orders -d temp backup.dump`. Fast, but only gives you the dump's point in time, not an arbitrary one.

Write the procedure down before you need it. A restore runbook that says "ask the DBA" is not a runbook.

## Testing the restore

The habit that separates teams that recover from teams that do not: **restore on a schedule, automatically, and verify.**

1. Restore the latest backup to a fresh instance, nightly.
2. Run a validation query: row counts, a checksum of a critical table, the latest timestamp.
3. Record the duration.
4. Alert if the restore fails or exceeds the RTO.

```sql
SELECT count(*) FROM orders WHERE created_at >= now() - interval '1 day';
SELECT max(id) FROM events;
```

A restore that takes 4 hours when the RTO is 1 hour is a finding, discovered on a Tuesday rather than during an outage.

## What backups do not protect against

**Logical corruption.** A bug that writes wrong values is faithfully backed up. You need the data before the bug, which means retention long enough to notice — often weeks.

**Deleted rows replicated everywhere.** Deletes propagate to replicas within seconds; a replica is not a backup.

**Ransomware.** If the backup credentials are on the same network as the database, both are compromised. Offline or immutable copies matter.

**Compliance deletion.** A backup containing data you were required to delete is a legal problem. Retention policies must account for backups, and some regulations require the ability to delete from backups.

**Schema changes.** A backup restores the old schema. Restoring a table into a new schema version may need a transformation.

## Retention, cost, and the policy

A common policy:

- hourly for 48 hours
- daily for 30 days
- weekly for 12 weeks
- monthly for 7 years (if required)

Each tier costs storage. The trade is: how far back could a problem go unnoticed? For financial data, the answer is often "a quarter", which sets the weekly tier.

Write the policy in the runbook with the RPO/RTO it satisfies, and review it when the business changes. A policy nobody can explain is a policy nobody will maintain.

## The DR runbook

One page, tested, stored where it is reachable when the primary systems are not.

- **Who decides** to invoke recovery, and how they are reached.
- **What to restore**: which backup, to which instance, with which command.
- **How long it takes**, measured, not estimated.
- **What to check** after: row counts, application smoke test, replication re-established.
- **How to communicate**: who tells the client, with what wording.

The last item is not optional. An FDE who restores the database in 40 minutes but leaves the client uninformed for two hours has run a worse incident than the one with the slower restore.

## The failure to avoid

A backup job that has been failing for six weeks, reported green because the cron job exited zero. Or a backup that restores fine but is missing the largest table because of an exclusion nobody documented.

Both are prevented by one rule: **the backup system must prove itself by restoring, and the proof must be checked by something other than the system that made the backup.**

:::practice "Restore something"
1. Create a database with two tables and take a logical dump.
2. Drop a table; restore just that table into a scratch database.
3. Set up WAL archiving; delete rows; recover to one minute before the delete.
4. Time the restore and compare with a stated RTO.
5. Write the validation queries that prove the restore is complete.
6. Write the one-page runbook, including who communicates with the client.
:::

:::resources
WATCH | Backups, restores, and the day it matters — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+backups+restores+day+matters | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- RPO and RTO are written down and derived from the business, not the tooling.
- Restores are tested automatically and the duration is measured.
- The runbook exists off the primary systems and names who decides and who communicates.
:::
