# Files, CSV, JSON and the paths between them

> Real input is the enemy. It has a byte-order mark, semicolons in place of commas, a
> trailing blank line, and one row with an extra column. Reading it defensively is a skill you will use every week for four years.

## Paths, without the guesswork

```python
from pathlib import Path

here = Path(__file__).parent          # this file's directory — never the cwd
data = here / "data" / "sales.csv"    # / joins, and works on Windows too
print(data.resolve())                 # the absolute path, for your logs
```

Two rules earn their place immediately:

1. **Build paths with `/` on a `Path`, never with string concatenation.** `"data" + "/" +`
   breaks the day somebody runs your script from another directory.
2. **Anchor to `__file__`, not the working directory.** A script run by cron, by a
   service, or by a colleague in a different folder has a different cwd, and every
   relative path in it silently points somewhere else.

## Opening a file is a promise

```python
with open(path, "r", encoding="utf-8", newline="") as f:
    ...
```

Every argument there is doing work. `encoding="utf-8"` stops Windows from guessing, which
it guesses wrong for any name with an accent. `newline=""` stops the CSV module from
translating line endings before it parses them, which otherwise produces rows with empty
last fields on Linux. The `with` block guarantees the file closes even if the loop
raises — a leaked file handle on a long run is a resource bug you will not notice until
the process dies at file 4,000.

## CSV: read the header, then the rows

```python
import csv

def read_sales(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return [row for row in reader]
```

`utf-8-sig` swallows the byte-order mark Excel writes, which otherwise turns your first
column name into `\ufeffregion` and makes `row["region"]` raise `KeyError` on a file that
looks perfectly fine. That single detail destroys more afternoons than any other in this
chapter.

Write the same way, with `csv.DictWriter` and an explicit field order, so the output is
stable and diffable:

```python
with open(out, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["region", "day", "amount"])
    writer.writeheader()
    writer.writerows(clean_rows)
```

## JSON: the boundary format

```python
import json

payload = json.loads(text)                       # str -> objects
text = json.dumps(payload, indent=2, ensure_ascii=False)   # objects -> str
data = json.loads(path.read_text(encoding="utf-8"))        # file -> objects
```

`ensure_ascii=False` is the difference between a readable file and a wall of `\u00e9`.
`indent=2` is for humans and for diffs; ship the compact form if size matters.

Three habits:

- **Validate before you trust.** `payload["items"]` raises `KeyError` on an API that
  changed its mind. `payload.get("items", [])` keeps your pipeline alive and lets you
  report a missing field.
- **Never edit JSON by hand on a server.** One trailing comma and the whole file is
  unreadable to the parser, with an error message pointing at line 1.
- **Keep the raw response** when debugging an integration. You will want to prove what the
  other side actually sent.

## The `A2` job: clean a messy file

:::figure assets/pipeline.svg "A cleaning pipeline. Every rejected row becomes a line in the report, which is the part customers actually read."
:::

The assignment is not "write a CSV cleaner". It is "decide, explicitly, what happens to
each kind of badness, and tell the reader". A defensible set of decisions:

| Problem in the input | Decision | What the report says |
|---|---|---|
| blank line | skip | "3 blank lines skipped" |
| missing amount | drop the row | "14 rows dropped: amount missing" |
| amount with commas `1,204.00` | strip separators, parse | "8 values repaired" |
| unknown region casing | normalise to lowercase | "2 regions merged: North/north" |
| duplicate row | keep first, count the rest | "5 duplicates removed" |

A cleaner that silently drops 14 rows is worse than one that crashes, because the crash
tells the truth. The report is the feature.

:::practice "Break your own reader"
Take any CSV you own (or generate one) and damage it five ways: BOM, semicolons, a
trailing blank line, a missing field, a quoted field containing a comma. Fix the reader
one damage at a time, running it after each fix, until it survives all five. Keep the
broken files — they become your test fixtures in chapter 5.
:::

## Where this shows up

FDE-410 is a whole course on data, and it starts here. Every ingestion pipeline is a
version of this chapter with a schedule attached, and every "the dashboard is wrong"
ticket begins with somebody assuming a column was a number when it was a string with a
space in it.
