# The integration runbook

> A runbook is not documentation. It is the set of decisions an engineer makes at 3 a.m. when they have never seen this integration before.

## Who reads it

Write for a competent engineer who has never worked on this integration and is on call for the first time. They know the tools; they do not know your vendor's quirks, your queue names, or your client's account id.

That reader force you to be specific. "Check the queue" becomes "open the SQS console, queue `prod-orders-sync`, and look at `ApproximateAgeOfOldestMessage`".

## The sections

1. **What this integration does**, in one paragraph, with the direction of data flow.
2. **The systems involved**, with console links and account ids.
3. **Health check**, three commands or links that confirm it is working.
4. **Top five failures**, each with symptoms, checks, and fix.
5. **How to pause**, safely, without losing events.
6. **How to replay**, with the exact command and the safety conditions.
7. **How to resync**, with the time it takes and the user impact.
8. **Escalation**, including the vendor's support with the account id.
9. **Change history**, the last five changes and their dates.

Nine sections, six pages at most. A runbook nobody finishes is a runbook nobody uses.

## The top five failures

Derive them from real incidents, not imagination. Typical list:

1. **Webhook signature failures**: the secret was rotated on one side only. Check the last rotation date, compare the secret's last four characters, re-verify with the vendor's test event.
2. **Queue backlog**: the consumer is down or slow. Check pod count, error rate, and the vendor's latency. Pause the producer if the backlog is unrecoverable.
3. **Vendor outage**: check your own synthetic check first, then the status page. Open the breaker if it is not already open, and switch the user-facing message.
4. **Duplicate records**: an idempotency key is missing on one path. Identify the path from the logs, and reconcile the affected window.
5. **Auth broken**: a token was revoked or a scope removed. Check the last successful call, the token's expiry, and the vendor's audit log.

Each entry needs a check that produces a yes/no answer, and a fix that someone can do without approval.

## Pausing safely

Pausing is the most important operation and the one most often done badly:

- Pause the **consumer**, not the producer, so events accumulate durably.
- Or stop the **producer** and note the exact time, so the gap can be backfilled.
- Never delete a queue to "clear" a backlog.
- Never disable a webhook endpoint without recording the events you will miss.

Write the three pause methods for your system, with their consequences. Then rehearse one.

## Replay

Replay is powerful and dangerous:

- Replay from the dead-letter queue first; it is scoped and safe.
- Replay a time window only if the handlers are idempotent, and say so in the runbook.
- Cap the rate; a replay at full speed recreates the outage.
- Verify with a count before and after.
- Record who replayed what, and when.

A replay without idempotency is a duplicate generator. The runbook must state the prerequisite.

## Resync

A full resync is a procedure with a duration:

- Mark the entity stale and pause writes.
- Fetch and apply, idempotently.
- Compare counts and a checksum.
- Resume and watch for an hour.
- Record the duration for next time.

On a large dataset this can take hours. State the estimate and the user impact, so the decision to start it is informed.

## The decision tree

At 3 a.m., a decision tree beats prose:

```text
Is the integration failing for all tenants?
├── yes → Is the vendor's API responding?
│         ├── no  → open breaker, set user message, notify client
│         └── yes → check auth (401/403) → rotate or re-consent
└── no  → Is it one tenant?
          ├── yes → check that tenant's credentials and quota
          └── no  → check the queue and the consumer
```

Draw it once; it saves an hour per incident.

## Keeping it true

- Update the runbook in the same change as the code that alters a procedure.
- Test one section per month: follow it literally and fix what is wrong.
- Link every alert to the relevant section.
- Review it after every incident; the runbook was either wrong or incomplete.

A runbook that is six months out of date is worse than none, because it is trusted.

## The handover test

The final test: someone who has never seen the integration handles a simulated incident using only the runbook, while you watch and do not speak. Time them. Anything they cannot do is a gap.

That exercise takes an hour and it is the difference between a handover and a hope.

:::practice "Write and test a runbook"
1. Write the nine sections for your integration, six pages maximum.
2. Derive the top five failures from logs and incidents you know.
3. Write the pause, replay, and resync procedures with exact commands.
4. Draw the decision tree.
5. Have someone else follow it in a drill, and fix every gap.
:::

:::resources
WATCH | Runbooks that work — structure, decision trees, and drills (search: runbook best practices incident response playbook) | https://www.youtube.com/results?search_query=runbook+best+practices+incident+response+playbook | list the nine sections
READ | your own alert, and the runbook it should link to | — | add the link
:::

:::checklist
- The runbook is written for an engineer who has never seen the system.
- It has nine sections and stays under six pages.
- The top five failures come from real incidents.
- Pause, replay, and resync are written with exact commands and consequences.
- Someone else has followed it in a drill, and the gaps are fixed.
