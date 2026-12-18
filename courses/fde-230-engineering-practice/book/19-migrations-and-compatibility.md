# Changing things that other things depend on

> A migration is not a database operation. It is a period of time during which two versions of the truth coexist, and the job is to make that period boring.

## The core problem

You want to rename a column, change a type, or remove a field from an API. At the moment you deploy, some code is running the old version: a rolling deploy's remaining pods, a customer's integration that has not updated, a mobile app installed six months ago that will never update.

So there is no instant of change. There is an interval where old readers and new writers coexist, and the schema or contract must satisfy both.

The discipline that handles this is **expand and contract**, sometimes called parallel change. Four steps, each independently deployable and independently reversible.

1. **Expand.** Add the new thing, keep the old. Write to both if needed.
2. **Migrate.** Backfill existing data, dual-read, compare.
3. **Switch.** Move readers and writers to the new thing.
4. **Contract.** Remove the old thing, after confirming nothing uses it.

## A worked rename

Rename `users.name` to `users.full_name` without downtime.

**Expand.** Add `full_name`, nullable. Deploy code that writes both columns and reads the old one.

```sql
ALTER TABLE users ADD COLUMN full_name text;
```

**Migrate.** Backfill in batches, so the table is not locked and the replication lag stays sane.

```sql
UPDATE users SET full_name = name
WHERE full_name IS NULL
  AND id IN (SELECT id FROM users WHERE full_name IS NULL LIMIT 1000);
```

Repeat until zero rows remain. Then add a constraint or trigger so new rows cannot diverge.

**Switch.** Deploy code that reads `full_name` and writes both. Verify with a query that compares them; alert on disagreement. Then deploy code that writes only `full_name`.

**Contract.** After a week with no reads of `name`, drop it.

```sql
ALTER TABLE users DROP COLUMN name;
```

Four deploys, none of which can break old code, each reversible for most of its life. That is the shape. The alternative — one deploy that renames — works in a local database with one client and fails everywhere else.

## Migrations that lock

The other half of the problem is that some migrations block the table while they run. On a table with ten million rows, that is minutes of downtime, and on a busy table it is an outage.

Rules that keep migrations online, in rough order of importance:

**Add columns as nullable, or with a default that does not rewrite the table.** Modern Postgres handles a constant default efficiently; older versions and other engines may not. Know your engine.

**Create indexes concurrently.** `CREATE INDEX CONCURRENTLY` in Postgres, and be aware it cannot run inside a transaction.

**Never rewrite a large table in one statement.** Batch by primary key, commit between batches, and watch replication lag.

**Add constraints as `NOT VALID`, then validate.** This checks new rows immediately and scans existing rows without blocking writes.

**Do the dangerous thing in a separate deploy.** A backfill and a schema change in the same release makes rollback ambiguous.

**Rehearse on a copy with production volume.** A migration that takes 200 ms on 1,000 rows can take 20 minutes on 10 million, and the difference is the whole incident.

## The compatibility rules, stated plainly

For a database: old code must work with the new schema, and new code with the old schema, during the overlap. That means additive changes first, destructive changes last, and never a rename in one step.

For an API: the same rules, with a longer overlap because clients are outside your control.

- **Adding an optional field is safe.** Adding a required field is a breaking change.
- **Removing a field is breaking**, even if you think nobody uses it. Check the access logs, then deprecate with a date.
- **Changing a type is breaking** in almost every direction, including number to string.
- **Changing validation to be stricter is breaking.** A field that was optional and is now required will reject requests that used to work.
- **Changing the meaning of a value is breaking**, and it is the hardest to detect. A status enum that gains a new value breaks any client with an exhaustive switch.

The test: could a client written against last month's documentation still work? If not, it is a breaking change, and it needs a version or a transition period.

## Versioning, without the ceremony

Three options, and the choice matters less than the consistency.

**URL versioning** (`/v1/`, `/v2/`) is obvious, cache-friendly, and easy to route. It also encourages big-bang versions.

