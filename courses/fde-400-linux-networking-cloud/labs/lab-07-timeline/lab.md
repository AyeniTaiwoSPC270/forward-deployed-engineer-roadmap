# Lab 7 — The incident timeline

**3 hours · 23 hidden tests · pass 70**

Build `timeline.py`: normalise timestamps from several sources, merge them into one order, find the silences, and list the changes that happened just before the incident.

## Interface

```python
def parse_ts(value) -> datetime          # aware, UTC
def normalise(value) -> str              # "2028-01-31T02:14:07Z"
def duration(start, end) -> int          # seconds
def merge(events) -> list
def gaps(events, threshold_s=60) -> list
def changes_before(events, moment, lookback_s=1800) -> list
def summarise(events) -> dict
def first_after(events, moment, kind=None) -> dict | None
```

## Rules

- An event is `{"ts", "kind", "text", "source"}`; `ts` may be an ISO string or an aware datetime. `kind` is required; `text` and `source` default to `""`.
- Naive datetimes raise. A reversed duration raises. A non-list raises.
- `merge` sorts by time and returns normalised timestamps. Equal times keep their input order.
- `gaps` reports each interval at or above the threshold as `{"before", "after", "seconds"}`.
- `changes_before` keeps only events whose `kind` is `change`, inside the lookback window ending at `moment`.
- `summarise` returns `count`, `first`, `last` and `by_kind` with sorted keys; an empty list returns `None` for first and last.

## Why this lab exists

The timeline is the part of a postmortem people skip and the part that finds the cause. Reconstructing it by hand takes an hour; reconstructing it from merged evidence takes a minute and cannot be argued with.

## Tests check

Normalisation from an offset and from a datetime, naive and nonsense rejection, duration in both directions, merge order and normalised output, non-list and missing-kind rejection, a gap above and below the threshold, a bad threshold, the deploy inside the window, a later change excluded, a short lookback, `summarise` in three states, and `first_after` with and without a kind.

:::checklist
- My timeline comes from logs, not memory.
- I look for the change before the first error, not after it.
- Every incident review I write has timestamps.
:::
