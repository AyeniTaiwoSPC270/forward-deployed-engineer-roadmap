# Reconciliation and drift

> Every integration drifts. The question is not whether the two systems disagree, but whether you find out before the client's finance team does.

## What drift looks like

Two systems that should agree, and do not:

- An order exists in yours and not in the client's ERP.
- A price changed in both, and each applied the other's old value.
- A payment was captured twice after a timeout.
- A record was deleted in one system and updated in the other.
- A status stuck in `pending` because an event was lost.

Drift accumulates slowly, and the visible symptoms are always late: a month-end mismatch, a stock count that does not balance, a customer who received two invoices.

## Reconciliation is a job with a report

A reconciliation job does three things:

1. **Enumerate** both sides for a window (a day, a month).
2. **Compare** by a stable key, on the fields that matter.
3. **Report** the differences, and optionally fix the unambiguous ones.

The comparison must be cheap; use counts and checksums first, then drill into differences.

```sql
-- count and checksum per day, both sides
select day, count(*) as n, sum(total_minor) as total
  from invoices group by day order by day desc limit 30;
```

A count and a total mismatch tells you where to look. A per-day comparison of 30 days costs almost nothing.

## The key that matches

Reconciliation needs a shared key:

- The vendor's id, stored on your record.
- A business key: order number, invoice number, visit id.
- A composite: tenant, date, sequence.

If no stable key exists, build one at import and store it. Two systems without a shared key cannot be reconciled, and that is a design defect to fix, not a fact to accept.

## The three classes of difference

- **Expected**: a legitimate lag, a record in progress, a known timezone difference. Document these and exclude them.
- **Benign**: formatting, whitespace, a normalised value. Fix the mapper, not the data.
- **Material**: a missing record, a wrong amount, a wrong status. These need action.

The report must separate them, or the operator drowns in noise and stops reading.

## Auto-fix or report

Only fix automatically when the fix is unambiguous:

- A record missing on one side because the event was lost: re-fetch and apply.
- A duplicate with a clear winner: merge by a written rule.
- A status contradiction with a defined source of truth: apply the authoritative value.

Never auto-fix money, stock, or anything a human must approve. The safe pattern is a proposed correction, queued for approval, with the evidence attached.

## The drift metrics

- **Unreconciled count** per integration, per day.
- **Age of the oldest unreconciled item**.
- **Material differences per 1,000 records**, which is the quality of the integration.
- **Auto-fix rate**, which is the reliability of the event path.

Plot them weekly. A rising unreconciled count is a failing webhook, before any user notices.

## The full resync

Sometimes the only sane recovery is to rebuild from the source:

- Mark the data as stale, and pause writes for the affected entity.
- Fetch everything, apply idempotently, and compare the counts.
- Resume.
- Record how long it took, because the next resync will be needed too.

A full resync is not a failure; it is the fallback that makes the failure survivable. Write the procedure before you need it, and time it on a realistic dataset.

## Reconciliation in the client conversation

The client's finance or operations team is the audience:

- Show them the daily report, not the raw logs.
- Agree the definition of "material" with them.
- Agree who acts on a difference and by when.
- Record the decisions, so the same question is not asked every month.

This is often the most valuable artefact of the integration: a shared number both sides trust.

## Anti-patterns

- **Reconcile by total only**: hides compensating errors (one missing, one duplicated).
- **Auto-delete to make the numbers match**: destroys data and trust.
- **No tolerance for lag**: constant false alarms until the report is ignored.
- **No owner**: a report nobody reads is not a control.
- **Reconciliation at the end of the project only**: drift starts on day one.

:::practice "Build a daily report"
1. Choose one entity and define the shared key.
2. Write a query for count and total per day on both sides.
3. Classify differences into expected, benign, and material.
4. Auto-fix one unambiguous case and queue one for approval.
5. Send the report to a real person and agree the action.
:::

:::resources
WATCH | Reconciliation and drift — counts, keys, and material differences (search: data reconciliation drift integration report design) | https://www.youtube.com/results?search_query=data+reconciliation+drift+integration+report+design | list three difference classes
READ | the chapter's difference classes after the video | — | write your material definition
:::

:::checklist
- A reconciliation job runs on a schedule, over a defined window.
- Both sides share a stable key, stored on every record.
- Differences are classified, and only material ones alert.
- Auto-fix is limited to unambiguous cases; money and stock are approved.
- Drift metrics are plotted and reviewed with the client.
