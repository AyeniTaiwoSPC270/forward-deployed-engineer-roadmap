# 24 · Runbooks, alerts and the 03:00 test

> A runbook is written for someone who is tired, does not know the system, and cannot ask you a question. Everything else is a wiki page.

## The 03:00 test

Read your runbook and ask: if I were woken now, with no memory of this system, could I follow it? Three things break that test:

- The step says "check the logs" without saying which log and what to look for.
- The step needs a credential you cannot find at 03:00.
- The step assumes the reader knows what "normal" looks like.

Write for a stranger. If you have one, hand the runbook to a colleague who has never touched the system and watch where they stop. That pause is the missing step.

## The shape of a runbook

```
# Service: inventory-api
Owner: platform team · Escalation: #inc-inventory
Last verified: 2028-01-31

## What it does
Serves SKU lookups to the storefront and the partner API.

## Symptoms and first checks
| Symptom | First check | Likely cause |
|---|---|---|
| 5xx above 1% | dashboard → errors by route | bad deploy, dependency down |
| timeouts only | database connection count | pool exhaustion |
| one zone failing | load balancer target health | zone incident at provider |

## Restart procedure
1. Check no deploy is in progress: `kubectl rollout status deploy/inventory-api`
2. `kubectl rollout restart deploy/inventory-api`
3. Watch: `kubectl rollout status deploy/inventory-api`
4. Confirm: `curl -s localhost:8000/readyz`

## Rollback
`kubectl rollout undo deploy/inventory-api` — returns to the previous revision.
Data migration in v1.42 is not reversible: do not roll back past it (see note).

## Dependencies and their failure modes
...

## Known issues
...
```

Four sections carry most of the value: the symptom table, the restart, the rollback, and the known issues. The last one is where you record the things that look alarming and are not — the noisy alert, the expected every-Sunday spike.

## Alerts that say what to do

An alert has three jobs: say something is wrong, say how urgent, and say what to do next.

```yaml
- alert: InventoryApiDown
  expr: up{job="inventory-api"} == 0
  for: 2m
  annotations:
    summary: "inventory-api is not responding to scrapes"
    description: "Instance {{ $labels.instance }} has been down 2m. Users see 503."
    runbook: "https://wiki/runbooks/inventory-api#down"
    action: "Check deploy status, then restart per runbook step 2."
```

"Users see 503" turns a technical fact into a consequence. "Check deploy status" turns a puzzle into a step. Both cost ten seconds to write and save ten minutes at 03:00.

## The three things to have before go-live

1. **A runbook** for the service, verified by someone who is not its author.
2. **A rollback** that has been executed at least once in staging, with timing recorded.
3. **An escalation path** with names and a phone number, not a shared inbox.

If a customer cannot supply the third, write it yourself and get it agreed in writing. "Who do I call" is not a question to answer during an incident.

## Postmortems without blame

After an incident, write a short document: what users experienced, the timeline, the cause, what made it worse, what we changed. Two rules make it useful.

- **No names in the cause.** "The deploy script skipped the migration" not "Sam skipped the migration". People stop reporting when reports become blame.
- **Every action has an owner and a date.** An action item without a name is a wish.

The timeline is the part people skip and the part that finds the real cause. Reconstruct it from logs, alerts, and the chat channel, with timestamps, before writing any conclusions.

## Runbook debt

A runbook that was accurate six months ago is worse than none, because someone will trust it. Put a review date in the header and a calendar reminder. When a change invalidates a step, changing the runbook is part of the change, not a follow-up task.

Practice the same way you test a backup: once a quarter, take one runbook and follow it on a staging system without help. Fix what you stumble on.

:::resources
WATCH | Runbooks and Incident Response | https://www.youtube.com/results?search_query=runbook+incident+response+sre | 25 min; what a runbook contains and how to keep it true
WATCH | Blameless Postmortems | https://www.youtube.com/results?search_query=blameless+postmortem+explained | 20 min; the format and the culture
READ | Google SRE Book — Postmortem Culture | https://sre.google/sre-book/postmortem-culture/ | the standard to copy
:::

:::practice "Write and test one"
1. Write a runbook for a service you run, using the template. Include the symptom table and rollback.
2. Give it to someone who has not touched the service; note every place they paused.
3. Rewrite one alert so it includes the consequence and the first action.
4. Write a postmortem for a past incident from your own experience, with a timeline and owned actions.
:::

:::checklist
- I write for a reader who is tired and new.
- Every alert names the consequence and the first step.
- Rollback has been executed and timed, not just described.
- Escalation has names and a phone number.
- Runbooks have a review date and are reviewed.
:::
