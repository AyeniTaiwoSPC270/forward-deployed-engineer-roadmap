# Runbooks: operating under pressure

> A runbook is not a description of a system. It is a sequence of actions that restores a service when the person performing them is tired, frightened, and reading on a phone.

## The test that defines the artefact

Hand the runbook to someone on the client's team who has never done the task, at a keyboard, with production access. Say nothing. If they complete the task and know they completed it, the runbook works. If they ask one question, the runbook has a gap. If they ask three, it is a draft.

This is the only meaningful test, and it is cheap: one hour, one colleague, one staging environment. Most runbooks have never been tested this way, which is why incidents take four hours instead of forty minutes.

## What belongs in a runbook

Structure it as a procedure, always:

```
Title        Restart the notification worker
When to use  Alerts: NotifQueueDepth > 5000 for 10 min, or customers
             report delayed emails
Prereqs      SSH to notif-01, sudo, access to the incident channel
Steps        1..n, each with a command and an expected result
Verify       How you know it worked, with a number
If it fails  Where to go next, and who to call
Rollback     How to undo, if the action is not idempotent
Owner        Who maintains this page, and when it was last run
```

Two things are conspicuously absent: the architecture diagram and the history of why the worker exists. Both may be linked. Neither belongs in the path of someone trying to restore service.

## The rules of a step

**One action per step.** "Restart the worker and check the logs and notify the channel" is three steps, and the reader will do them in a different order.

**The command before the explanation.** Copy-paste is the common case. Explanation follows for the reader who needs it.

**The expected result, always.** "Run `systemctl status notifier`. Expect `active (running)`." Without the expected output, the reader cannot tell whether the step worked, and will proceed to step 4 on a broken step 3.

**No unstated choices.** "Restart the affected service" presumes the reader knows which. Name it. If there are three possible services, give the decision rule: "if the alert names a queue, restart the consumer; if it names a host, restart the agent".

**Absolute paths and versions.** `python3.11 -m manage migrate` not `python manage migrate`. The environment where the runbook was written is not the environment where it is read.

## Timing and the shape of the reader's attention

An operator at 3 a.m. reads the first three lines and starts acting. Put the diagnosis at the top: "Most NotifQueueDepth alerts are caused by the provider timing out; check the provider status page first, it takes 20 seconds."

Give durations. "Takes about 40 seconds." "The backlog drains at roughly 200 messages per second, so 5,000 messages takes 25 seconds." A reader with no sense of duration will escalate too early or wait too long.

Mark the irreversible steps loudly. Anything that deletes, rotates, drains, or fails over: put it on its own line, in bold, with a "confirm X first".

## The three classes of runbook

**Restore.** The service is down or degraded. Goal: back to normal, fast, with the least risk. Emphasise the shortest safe path, the rollback, and the escalation threshold.

**Routine operation.** Rotate a certificate, add a tenant, run month-end close. The reader is not stressed but is not an expert. Emphasise completeness, prerequisites, and the check that the routine change actually took effect.

**Change.** Deploy, migrate, cut over. The reader is deliberate and has time. Emphasise pre-checks, the go/no-go criteria, and the exact rollback.

Different classes deserve different documentation. A restore runbook with pre-checks and go/no-go gates is a restore runbook nobody finishes reading.

## Verification that is actually verification

"Weak verification" is the most common runbook defect: "check that the service is healthy", "confirm the data looks right". Nobody can fail that step, so it never catches anything.

Replace with: a command, an output, and a threshold.

- `curl -s localhost:9090/metrics | grep notif_queue_depth` → under 50 within two minutes.
- `select count(*) from jobs where state='failed' and created_at > now() - interval '1 hour'` → zero.
- The customer-visible page returns 200 and shows the last order.

The runbook is verified when the operator knows, without judgement, that the task is done.

## Keeping runbooks alive

Runbooks rot faster than any other document because the system changes and nobody re-runs the document. Three mechanisms, pick at least two:

1. **Run it on a schedule.** A quarterly "runbook drill" where someone performs the restore on staging and fixes what broke. This is also the best incident preparation available.
2. **Link it to the alert.** The alert message contains the runbook URL. Then the document is read whenever the alert fires, and staleness surfaces immediately.
3. **Record the last run.** A line at the bottom: "Last executed: 3 March 2027, by A. Rahman, staging, 6 minutes." A runbook last executed two years ago is a hypothesis.

Add an owner named as a person, not a team. "Owned by Platform" is owned by nobody.

## When there is no runbook

During the incident, if you have to figure it out, write it as you go: a scratch file in the incident channel with the commands that worked and the ones that failed. Afterwards, in the review, promote it to a runbook before closing the incident. The knowledge is at its cheapest in that hour and its most expensive a week later.

This habit — "no incident closes without a runbook or a ticket to write one" — is how operations knowledge accumulates instead of evaporating with staff turnover.

## A short worked runbook

> **Drain a stuck job queue**
> *Use when:* the `JobLag` alert fires (lag over 30 min) and the worker reports `idle` while the queue grows.
>
> 1. Confirm the worker is alive: `systemctl is-active worker` → expect `active`.
> 2. Check the queue length: `redis-cli llen jobs:pending` → note the number. At 200/s it drains in five minutes per 60,000.
> 3. If the worker is active but idle, it is probably stuck on a lock: `redis-cli get jobs:lock`. If it returns a value older than 10 minutes, continue.
> 4. **Irreversible-ish:** release the lock with `redis-cli del jobs:lock`.
> 5. Watch the drain: `redis-cli llen jobs:pending` every 30 seconds. It should fall.
> 6. Verify: the `JobLag` alert clears and `notif_processed_total` is increasing.
> 7. If the queue does not fall in five minutes: page the platform lead, then see *Worker crash loop*.
>
> *Rollback:* none needed; the lock is reacquired automatically by the next job.
> *Last executed:* 11 February 2027, staging, 4 minutes.

That is 250 words, and a frightened person can follow it. Note that it names the symptom, gives the timing, marks the risky step, and says what to do when it fails.

:::practice "Write and drill a restore runbook"
1. Pick one alert in a system you know, or invent a plausible one.
2. Write the runbook in the seven-field structure, with commands, expected outputs, and timings.
3. Give it to someone who has not seen the system. Watch them run it on staging without speaking.
4. Log every question and every place they hesitated. Fix those, not their understanding.
5. Add the "last executed" line and a link from the alert.
:::

:::resources
WATCH | Writing runbooks that work during incidents (search: runbook writing SRE incident response) | https://www.youtube.com/results?search_query=runbook+writing+SRE+incident+response | note the structure the speaker uses
READ | the chapter once more after the video | — | pick the alert in your project that has no runbook
:::

:::checklist
- Every step has one action, a command, and an expected result.
- Timing is given for each stage, and irreversible steps are marked.
- Verification uses a number and a threshold, not "looks healthy".
- The runbook names a person as owner and records the last execution.
- It was tested by someone who did not write it, and the gaps were fixed.
