# Lab 4 — The incident update generator

**5 hours · 18 hidden tests · pass 70**

## Goal

Build `update.py`, which turns incident state into the four-line update that replaces twenty questions, and enforces the cadence that keeps stakeholders calm.

## Required interface

```python
def duration_minutes(start, now) -> int
def cadence_minutes(severity) -> int
def is_overdue(state, now) -> bool
def next_update_time(state, now) -> str
def render(state, now) -> str
def render_series(states, now) -> list[str]
```

### State

```python
{
  "affected": "Checkout failing for ~30% of EU card payments",
  "start": "2027-07-01T14:05:00Z",
  "action": "Failing over to the secondary provider",
  "next_update": "2027-07-01T15:00:00Z",
  "severity": "sev1"   # sev1 | sev2 | sev3
}
```

### Rules

- Timestamps are ISO 8601, with `Z` or an offset; naive timestamps are treated as UTC. A negative duration raises `ValueError`.
- Cadence: sev1 15 minutes, sev2 30, sev3 60; anything else raises.
- `is_overdue` is true when `now` is at or past `next_update`.
- `render` produces exactly four lines: `**Affected:**`, `**Since:** HH:MM UTC (N minutes)`, `**Action:**`, `**Next update:** HH:MM UTC`. Append `(overdue)` to the last line when late.
- All five state fields must be non-empty strings; severity must be one of the three. `render_series` requires a non-empty list.
- `next_update_time` returns `YYYY-MM-DDTHH:MM:SSZ` computed from `now` plus the severity cadence.

## What the hidden tests check

- Duration across a `Z` timestamp and an explicit offset, and rejection of time going backwards or an unparseable string.
- All three cadences and an unknown severity.
- Overdue at the exact boundary, not one minute before.
- The four-line shape, impact text, duration sentence, and next-update clock.
- The overdue marker, missing/blank fields, and an invalid severity.
- A two-update series where only the first is overdue.

:::terminal
$ python -c "import update; print(update.render(state, '2027-07-01T14:47:00Z'))"
**Affected:** Checkout failing for ~30% of EU card payments
**Since:** 14:05 UTC (42 minutes)
...
:::

:::checklist
- I can write the first update before the cause is known.
- I keep the cadence even when there is nothing new.
- I never put speculation in a customer update.
- My timestamps state UTC and the duration.
:::
