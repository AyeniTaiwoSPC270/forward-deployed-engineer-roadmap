# Multi-region and disaster recovery

> Multi-region is a cost, not a feature. The question is which failure you are buying protection against, and whether the client will pay the latency and the complexity.

## What you are protecting against

- **A zone failure**: a data centre loses power or network. Common enough to design for.
- **A region failure**: rare, and usually what people mean by disaster.
- **A vendor failure**: your cloud provider's control plane is degraded.
- **A data corruption event**: a bad migration or delete. Neither multi-region nor replicas help.
- **A ransomware or account compromise**: needs isolation and backups, not replicas.

Each has a different answer, and only one of them needs a second region.

## The tiers

1. **Backup and restore**: cheapest. RPO hours, RTO hours to days.
2. **Warm standby**: a replica running in another region, promoted on failure. RPO minutes, RTO tens of minutes.
3. **Active-passive**: the second region serves nothing until failover.
4. **Active-active**: both serve traffic. Lowest RTO, hardest consistency.

Most client systems need tier 1 or 2. Active-active is a decision that changes the data model.

## RPO and RTO

- **RPO**: how much data you can lose. "Five minutes" means a five-minute replication lag is acceptable.
- **RTO**: how long until service returns. "One hour" means a documented failover runbook, tested.

Write both numbers, agree them with the client, and design to them. Without numbers, "disaster recovery" means "we have backups somewhere".

## Backups that work

- Automated, encrypted, and stored in a separate account or region.
- Tested by restoring, not by checking that a job ran.
- Point-in-time recovery for databases, with WAL archived continuously.
- A retention policy that meets the regulation, not just the convenience.
- Documented restore steps, timed in a drill.

A backup you have never restored is a hope with a cron job.

## Failover

- The decision to fail over has an owner and a threshold.
- The runbook is short, with exact commands and DNS changes.
- Data loss is stated: the last N seconds of writes.
- Clients reconnect, caches are cold, and queues replay.
- A failback plan exists, and is usually harder than the failover.

Test failover quarterly in staging; the first real one should not be a surprise.

## Replication across regions

- Asynchronous replication adds 50–150 ms per write and a lag you must accept.
- Synchronous cross-region replication adds the round trip to every write; rarely acceptable.
- Conflict-free replicated data (CRDTs) or last-write-wins for active-active; both change the product.

For most systems, one primary region with a standby is the right answer, and the writes stay local.

## Read locality

- Serve reads from a regional replica to cut latency.
- Accept the staleness, or route critical reads to the primary.
- Cache at the edge for static content; that is the easiest win.

Latency improvements from a CDN are usually larger than from a second region, and far cheaper.

## The data corruption case

The most likely disaster is not a region outage; it is a bad deploy or a mistaken delete:

- A soft-delete window before permanent deletion.
- Point-in-time recovery, tested.
- An immutable audit log.
- A restore of a single table, not only the whole database.

Design for this before you design for multi-region; it is more likely and cheaper to solve.

## Cost

- A second region roughly doubles the fixed infrastructure cost.
- Cross-region data transfer is charged per GB.
- Operational complexity doubles: two dashboards, two sets of credentials, two runbooks.

Show the client the number and the failure it prevents. A region outage that happens once a decade may not justify a permanent doubling; a corrupt migration that happens yearly might.

## The DR drill

- Announce the drill, or do it in staging with production-like data.
- Follow the runbook exactly, with a timer.
- Record: time to detect, time to decide, time to fail over, data lost, issues found.
- Fix the runbook and repeat next quarter.

The drill is the deliverable. The document alone is a hypothesis.

## What to tell the client

- The failure modes covered, and the ones not covered.
- The RPO and RTO, with the measurement date.
- The cost of the next tier, and what it would buy.
- The drill result, including what went wrong.

An honest DR conversation is a sales asset: few suppliers can show a timed restore.

:::practice "Design to numbers"
1. Write the RPO and RTO the client actually needs.
2. Choose a tier and justify the cost.
3. Run a restore from backup and time it.
4. Write the failover runbook with exact commands.
5. Test one step of it, and record what broke.
:::

:::resources
WATCH | Multi-region and disaster recovery — RPO, RTO, and drills (search: disaster recovery rpo rto multi region architecture) | https://www.youtube.com/results?search_query=disaster+recovery+rpo+rto+multi+region+architecture | define RPO and RTO
READ | your provider's backup and restore documentation | — | find the restore time
:::

:::checklist
- RPO and RTO are numbers, agreed and measured.
- The recovery tier matches the failure being protected against.
- Backups are restored in a drill, not just taken.
- Failover has an owner, a threshold, and a short runbook.
- The cost of the next tier is known, and someone decided not to pay it.
