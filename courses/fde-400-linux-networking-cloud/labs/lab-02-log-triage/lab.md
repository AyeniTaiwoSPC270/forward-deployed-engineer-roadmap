# Lab 2 — Log triage

**4 hours · 20 hidden tests · pass 70**

Build `logtriage.py`: parse the two log formats you meet on a Linux host, count by hour and by minute, compute an error ratio, rank messages, and pull the window before an incident.

## Interface

```python
def parse_ts(text) -> datetime          # aware, UTC
def parse_line(line) -> dict            # {"ts", "level", "msg"}
def count_by_hour(entries) -> dict
def error_ratio(entries, bad=("ERROR", "CRITICAL", "FATAL")) -> float
def top_messages(entries, n=5) -> list  # [(msg, count)] desc, ties alphabetical
def window(entries, start, end) -> list
def first_error_after(entries, moment) -> dict | None
def busiest_minute(entries) -> tuple | None
def gap_before_incident(entries, incident, lookback_minutes=30) -> list
```

## Rules

- Two formats are supported: ISO 8601 (`2028-01-31T02:14:07Z`) and syslog (`Jan 31 02:14:07`). Times with an offset are converted to UTC.
- ISO lines look like `2028-01-31T02:14:07Z ERROR payment declined`. A line with no level token is `INFO`.
- Syslog lines look like `Jan 31 02:14:07 web1 app[12]: ERROR boom`.
- `WARN` becomes `WARNING`. The level set is DEBUG, INFO, WARNING, ERROR, CRITICAL, FATAL.
- Naive datetimes, a reversed range, an empty line and an empty string all raise `ValueError`.
- `top_messages` orders by count descending, then message ascending, so the output is stable.

## Why this lab exists

The incident question is "when did it start and what changed just before". `window` and `gap_before_incident` answer it from evidence. Writing them yourself makes you read timestamps instead of scrolling.

## Tests check

Both formats, offset conversion, level defaults, empty and nonsense input, hourly counts with sorted keys, the error ratio including the empty case, ranking with a tie, the inclusive window, naive and reversed ranges, the first error after a moment, the busiest minute, and the lookback window.

:::checklist
- Times are in UTC, always.
- I look at the window before the failure, not only at the failure.
- I can answer "one host or all" from a log alone.
:::
