# Modules, packages, and the standard library

> The standard library is the largest free dependency you will ever have. Learn ten modules properly and you can delete a hundred lines of code.

A Python program that fits in one file stops being readable at about 400 lines. Splitting it into modules is not bureaucracy; it is how you give parts of the program names and boundaries. And before you install a package, the standard library probably already does the job.

## Importing, and what it actually does

```python
import json                    # module object, accessed as json.loads
from pathlib import Path       # name imported directly
from collections import Counter
import datetime as dt
from mypackage.report import summarise
```

An import does three things: finds the module, executes it once, and binds the name. The "once" matters — module-level code runs at import, which is why heavy work in a module's top level slows down everything that imports it.

```python
if __name__ == "__main__":
    main()
```

That guard means the module can be imported for its functions without running the program.

Avoid:

```python
from json import *            # pollutes the namespace, hides origins
import mymodule.mysubmodule   # legal, but then use the full path
```

`from x import *` makes it impossible to tell where a name came from, and it can silently shadow something. Modern style is explicit imports, even when verbose.

## Making a package

```
report/
  __init__.py
  load.py
  summarise.py
  cli.py
```

`__init__.py` can be empty; its presence (or, in modern Python, the package directory itself) makes `report` importable. Then:

```python
from report.load import load_rows
from report.summarise import totals
```

Run it as a module so relative imports work:

```bash
python -m report.cli data/sales.csv
```

Running `python report/cli.py` puts `report/` on the path instead of its parent, and imports break. That is the most common packaging confusion, and `-m` is the cure.

## `sys.argv` and a real CLI

```python
import argparse
import sys
from pathlib import Path

def build_parser():
    parser = argparse.ArgumentParser(description="Summarise a sales CSV.")
    parser.add_argument("path", type=Path, help="input CSV")
    parser.add_argument("--out", type=Path, default=Path("summary.json"))
    parser.add_argument("--top", type=int, default=5)
    return parser

def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if not args.path.exists():
        print(f"error: no such file: {args.path}", file=sys.stderr)
        return 66
    ...
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

`argparse` gives you `--help`, type conversion, defaults and usage errors (exit 2) for free. Writing your own argument parsing is a rite of passage and a waste of an afternoon.

## Ten standard-library modules worth knowing

| Module | Use it for |
|---|---|
| `pathlib` | paths, reading, writing, globbing |
| `json` | serialising data structures |
| `csv` | reading and writing tabular text |
| `datetime` / `zoneinfo` | dates, durations, time zones |
| `collections` | `Counter`, `defaultdict`, `deque`, `namedtuple` |
| `itertools` | `chain`, `groupby`, `islice`, `product` |
| `functools` | `lru_cache`, `partial`, `reduce` |
| `re` | pattern matching in text |
| `logging` | structured operational output |
| `subprocess` | running another program safely |
| `sqlite3` | a real database with no server |
| `unittest` / `pytest` (third party) | tests |

That list covers most of what an FDE writes in a first year.

## Dates and times, done properly

```python
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

now = datetime.now(timezone.utc)               # aware, UTC
local = now.astimezone(ZoneInfo("Europe/London"))
tomorrow = now + timedelta(days=1)
iso = now.isoformat()                          # '2026-11-22T09:12:03.123456+00:00'
parsed = datetime.fromisoformat(iso)
```

Rules:

- Store UTC, display local. A naive datetime (no `tzinfo`) is a bug in any system that has users in two time zones.
- Use `timedelta` for arithmetic, never add seconds to a timestamp manually.
- `datetime.now()` without a timezone returns local time — fine for a script you run once, wrong in anything that stores data.
- Time zones are not offsets: `ZoneInfo` knows about daylight saving, `timezone(timedelta(hours=1))` does not.

```python
# the classic DST bug
meeting = datetime(2026, 3, 29, 9, 30)          # naive: 09:30 where?
```

## `subprocess`: running another program

```python
import subprocess

result = subprocess.run(
    ["git", "rev-parse", "HEAD"],
    capture_output=True,
    text=True,
    check=False,
    timeout=10,
)
if result.returncode != 0:
    raise RuntimeError(result.stderr.strip())
sha = result.stdout.strip()
```

Rules that prevent most subprocess bugs:

- **Pass a list, not a string.** `["git", "log"]` avoids shell quoting entirely; `shell=True` with user input is a command-injection hole.
- **Always set `timeout`.** Otherwise a hung child hangs your program.
- **Check `returncode`.** `subprocess.run` does not raise unless `check=True`.
- **Use `text=True`** and specify `encoding="utf-8"` when the output may contain non-ASCII.

## `sqlite3`: a database in a file

For data that outgrows a CSV but does not deserve a server:

```python
import sqlite3

with sqlite3.connect("data.db") as conn:
    conn.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, service TEXT, ms REAL)")
    conn.executemany(
        "INSERT INTO events (service, ms) VALUES (?, ?)",
        [(r["service"], r["ms"]) for r in rows],
    )
    for service, count in conn.execute(
        "SELECT service, COUNT(*) FROM events GROUP BY service ORDER BY 2 DESC"
    ):
        print(service, count)
```

The `?` placeholders are not optional. String-formatting a query is how SQL injection happens, and it also breaks on any value containing a quote.

## Virtual environments, minimally

`pip install` puts packages in a global location, which is how one project's dependency breaks another. A virtual environment is a private directory of packages:

```bash
python -m venv .venv
# Windows Git Bash:
source .venv/Scripts/activate
# macOS/Linux:
source .venv/bin/activate
pip install pytest
```

Then `python -m pytest` uses the environment's pytest. Record what you installed:

```bash
pip freeze > requirements.txt
```

For this course you need only `pytest`, plus `requests` from chapter 12. Resist installing more; every dependency is a future compatibility problem, and the standard library covers more than beginners expect.

## `if __name__ == "__main__"` and testability

A module that runs its work at import cannot be imported by a test without side effects. The pattern:

```python
def main(argv: list[str] | None = None) -> int:
    ...

if __name__ == "__main__":
    raise SystemExit(main())
```

Now `from report.cli import main` is safe, and a test can call `main(["data.csv"])` and assert on the exit code.

## Reading an unfamiliar library

1. Start with the official docs' tutorial, not Stack Overflow.
2. Find the one function you need; ignore the rest.
3. Check the version: an answer from 2018 may use an API removed in 2024.
4. Write a five-line script that calls it before integrating it.
5. Read the exceptions section; that is where the real behaviour lives.

The last point is the professional one: a library's happy path is easy; its failure modes tell you whether it belongs in your system.

:::practice "Split the script"
Take the log summariser you have been building and split it into a package:

- `logparse/parse.py` — `parse_line`, pure;
- `logparse/summarise.py` — `summarise`, pure;
- `logparse/cli.py` — `main`, argparse, exit codes;
- `logparse/__init__.py` — empty.

Run it as `python -m logparse.cli yourfile.log`. Then import `parse_line` in the REPL and check a line by hand. If the import works without running anything, the split is right.
:::

## What good looks like

Good Python is a small package with a clear entry point, explicit imports, `argparse` at the edge, and standard-library modules doing the boring work. It uses `pathlib` for paths, `datetime` with time zones, `subprocess` without a shell, and `sqlite3` with placeholders.

The habit worth building: before `pip install`, check whether the standard library or ten lines of your own code will do. Most of the time it will, and the program stays installable.

:::resources
WATCH | Modules, packages, and the standard library — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+modules+packages+standard+library | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
