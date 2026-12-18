# SLOs, SLIs, and error budgets

> An architecture without a service level objective has no way to say whether it is working. An SLO turns reliability from an argument into arithmetic.

## The three terms

- **SLI**: the measurement. "The proportion of requests that succeed in under 300 ms."
- **SLO**: the target. "99.9% over 30 days."
- **SLA**: the contract with consequences. "99.5%, with service credits."

The SLO should be stricter than the SLA, so that the SLA is a floor you rarely approach. If they are the same number, the first incident breaches the contract.

## Choosing SLIs

Measure what users experience, at the closest point to them:

- **Availability**: successful responses ÷ total, excluding client errors you caused? Be precise about the definition.
- **Latency**: proportion under a threshold, not an average.
- **Freshness**: proportion of reads within N seconds of the source.
- **Correctness**: proportion of records that reconcile.
- **Durability**: proportion of acknowledged writes that survive.

For integration work, freshness and correctness are often more important than latency, and they are the ones most teams forget to measure.

## Setting the target

- Start from the user's tolerance and the cost of reliability.
- Three nines (99.9%) is 43 minutes a month; four nines is 4.3 minutes.
- Each nine costs roughly an order of magnitude in engineering and infrastructure.
- Pick the lowest number that satisfies the users and the contract.

A 99.99% target for an internal dashboard is waste. A 99% target for a payment path is negligence.

## The error budget

```text
SLO 99.9% over 30 days = 43 minutes of allowed failure
Budget spent this month: 12 minutes
Remaining: 31 minutes
```

The budget changes the conversation:

- If the budget is healthy, ship features and take risks.
- If it is nearly spent, freeze risky changes and fix reliability.
- If it is exhausted, the next change is a reliability change, by policy.

This is the mechanism that stops reliability from being either ignored or over-engineered.

## Burn rate alerts

Alerting on the instantaneous error rate produces noise. Alert on the rate at which the budget is consumed:

- **Fast burn**: 14× the normal rate over 1 hour consumes 2% of a 30-day budget. Page.
- **Slow burn**: 2× over 6 hours. Ticket.
- **Very slow**: 1.1× over 3 days. Review.

Multi-window alerts (short and long) reduce both false positives and missed slow burns.

## What to do when the SLO is missed

- Freeze risky deploys for the period.
- Investigate the top contributors by impact, not by count.
- Fix the biggest, not the most interesting.
- Review whether the SLO was realistic.

An SLO that is never met is a design problem or a target problem. Both need a decision, not an excuse.

## SLOs for integrations

- **Freshness**: 99% of changes visible within 60 seconds.
- **Completeness**: 99.99% of events processed without loss.
- **Reconciliation**: fewer than 1 material difference per 10,000 records.
- **Availability of the boundary**: 99.9% of calls succeed or are queued.

These are measurable from the queue, the watermark, and the reconciliation report.

## Reporting

- A monthly one-pager: SLI, SLO, budget spent, incidents, top actions.
- Shared with the client, not only internally.
- Stable definitions, so month-to-month comparison is meaningful.

The report is how reliability becomes a product conversation rather than a complaint.

## The anti-patterns

- **Measuring uptime of a server, not success of a request.**
- **Averages instead of proportions.**
- **Targets set by ambition, not by users.**
- **No consequences when the budget is exhausted.**
- **SLOs that change definition every month.**

Each renders the number meaningless, and a meaningless number is worse than none.

## The review questions

- What is the user-visible SLI, precisely defined?
- What is the SLO, and why that number?
- What is the budget, and how much is left?
- What happens when the budget is gone?
- Who sees the monthly report?

:::practice "Define one SLO"
1. Write one SLI with an exact numerator and denominator.
2. Set an SLO and convert it to minutes per month.
3. Compute the current budget and burn rate from real data.
4. Write one fast-burn alert and one slow-burn alert.
5. Write the monthly report for last month.
:::

:::resources
WATCH | SLOs and error budgets — SLIs, targets, and burn rates (search: slo sli error budget burn rate alerting) | https://www.youtube.com/results?search_query=slo+sli+error+budget+burn+rate+alerting | convert 99.9% to minutes
READ | Google SRE Workbook, chapter 2 | — | write one SLI
:::

:::checklist
- Each SLI has an exact numerator and denominator, measured near the user.
- SLOs are stricter than SLAs and chosen from user tolerance.
- The error budget is visible, and a policy follows its exhaustion.
- Alerts use burn rate, with short and long windows.
- A monthly report is shared with the client.
