# Discovery on a live system

> Half of forward deployed discovery is about people. The other half is about the thing already running: a legacy system, a spreadsheet network, and a set of integrations that no one has mapped since the person who built them left.

## Why this is different from greenfield discovery

On a greenfield project you ask what people want. On a live system you ask what the system actually does — and the answer is in three places that disagree: the documentation, the code, and the observed behaviour. Your job is to reconcile them, in that order, cheapest first.

The cost of getting this wrong is high and asymmetric. A misunderstood business process produces a feature nobody uses. A misunderstood integration produces an outage on a Tuesday morning, and the client remembers outages far longer than features.

## The system inventory

One page per system, filled from someone who operates it:

| Field | Notes |
|---|---|
| What it is for | One sentence, in the users' words |
| Who owns it | Named person, not a team; budget owner if different |
| Where it runs | Hosted, on-prem, which region, who has admin |
| Data it holds | Systems of record, copies, and which fields are authoritative |
| Interfaces | Inbound and outbound: API, file drop, email, database link |
| Authentication | SSO, service accounts, shared password (write it down, then raise it) |
| Failure history | Last three incidents, duration, cause |
| Replacement status | Scheduled, abandoned, or politically impossible |

The last row is the most important and the least documented. Systems scheduled for replacement in six months have different economics: a workaround that lasts six months is a good investment; the same workaround as a system of record is a liability.

## Reading the data model without the documentation

If there is a schema, start there. If not, reconstruct it:

1. **List the tables** and their row counts. Tiny tables are usually lookup or configuration; enormous ones are event logs.
2. **Sample ten rows** from each table you will touch. `SELECT * LIMIT 10` tells you more than any ERD.
3. **Find the join keys.** Which column appears in many tables? Is it actually unique? Count duplicates.
4. **Check timestamps** for timezone, precision, and whether they are set by the application or the database.
5. **Look at the null rate** per column you depend on, and cross-tabulate by month. A spike in nulls usually marks a process change.
6. **Find the soft-delete flag** and the archived rows. Half the "missing" data is behind a flag someone forgot.

Write the result as a data profile, not an ERD. The profile answers the questions you will be asked next week; the ERD answers questions nobody asked.

## Integration mapping: following the data

Trace one real record end to end, with the timestamps, from the point it enters the organisation to the point it is reported. Along the route record:

- **The transport**: API call, nightly file, manual export, a person retyping.
- **The schema at each hop**: renames, unit changes (pence to pounds, local to UTC), truncation.
- **The failure mode**: what happens when a hop fails — retry, silent drop, alert, or a ticket nobody owns.
- **The delay**: minutes or days between hops. Delay determines what "real time" can even mean.
- **The correction path**: when the record is wrong at hop 4, who fixes it and where.

Then do it again for a record that failed. The failure path is where the integration's real quality lives, and it is almost never documented.

## Contracts you inherit, not ones you choose

Legacy integrations are contracts, whether or not anyone signed something. Behaviours you must preserve:

- **Field formats** consumed by a downstream system you cannot change (a fixed-width file, a specific date string, a status code with an idiosyncratic meaning).
- **Timing expectations**: the nightly job that runs at 02:00 expects yesterday's file to be complete.
- **Volume assumptions**: batch sizes that the receiving system can handle, and the point at which it falls over.
- **Ordering**: records that must arrive in sequence, and what happens when they do not.
- **Idempotency**: whether a retry creates a duplicate.

Add a section to the requirements called "behaviours we must not break", with each one and how it will be verified. This section prevents the most embarrassing class of delivery failure: the new feature that works perfectly and breaks the thing next door.

## Access, permissions, and the security conversation

You will need: a read-only database credential, an API key with minimum scope, a test environment, and a named human who can approve each. Ask on day one, in writing, with the purpose stated per item. Expect a security review and start it early; security reviews run on their own timeline.

If you find something genuinely dangerous — credentials in a public repo, a production database reachable from a laptop, an API with no authentication — report it the same day to the person who owns the system, in writing, without blame. That report is one of the most valuable things an FDE produces, and it is also how you earn the right to ask for the access you need.

## The systems-of-record map

Draw the organisation as a small number of systems of record, each with a scope: "customer identity lives here; orders live here; the pricing rule lives in a spreadsheet on the finance share; the actual price the customer is charged lives in the invoicing system."

The map is valuable because it resolves the question that blocks most requirements: *which number is true?* If two systems disagree, one is authoritative and the other is derived, and someone must say which. Put that in writing, with a name.

## Migration: the part everyone underestimates

If the engagement involves moving data, discovery must answer:

- **How much data**, in rows and in gigabytes, and how much of it is needed (usually far less than the total).
- **What "correct" means** for the existing records: which known-bad rows are allowed to stay bad.
- **The reconciliation method**: a query that must return zero mismatches after the move.
- **The downtime window**, and whether a cut-over or a running migration is possible.
- **The rollback**, tested, with a date after which rollback is no longer possible.

A migration without a reconciliation query is a hope. Write the query in discovery, run it against the current data, and you will discover most of the edge cases before the migration instead of during it.

## Degraded mode as a requirement

Every live system will be partly broken at some point during your engagement. Discovery question worth asking every time: *what does the business do when this system is down?* If the answer is "the spreadsheet", you have found both a fallback to preserve and a shadow process to integrate.

:::practice "Map one live system"
1. Pick a system you use: a university portal, a bank app, a booking system.
2. Fill the inventory page for it from observation, marking every unknown.
3. Trace one record end to end; note every hop, delay, and failure mode.
4. List three contracts a replacement would have to preserve.
5. Write a reconciliation query you would run after a migration.
:::

:::resources
WATCH | Legacy system discovery — reading schemas, tracing integrations, and finding the real system of record (search: legacy system modernization discovery data mapping) | https://www.youtube.com/results?search_query=legacy+system+modernisation+discovery+data+mapping+dependencies | draw the systems-of-record map for the example
READ | the chapter once more after the video | — | name the one system whose owner you could not identify
:::

:::checklist
- Every system in scope has an owner, a purpose, and a replacement status.
- The data profile covers duplicates, nulls by month, timezone, and soft deletes.
- One record was traced end to end, both the happy path and a failure.
- Inherited contracts are listed with a verification method each.
- The migration has a reconciliation query that must return zero.
