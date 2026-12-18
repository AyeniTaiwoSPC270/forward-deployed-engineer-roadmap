# Lab 7 — Shipping a package, not a script

**Time:** 5 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 13

## Goal

Lab 4's `parselog.py` was a script: one file, no imports, everything reachable from `main`. Real
projects are not like that. This lab rebuilds the same tool as the `logreport` **package**: an
importable API, a thin CLI, and a `python -m logreport` entry point that other tools can call.

You will also write your first import-based tests — tests that call your functions directly
instead of running the whole program in a subprocess.

## Required layout

Your submission must be exactly this package:

```text
submission/logreport/
├── __init__.py      # re-exports the public API and defines __version__
├── __main__.py      # python -m logreport <file>
├── parser.py        # parse_line(), load(), Entry, LogError, LEVELS
├── report.py        # Report class
└── cli.py           # argparse, render(), main(argv) -> int
```

`__init__.py` exports `Entry`, `LogError`, `Report`, `load`, `parse_line` and a string
`__version__`. Nothing else in the package may import from `cli` — the CLI is a consumer, not a
dependency.

## API contract

```python
from logreport import parse_line, load, Report, LogError

entry = parse_line("2026-03-04T09:13:02Z ERROR payment: gateway timeout")
entry.timestamp   # "2026-03-04T09:13:02Z"
entry.level       # "ERROR"
entry.service     # "payment"
entry.message     # "gateway timeout"
entry.as_dict()   # {"timestamp": ..., "level": ..., "service": ..., "message": ...}

parse_line("junk")  # None
```

- `Entry` is a **frozen** dataclass with `slots=True`: assigning `entry.level = "INFO"` must raise.
- `load(path) -> (list[Entry], int)` where the int is the malformed count. Raises
  `FileNotFoundError` for a missing file and `LogError` when there is nothing parseable and
  nothing malformed (empty file).
- `Report(entries, malformed=0, source="")` with:
  - `len(report)` → number of parsed entries;
  - `counts()` → dict with **all four** keys in the order `DEBUG, INFO, WARN, ERROR`, zeros
    included;
  - `errors()` → list of `ERROR` entries;
  - `services()` → `[(name, count), ...]` sorted by count desc, name asc;
  - `top_messages(limit=3)` → `[(message, count), ...]` over `WARN` and `ERROR`, count desc,
    message asc, at most `limit`;
  - `as_dict(limit=3)` → `{"source", "lines", "parsed", "malformed", "levels", "errors", "top",
    "services"}` where `top` is a list of `{"message", "count"}` and `services` is a dict.

Line format and malformed rules are the same as Lab 4: timestamp, uppercase level, service,
`:` and spaces, message; blank lines are skipped and never counted as malformed.

## CLI

```bash
python -m logreport <file> [--top N] [--json]
```

```text
Log report for service.log
lines: 7  parsed: 6  malformed: 1
DEBUG 1
INFO  2
WARN  1
ERROR 2

Error count: 2

Top messages (3):
    2  gateway timeout
    1  queue depth 120

Services:
  api: 2
  payment: 2
  cache: 1
  worker: 1
```

- `--json` prints `report.as_dict(limit)` as indented JSON with `ensure_ascii=False`.
- Missing file → exit 66, `logreport: no such file: <path>`.
- Empty file → exit 65.
- `--top` below 1 → exit 2 via `parser.error`.
- The module is runnable because `__main__.py` calls `main()` and `sys.exit`s its return value.

## Acceptance criteria

1. `python -m logreport <file>` works with `submission/` as the working directory and no
   installation step.
2. `import logreport` exposes the five names and `__version__`, and does not print anything.
3. `Entry` is frozen and slotted; mutating it raises.
4. `Report.counts()` always contains all four levels, in order, including zeros.
5. `as_dict()` has exactly the documented keys and JSON-serialisable values.
6. `cli.py` can be re-imported without running; all side effects are inside `main`.
7. Tests import the package and call functions directly; no test needs a subprocess to check the
   API (the CLI is still tested separately).
8. No third-party imports anywhere in the package.

## How it is marked

| Criterion | Points |
|---|---|
| Package layout, `__init__` exports, no cycles | 20 |
| `Entry` dataclass semantics (frozen, slots, `as_dict`) | 15 |
| `parse_line` and `load` behaviour, error types | 20 |
| `Report` methods: counts, errors, services, top, `as_dict` | 25 |
| CLI: output, `--json`, exit codes, no import side effects | 15 |
| Code organisation and docstrings at module level | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **`@dataclass(frozen=True, slots=True)`** replaces a hand-written `__init__`, `__eq__` and
   `__repr__`. `frozen=True` also makes it hashable, which you will want for `Counter` later.
2. **`Entry(**match.groupdict())`** works only if your group names match the field names. Name the
   timestamp group `timestamp`, not `ts`.
3. **`__main__.py` is four lines.** If you put logic there, `python -m` and `import` diverge.
4. **Import from `.parser` inside the package**, never `from logreport.parser` — relative imports
   keep the package relocatable and make cycles obvious.
5. **`Counter` with a fixed level order**: build `{level: seen.get(level, 0) for level in LEVELS}`
   so dict ordering matches the contract instead of insertion order.
6. **`sys.path` in tests.** `sys.path.insert(0, str(SUBMISSION))` before importing is exactly what
   an installed package would do for you; do not `cd` around it in a fixture.

## The professional detail

The difference between Lab 4 and Lab 7 is the difference between code that works and code that can
be used. Once `parse_line` and `Report` are importable, a web handler can summarise an uploaded log
without shelling out, a test can check one line without a temp file, and a future `logreport watch`
command is thirty lines. That is why the package boundary matters: it is the seam that lets the
next feature attach without a rewrite.
