# 22 · Backups that restore

> A backup is not a file. It is a documented, tested path from "the data is gone" to "the data is back, and we know how much is missing".

## Four questions, one table

| Question | Bad answer | Good answer |
|---|---|---|
| What do we back up? | everything | named data stores, with volume estimates |
| How often? | daily | per store, justified by how much loss is acceptable |
| How long do we keep it? | for ever | 35 days hot, 1 year cold, stated per regulation |
| Have we restored? | no | yes, on \<date\>, took \<n\> minutes, done by \<person\> |

The two numbers that matter are **RPO** (how much data you can lose, in time) and **RTO** (how long you can be down). Write them down with the customer. They turn a vague argument into a requirement, and they justify the cost.

## The backup types

- **Full**: everything. Simple to restore, expensive to run.
- **Incremental**: changes since the last backup. Cheap, and the restore chain is a risk.
- **Differential**: changes since the last full.
- **Snapshot**: a point-in-time copy at the storage layer. Fast, and only as portable as the platform.
- **Logical dump**: `pg_dump`, `mysqldump`. Portable, slower, and it captures a consistent view at the cost of load.
- **Continuous / point-in-time**: write-ahead logs shipped continuously. Restore to any second in the window.

Managed databases usually give you snapshot plus point-in-time. That pair covers most needs; a logical dump on top is your defence against "the snapshot only restores into the same engine version".

## Writing a backup job you trust

```bash
#!/usr/bin/env bash
set -euo pipefail
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
OUT=/var/backups/db/app-$STAMP.sql.gz

pg_dump --format=custom --no-owner --dbname="$DATABASE_URL" > "$OUT"
pg_restore --list "$OUT" > /dev/null          # prove the file is readable
sha256sum "$OUT" > "$OUT.sha256"
aws s3 cp "$OUT" "s3://customer-backups/db/" --only-show-errors
aws s3 cp "$OUT.sha256" "s3://customer-backups/db/" --only-show-errors
echo "ok $STAMP $(stat -c%s "$OUT")"
```

Five properties: a timestamp in UTC, a verification step, a checksum, off-host storage, and a line of output a monitor can watch. A backup job with no output is a job that fails silently for three months.

`set -euo pipefail` matters here more than anywhere: a failed `pg_dump` that writes a zero-byte file and exits 0 is the classic silent failure.

## Encryption and access

Backups leave the machine, so they need the same care as production data: encrypted at rest, encrypted in transit, access restricted to a named role, and access logged.

If the data is personal, the backup is personal data. Retention applies to backups too, which is why "keep for ever, just in case" is a compliance problem, not caution.

## The restore drill

Once a quarter, restore into a separate account or instance and prove four things:

1. The restore **completes** in the documented time.
2. The data **matches** expectations: row counts, a spot-check query, the newest record's timestamp.
3. The application **works** against the restored copy — a checkpoint that finds missing grants, extensions, or schema migrations.
4. You can **find the instructions** without asking the person who wrote them.

Write the result as one paragraph with a date. That paragraph is worth more than the backup policy document, because it is evidence.

## The three failure modes of restores

**1. The chain is broken.** An incremental depends on a full from three weeks ago that has been aged out. Fix: verify the chain, not just the newest file.

**2. It restores, and the app cannot use it.** Ownership, roles, extensions, sequences, or the schema version are missing. Fix: the drill in point 3 above.

**3. It restores slowly.** A 200 GB database over a slow link takes hours. Fix: know the number, and consider a snapshot restore or an in-region copy when the RTO is tight.

## Restore is not rollback

Rolling back a deploy is fast and cheap. Restoring data is slow and lossy: everything written since the backup point is gone. When an incident destroys data, the first question is "what exactly was destroyed, and when", because a full restore may be more damage than the fix.

Prefer, in order: reverse the change (a delete of a specific table → a targeted re-insert from an audit table), then a point-in-time restore into a *new* instance so you can extract the missing rows, then a full restore in place.

## Off-site and the account question

A backup in the same account as the production data is deleted by the same compromised credential. For anything important, copy to a second account or a second provider, with a separate role that cannot delete. That is the difference between a backup and a copy.

:::resources
WATCH | Backup and Disaster Recovery Explained | https://www.youtube.com/results?search_query=backup+disaster+recovery+rpo+rto+explained | 25 min; RPO, RTO, and what they cost
WATCH | PostgreSQL Backup and Restore | https://www.youtube.com/results?search_query=postgresql+pg_dump+pg_restore+tutorial | 35 min; logical dumps, done properly
READ | AWS — Backup and recovery best practices | https://docs.aws.amazon.com/prescriptive-guidance/latest/backup-recovery/ | the checklist behind most audits
:::

:::practice "Restore something today"
1. Back up a real database with `pg_dump`, corrupt a row, and restore it into a new database. Time the restore.
2. Add a checksum and a verification step to the backup script; break the dump deliberately and prove the script fails loudly.
3. Restore to a point in time with a managed service (free tier). Write the four-line drill report.
:::

:::checklist
- I can state the RPO and RTO for the systems I run.
- My backup job fails loudly and stores off-host with a checksum.
- I have restored, timed it, and written the date down.
- I know why a restore in place is the last resort.
:::
