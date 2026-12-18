# Alerting, on-call, and the integration incident

> An integration alert is a promise that someone will act. Most integrations break that promise with so many alerts that nobody reads them, or so few that a silent failure lasts a week.

## What deserves an alert

An alert is justified when all three are true:

1. It indicates something a person must do.
2. It is actionable now, not on Monday.
3. It is not already covered by a better alert.

Everything else is a dashboard, a report, or a ticket. The test for a new alert: what will the on-call engineer do in the first five minutes? If the answer is "look at it", it is not an alert.

## The four alerts every integration needs

- **Sustained error rate**: the integration fails above a threshold for, say, ten minutes.
- **Stalled queue**: the oldest pending item is older than the freshness requirement.
- **No successful work**: zero successful operations in a window where some are expected. A silent integration is the classic failure.
- **Reconciliation difference**: material drift above a tolerance.

Add per-integration specifics: signature failures, circuit breaker open for long, quota above 90%.

## Thresholds that do not cry wolf

- Use a window: five or ten minutes above a rate, not a single error.
- Use a rate relative to traffic: 5% of calls failing, not five calls.
- Use an absolute floor for low traffic, so 1 of 3 calls failing still alerts.
- Set the threshold from a week of real data, then tune once.
- Review alerts that fired without action; delete or fix them.

An alert that fires weekly and is dismissed teaches the team to dismiss alerts.

## Severity and routing

- **P1**: data loss, double charges, or the integration fully down for all tenants. Page immediately.
- **P2**: a subset of tenants or a non-critical direction failing. Page in hours.
- **P3**: degradation or drift within tolerance. Ticket for the next working day.
- **P4**: informational. Dashboard only.

Route by severity, and make sure P1 reaches a human at 3 a.m. A P1 that lands in a chat channel with notifications muted is not a P1.

## The runbook per alert

Each alert links to a runbook with:

- What it means, in one sentence.
- The five checks, in order, with the exact dashboard or query.
- The common causes, in order of likelihood.
- How to mitigate, including how to pause the integration safely.
- Who to contact at the vendor, with the account id.
- What to record afterwards.

A runbook written before the incident is worth ten written after.

## Incident response for a boundary

The shape of an integration incident:

1. **Confirm the scope**: which direction, which tenants, since when.
2. **Stop the bleeding**: pause the queue, open the breaker, or disable the feature.
3. **Protect the data**: do not lose events; keep them in the dead-letter or inbox.
4. **Communicate**: tell the client what is affected and what is not.
5. **Recover**: replay, resync, or re-send, idempotently.
6. **Verify**: reconcile the counts after recovery.
7. **Write it down**: timeline, cause, fix, and the one change that prevents a repeat.

Step 3 is the one people skip under pressure, and it turns a temporary outage into permanent data loss.

## Communication with the client

The client's team is not on your pager, so they learn from users. Give them:

- A clear statement of impact: "orders are queued, nothing is lost, we expect to clear by 11:00".
- A cadence: an update every 30 minutes, even if nothing changed.
- A single owner on your side, named.
- A post-incident summary within two working days.

Vague updates ("we are looking into it") cost trust faster than the outage itself.

## Post-incident review

Ask, without blame:

- What was the first signal, and how long until a human saw it?
- Which step failed, and was it detectable earlier?
- Did retries or queues make it worse?
- What did the client see, and was the message honest?
- What is the one change that would have prevented it or halved the impact?

Then make that one change, and record it. A review with twelve action items and no follow-through is theatre.

## Quiet hours and secondary on-call

Integrations fail at night because batches run at night. Plan:

- A secondary on-call for P1s.
- A documented "do nothing until morning" path for P3/P4.
- Auto-remediation for the well-understood cases: retry a job, reopen a breaker, replay a dead letter — with a cap and an audit entry.

Auto-remediation is good when it is boring and bounded. It is dangerous when it hides a problem.

## Alert hygiene

Once a quarter:

- List every alert that fired.
- Mark each as actioned, dismissed, or noise.
- Delete or tune the noise.
- Check the runbook links still work.
- Test one P1 end to end: does the page reach a human?

Alert hygiene is unglamorous and it is the difference between monitoring and decoration.

:::practice "Write one alert and one runbook"
1. Pick the stalled-queue metric and set a threshold from real data.
2. Write the five checks and the safe pause procedure.
3. Route it by severity and test that it reaches a human.
4. Run a drill: pause the consumer, wait for the alert, follow the runbook.
5. Record the time to detect and to mitigate.
:::

:::resources
WATCH | Alerting and incident response for integrations (search: alerting best practices runbook incident response on call) | https://www.youtube.com/results?search_query=alerting+best+practices+runbook+incident+response+on+call | list the four essential alerts
READ | Google SRE Book, chapter on alerting | — | rewrite one noisy alert
:::

:::checklist
- Alerts exist only where a person must act, and each has a runbook.
- Thresholds use windows and rates, tuned from real data.
- Severity routing reaches a human for P1.
- Incident response preserves events before fixing.
- A quarterly review deletes noise and tests one page end to end.
