# Dates, times, and JSON

> Half of every data bug is a timestamp. The other half is a shape that was not what you assumed.

Two data types cause a disproportionate share of production incidents: the date, and the nested blob. Both look trivial, and both are where a careful engineer earns their keep.

## `datetime`, in the order that matters

```python
from datetime import datetime, date, timedelta, timezone

now = datetime.now(timezone.utc)         # always aware, always UTC
today = date.today()
later = now + timedelta(hours=36)
gap = later - now                         # timedelta
gap.total_seconds()                       # 129600.0
```

Four facts, in order of how much trouble they save:

1. **Naive datetimes are a trap.** A `datetime` with no timezone is a wall clock with no location. Comparing one to an aware datetime raises `TypeError: can't compare offset-naive and offset-aware datetimes`, and you will meet that error.
2. **Store UTC, display local.** Record `datetime.now(timezone.utc)`; convert only at the edge, when a human reads it.
3. **`datetime.utcnow()` is deprecated** in 3.12 because it returns a naive datetime. Use `datetime.now(timezone.utc)`.
4. **Dates are not times.** A date of birth has no timezone. A log line does. Do not force them into the same type.

```python
from zoneinfo import ZoneInfo

local = now.astimezone(ZoneInfo("Europe/London"))
local.strftime("%Y-%m-%d %H:%M %Z")
```

`zoneinfo` ships with Python 3.9+ and handles daylight saving, which no arithmetic of your own will.

## Parsing, and the two formats worth knowing

```python
datetime.fromisoformat("2026-01-14T09:30:00+00:00")
datetime.fromisoformat("2026-01-14T09:30:00Z".replace("Z", "+00:00"))
datetime.strptime("14/01/2026 09:30", "%d/%m/%Y %H:%M")
```

- **ISO 8601** is the only format you should ever write: `2026-01-14T09:30:00Z`. It sorts lexicographically, which means a `sort` on the string is a sort on time — a genuinely useful property.
- **`strptime`** is for input you do not control. It raises `ValueError` on a mismatch, so it belongs inside a `try`.

```python
def parse_when(text: str) -> datetime:
    for fmt in ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%d %b %Y"):
        try:
            return datetime.strptime(text.strip(), fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise ValueError(f"unrecognised timestamp: {text!r}")
```

Trying formats in turn is the standard robust approach. Note the error message includes the offending value: `repr` so that trailing whitespace is visible.

## Arithmetic that surprises people

```python
>>> from datetime import date, timedelta
>>> date(2026, 1, 31) + timedelta(days=30)
datetime.date(2026, 3, 2)
>>> (date(2026, 3, 1) - date(2026, 2, 1)).days
28
```

- Adding 30 days is not adding a month. For calendar months you need a rule you have chosen, and you should write it down.
- Durations across a daylight-saving boundary are 23 or 25 hours. Compare in UTC and the problem disappears.
- `timedelta` cannot express "one month"; that is why billing code is hard and why you should test it at month ends.

Timestamps in logs are frequently **epoch seconds**. Convert deliberately:

```python
datetime.fromtimestamp(1767225600, tz=timezone.utc)
int(now.timestamp())
```

If a number is ten digits it is seconds; thirteen is milliseconds. Getting that wrong puts your data in 1970 or the year 56000.

## Durations and percentiles

Latency work is a recurring FDE task, and the arithmetic is small:

```python
from statistics import median

def p95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
    return ordered[index]
```

Two things to say out loud in a report: the unit (milliseconds), and the count. "p95 = 240 ms over 1,284 requests" is a measurement; "the API is slow" is a mood.

## JSON: the shape of everything

```python
import json

with open("payload.json", encoding="utf-8") as fh:
    data = json.load(fh)

print(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False))
```

Rules:

- **`load`/`dump` are for files and streams; `loads`/`dumps` are for strings.** Mixing them up is the most common JSON bug.
- **Always pass `encoding="utf-8"`** when opening, and `ensure_ascii=False` when writing text for humans.
- **JSON has no tuples, no sets, no dates, no `NaN`** (strictly). `json.dumps` will happily emit `NaN`, which many parsers reject; use `allow_nan=False` when talking to another system.

```python
json.dumps({"at": now}, default=str)     # dates become strings: you choose the format
```

`default=str` is convenient and slightly dangerous: it turns *anything* unrecognised into a string, hiding shape bugs. Prefer an explicit conversion for the types you expect.

## Reading nested JSON without a nervous breakdown

Real API payloads nest four levels deep and vary. The reliable pattern: validate as you descend, and report the path where it broke.

```python
def dig(obj, *path):
    for key in path:
        if not isinstance(obj, dict) or key not in obj:
            raise KeyError("missing: " + ".".join(map(str, path)))
        obj = obj[key]
    return obj

try:
    name = dig(payload, "data", "account", "name")
except KeyError as exc:
    log.warning("skipping record: %s", exc)
```

That tiny helper replaces chains of `payload.get("data", {}).get("account", {})`, and produces an error naming the path instead of `None`.

For lists of records, the robust routine is always the same: iterate, attempt, count successes, keep the failures.

```python
good, bad = [], []
for raw in payload.get("items", []):
    try:
        good.append(extract(raw))
    except (KeyError, ValueError, TypeError) as exc:
        bad.append({"raw": raw, "error": str(exc)})
log.info("extracted %d, rejected %d", len(good), len(bad))
```

Never let one malformed record kill a run of ten thousand. Never discard the malformed one silently either.

## Where JSON is the wrong choice

- **Large tabular data**: CSV or Parquet. JSON repeats every key on every row.
- **Configuration you edit by hand**: TOML or YAML.
- **Logs at volume**: line-delimited JSON is fine, pretty-printed JSON is not.
- **Data you will query**: put it in SQLite. A `json` column is not an index.

## Small case study: an API snapshot you can trust

```python
from datetime import datetime, timezone
from pathlib import Path
import json

def snapshot(url: str, out_dir: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = out_dir / f"snapshot-{stamp}.json"
    payload = fetch_json(url)            # your function from chapter 12
    envelope = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "source": url,
        "count": len(payload) if isinstance(payload, list) else None,
        "payload": payload,
    }
    target.write_text(json.dumps(envelope, indent=2, ensure_ascii=False), encoding="utf-8")
    return target
```

The envelope is the professional habit: raw payload plus provenance. When the numbers look wrong next week, you can prove what the source said and when you asked.

Also write a schema test:

```python
def test_envelope_shape(tmp_path):
    path = snapshot("https://example.test/items", tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["source"].startswith("https://")
    assert "payload" in data
    assert data["fetched_at"].endswith("+00:00")
```

:::practice "Time and shape"
Build `snapshots.py`:

1. `p95` and `median` over a list of request durations read from a CSV with an ISO timestamp column;
2. a per-day grouping using `date.fromisoformat`, producing `{"2026-01-14": {"count": 120, "p95": 210.0}}`;
3. a JSON writer that emits `{"generated_at": ..., "days": {...}}` with `indent=2, sort_keys=True`;
4. a `load_report` that reads it back and validates the shape, raising a message naming the missing key;
5. tests with `tmp_path` covering: empty input, one row, a month boundary, and a malformed timestamp.

The malformed-timestamp test is the one a reviewer will look for.
:::

## What good looks like

Good time handling is UTC-aware everywhere, ISO 8601 on the wire, `zoneinfo` at the display edge, and explicit units in every number. Good JSON handling validates as it descends, keeps provenance, separates good records from rejects, and never lets one bad row end the run.

:::resources
WATCH | Dates, times, and JSON — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+dates+times+json | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
