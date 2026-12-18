# The capstone: one script, built properly

> Everything in this book exists to make one thing possible: a program someone else can run, read and trust.

This chapter walks through a complete tool — `logreport` — from the first CLI decision to the passing tests. It is the pattern for the course's final assessment and for most of the small tools you will write in your first year as an FDE.

## The brief

A customer sends you a directory of application logs, one file per day, and asks for a weekly report: error counts per service, the slowest requests, and a list of malformed lines. They want to run it themselves, on their machine, with Python and nothing else installed.

That brief fixes several decisions:

- **No third-party packages.** `requests` would be a dependency they cannot install.
- **A CLI with a clear contract**, because they will run it from a scheduler.
- **Exit codes**, because the scheduler cares about success.
- **A report they can paste into a ticket**, so text or JSON, not HTML.
- **Reject counts**, because their logs are messy and they know it.

## Layout

```
logreport/
  __init__.py
  parse.py        pure: line -> Event | None
  summarise.py    pure: events -> Report
  io.py           files in, files out
  cli.py          argparse, exit codes
  __main__.py     python -m logreport
tests/
  test_parse.py
  test_summarise.py
  test_cli.py
  fixtures/
    day1.log
    messy.log
```

The split is the same one from chapter 4: pure logic in the middle, I/O at the edges.

## Step 1: the data type

```python
# logreport/parse.py
from dataclasses import dataclass
from datetime import datetime

LEVELS = {"DEBUG", "INFO", "WARN", "ERROR"}

@dataclass(frozen=True)
class Event:
    at: datetime
    level: str
    service: str
    message: str
    line: int
```

The `line` field exists so a report can say "line 4021", which is the difference between a useful reject list and a shrug.

## Step 2: the parser

```python
def parse_line(raw: str, line: int) -> Event | None:
    text = raw.strip()
    if not text or text.startswith("#"):
        return None
    parts = text.split(maxsplit=4)
    if len(parts) < 5:
        return None
    stamp, level, service, duration, message = parts
    if level not in LEVELS:
        return None
    try:
        at = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None
    if at.tzinfo is None:
        return None
    return Event(at=at, level=level, service=service, message=message, line=line)
```

Four reject conditions, each explicit, none silent. The caller counts `None`s, which is how the report gets its "malformed" number.

:::box amber "Why return None instead of raising"
A log file is untrusted batch data: one bad line should not lose the other 40,000. `None` here means "not an event", which is a normal outcome. Contrast with a configuration file, where one bad value means the program cannot run and should raise. The choice is about the data, not about style.
:::

## Step 3: the summary

```python
# logreport/summarise.py
from collections import Counter
from dataclasses import dataclass

@dataclass(frozen=True)
class Report:
    events: int
    malformed: int
    by_level: dict[str, int]
    errors_by_service: dict[str, int]
    slowest: list[tuple[str, int]]

def summarise(events, malformed=0) -> Report:
    levels = Counter(e.level for e in events)
    errors = Counter(e.service for e in events if e.level == "ERROR")
    return Report(
        events=len(events),
        malformed=malformed,
        by_level=dict(levels),
        errors_by_service=dict(errors),
        slowest=[],
    )
```

Pure: takes a list, returns a value, no I/O, no clock. That means a test can call it with three hand-written events and assert exact dictionaries — the way the lab tests do.

## Step 4: the I/O boundary

```python
# logreport/io.py
from pathlib import Path

from .parse import parse_line

def load_dir(path: Path):
    events, malformed = [], 0
    for file in sorted(path.glob("*.log")):
        for number, raw in enumerate(file.read_text(encoding="utf-8").splitlines(), start=1):
            event = parse_line(raw, number)
            if event is None:
                if raw.strip():
                    malformed += 1
                continue
            events.append(event)
    return events, malformed

def write_report(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
```

Two details worth noticing: `sorted(path.glob(...))` makes output deterministic, and `write_report` writes atomically so a crash cannot leave a half report.