**Header versioning** keeps URLs stable and is harder to test in a browser.

**Additive evolution with no version** works when every change is backward compatible, and it is the best option if you can hold the discipline.

Whatever you choose, write two rules down: what counts as breaking, and how long the overlap lasts. Without them, every change becomes a debate, and the debate is settled by whoever is most tired.

## Deprecation that people can act on

A deprecation notice is a project, not an email. It needs four parts.

**The signal.** A `Deprecation` header, a warning in logs, a changelog entry, and a date. Clients that read headers get it automatically.

**The window.** Long enough that a reasonable client can migrate: 90 days is common for a public API, a quarter for a customer integration. Say the date, not "soon".

**The replacement.** A link to the new thing and a migration example. A deprecation without an alternative is a removal with extra words.

**The measurement.** A dashboard of calls to the old path, by client. You cannot remove it until the number is zero, and you cannot claim it is unused without the number.

Then, on the date, remove it — and tell the people who were still calling it, before you do. The credibility of every future deprecation depends on this one happening when you said it would.

## In a customer's environment

Migrations are riskier here for three reasons: you may not control the deploy window, the data volume is real, and the rollback plan needs their approval.

Four practices that help.

**Ship the migration as a separate, reversible step**, run with their DBA watching, with the rollback command in the ticket.

**Take a backup immediately before**, and verify it restores — not just that it completed.

**Prefer additive changes that need no rollback.** If the old column stays, rolling back the code is trivial and the data is intact.

**Never run a destructive migration in the same window as a feature release.** If something goes wrong, you want one variable, not two.

## The rollback plan, precisely

"We can roll back" is not a plan. A plan names the trigger, the command, the state it restores, and the person who decides.

**The trigger.** Something observable, not a feeling. "If the error rate on the new path exceeds 1% for five minutes, or if p95 latency doubles, roll back." Written before the deploy, when nobody is emotional.

**The command.** An exact copy-pasteable sequence, tested. `kubectl rollout undo deploy/api`, a pipeline button, a flag flip, a `git revert` and redeploy. If it requires remembering an argument, it is not ready.

**The state.** This is the part people miss. Rolling back code does not roll back a schema, a backfill, a sent email, or a message published to a queue. Write down, for each side effect, whether it is reversible and what the reverse is.

| Change | Reversible by code rollback? | What is needed |
|---|---|---|
| New nullable column | yes | nothing |
| Backfill of that column | yes | harmless if left |
| Dropped column | no | restore from backup |
| Sent notification | no | a correction message |
| Queued event in new format | no | consumer must tolerate both |

**The decision.** One name, or a rotation, with the authority to call it. During an incident, consensus is a delay. The on-call engineer should be able to roll back without a meeting, and should be supported for doing so.

A rollback that takes forty minutes and three approvals is not a safety net; it is a second incident. Rehearse it once in a lower environment, time it, and write the time in the plan.

## The test of a safe migration

Ask: **if this deploy fails halfway, what state is the system in, and can the previous version run against it?**

If the answer is "the old version still works", you have designed it correctly. If the answer is "the database is between shapes and nothing works", the migration is a one-way door, and one-way doors need a backup, a window, and a person who has done it before.

:::practice "Do a rename without downtime"
1. Create a table with 100,000 rows and a column `name`. Add `full_name` and dual-write in a script.
2. Backfill in batches of 1,000. Measure the time and the largest transaction.
3. Add a check that compares the two columns; run it and confirm zero mismatches.
4. Switch reads to `full_name`, keep dual writes, run for a simulated day, then stop writing `name`.
5. Drop `name`. Time the whole exercise and write the rollback step for each stage.
6. Write a deprecation notice for an API field with a date, a replacement and a metric.
:::

:::resources
WATCH | Changing things that other things depend on — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+changing+things+other+things+depend | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I change shared things in expand, migrate, switch, contract — never in one deploy.
- Every migration I write can run while the old code is still serving.
- Breaking changes are versioned or deprecated with a date and a replacement.
:::
