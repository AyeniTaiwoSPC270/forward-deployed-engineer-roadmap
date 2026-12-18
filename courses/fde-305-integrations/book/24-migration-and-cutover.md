# Migration and cutover

> Most integrations replace something: a spreadsheet, an older system, a manual process. The cutover is where the project succeeds or fails, and it is planned long before the switch.

## Three migrations, one project

A cutover usually involves:

1. **Data**: existing records must appear in the new system, correctly.
2. **Process**: people must do their work in a new way, on a date.
3. **Integration**: the new boundary must replace the old one without a gap.

Each has its own risks. Teams often plan the third and discover the first two on the day.

## The gap problem

The old system keeps changing until the moment it is switched off. If you migrate data on Monday and cut over on Friday, four days of changes are lost.

Patterns:

- **Freeze**: stop changes to the old system during the cutover window. Simple, needs the client's agreement and a quiet period.
- **Trickle**: keep a delta sync running from the old system until the switch, then apply the final delta.
- **Dual run**: both systems operate for a period, with one authoritative and the other mirrored. Best for high-risk migrations and the most work.

Decide with the client, in writing, including who accepts the risk of a freeze.

## Rehearse the cutover

Never do it for the first time in production:

- Run the migration on a copy of production data, twice.
- Time each step and record it.
- Run with the client's team watching, so they see what "done" looks like.
- Fix the surprises in the dry run, not on the night.

A rehearsal that takes six hours means the cutover window is at least eight.

## Data migration quality

- Map every field, with the loss table from Chapter 5.
- Count records before and after; totals and checksums per entity.
- Validate referential integrity after import.
- Have the client's data owner sign off on a sample of 20 records.
- Keep the source extract, so a bad migration can be re-run.

Do not migrate data you do not need; every extra table is risk and time.

## The cutover runbook

Minute by minute, with named owners:

| Time | Step | Owner | Rollback |
|---|---|---|---|
| 18:00 | Freeze old system | client ops | unfreeze |
| 18:10 | Final extract | data eng | keep extract |
| 18:30 | Import to new | data eng | restore snapshot |
| 19:30 | Verify counts | data eng | re-run import |
| 20:00 | Switch integration endpoints | eng | revert config |
| 20:30 | Smoke test ten flows | QA | revert config |
| 21:00 | Announce live | client lead | — |
| Next morning | Reconcile day one | eng + client | fix forward |

Every step has an owner, a verification, and a rollback. Steps without a rollback need extra care.

## Rollback is a decision with a deadline

- Define the point after which rollback is worse than fixing forward.
- Keep the old system readable for a period after cutover, even if writes are off.
- Keep the integration's previous configuration versioned, so a revert is one command.
- Practise the revert once in the rehearsal.

Most cutover disasters are caused by an unclear rollback boundary and a team arguing at 2 a.m.

## Communication

- Tell users what will change, when, and what to do if something looks wrong.
- Give a support number for the first day, staffed.
- Send a short update at each milestone during the window.
- Send a "we are live, here is what to check" message the next morning.

Silence during a cutover is read as failure, even when everything works.

## After the cutover

- Reconcile the first day, the first week, and the first month.
- Watch the error rate and the queue for a week; the first Monday is the real test.
- Collect the issues in one list, and fix them in priority order.
- Keep the old system read-only for an agreed period, then decommission deliberately.

Decommissioning means revoking credentials, closing endpoints, and deleting data per the policy. A forgotten old system is a security finding waiting for an audit.

## The client's readiness

Technical readiness is half the work:

- Are the users trained on the new flow?
- Is the support team briefed on the likely questions?
- Is there a named owner on the client side for the first week?
- Is the escalation path agreed, with phone numbers?

A cutover that is technically perfect and operationally unready fails the same way.

:::practice "Plan a cutover"
1. Identify the three migrations in your project and their owners.
2. Choose freeze, trickle, or dual run, and write down who accepts the risk.
3. Write the minute-by-minute runbook with owners and rollbacks.
4. Run a rehearsal on a copy, and time it.
5. Define the rollback deadline and the communication plan.
:::

:::resources
WATCH | Migration and cutover — gap risk, rehearsals, and rollback (search: data migration cutover plan rollback best practices) | https://www.youtube.com/results?search_query=data+migration+cutover+plan+rollback+best+practices | list three migration types
READ | the chapter's cutover table after the video | — | add owners to yours
:::

:::checklist
- Data, process, and integration migrations are planned separately.
- The gap risk is handled by freeze, trickle, or dual run, agreed in writing.
- The cutover is rehearsed on a copy and timed.
- Every step has an owner, a verification, and a rollback.
- The rollback deadline and the communication plan are agreed before the night.