`read_text().splitlines()` loads one file at a time — fine for daily logs. For a 5 GB file, iterate the handle instead; the shape of the code does not change.

## Step 5: the CLI

```python
# logreport/cli.py
import argparse
import json
import sys
from pathlib import Path

from .io import load_dir, write_report
from .summarise import summarise

def render(report) -> str:
    lines = [
        f"events={report.events} malformed={report.malformed}",
        "levels: " + ", ".join(f"{k}={v}" for k, v in sorted(report.by_level.items())),
        "errors by service:",
    ]
    for service, count in sorted(report.errors_by_service.items(), key=lambda kv: -kv[1]):
        lines.append(f"  {service}: {count}")
    return "\n".join(lines) + "\n"

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="logreport", description="Summarise a directory of logs.")
    parser.add_argument("logs", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)

    if not args.logs.is_dir():
        print(f"error: not a directory: {args.logs}", file=sys.stderr)
        return 66

    events, malformed = load_dir(args.logs)
    report = summarise(events, malformed)
    print(render(report), end="")

    if args.json:
        write_report(args.json, json.dumps(report.__dict__, indent=2, default=str))
    return 0
```

The `--json` option is how the customer integrates with their own tooling without parsing your text. That is a small feature with a large effect on adoption.

## Step 6: tests that read like the brief

```python
# tests/test_cli.py
from logreport.cli import main

def test_missing_directory_returns_66(tmp_path, capsys):
    assert main([str(tmp_path / "nope")]) == 66
    assert "not a directory" in capsys.readouterr().err

def test_reports_counts(tmp_path, capsys):
    logs = tmp_path / "logs"
    logs.mkdir()
    (logs / "day1.log").write_text(
        "2026-11-22T09:00:00Z INFO api 12ms started\n"
        "2026-11-22T09:00:01Z ERROR api 500ms timeout\n"
        "garbage line\n",
        encoding="utf-8",
    )
    assert main([str(logs)]) == 0
    out = capsys.readouterr().out
    assert "events=2" in out
    assert "malformed=1" in out
```

One test per promise in the brief: exit code, counts, output shape. The tests are short because the design put the logic in pure functions.

## Step 7: the README the customer needs

```markdown
# logreport

Summarises a directory of `.log` files.

    python -m logreport ./logs
    python -m logreport ./logs --json out.json

Reads every `*.log` file in the directory, one line per event:

    2026-11-22T09:00:00Z INFO api 12ms started

Lines that do not match are counted as malformed and do not stop the run.

Exit codes: 0 success, 66 directory missing.
```

Five lines of usage, one line of format, one line of failure behaviour. That is the whole documentation a small tool needs, and it is the part most people skip.

## What the assessor looks for

| Thing | Why |
|---|---|
| pure core, I/O at the edges | testability without fixtures for everything |
| explicit reject counting | the customer's logs are messy and they know it |
| deterministic output | `sorted` everywhere order is visible |
| atomic write | a crash cannot leave a corrupt report |
| exit code 66 for missing input | the scheduler can tell the difference |
| one README block | the tool is usable without you |
| tests that match the brief | the contract is checked, not asserted in prose |

:::practice "Ship the capstone"
Build `logreport` exactly as above, then extend it once: add the five slowest requests, where each event's duration is in the `Nms` field.

1. Parse the duration (`"12ms"` → `12`), rejecting anything that is not `\d+ms`.
2. Add `slowest` to `Report`, sorted descending, capped at five.
3. Add a test with four events and assert the order.
4. Run `python -m logreport tests/fixtures` and paste the output.

Then write the one-line changelog entry the customer would read.
:::

## What good looks like

A finished tool has a contract you can state in four lines, a pure core, tests that read like the contract, and a failure mode that leaves evidence. It runs on a machine with Python and nothing else, and it can be handed over without a meeting.

That handover quality is the actual deliverable of this course. The Python is the easy part.

:::resources
WATCH | The capstone: one script, built properly — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+capstone+script+built | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
