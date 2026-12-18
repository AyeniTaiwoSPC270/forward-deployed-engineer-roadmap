# Appendix A — Reference

> Keep this at the desk. It is the part of the book you will use most once you have read the rest.

## A.1 The syntax you actually use

```python
# names and values
count: int = 0
name = "Ada"
ratio = 0.5
ok = True
nothing = None

# strings
greeting = f"hello {name}, {count} items"
lines = text.splitlines()
clean = text.strip()
upper = text.upper()
joined = ", ".join(parts)
found = "error" in text

# numbers
total = sum(values)
mean = total / len(values) if values else 0.0
rounded = round(mean, 2)
whole = int("42")
number = float("3.5")

# lists
rows = []
rows.append(row)
rows.extend(more)
rows.sort(key=lambda r: r["latency"], reverse=True)
sliced = rows[1:10]
copy = list(rows)

# dictionaries
by_service: dict[str, list[dict]] = {}
by_service.setdefault("api", []).append(row)
counts = {k: len(v) for k, v in by_service.items()}
for name, items in sorted(by_service.items()):
    ...

# comprehensions
lengths = [len(row["message"]) for row in rows]
errors = [r for r in rows if r["level"] == "ERROR"]
by_level = {level: [r for r in rows if r["level"] == level] for level in levels}

# conditions
if not rows:
    ...
elif len(rows) == 1:
    ...
else:
    ...

# loops
for i, row in enumerate(rows, start=1):
    ...
while queue:
    item = queue.pop()

# functions
def mean(values: list[float], *, default: float = 0.0) -> float:
    return sum(values) / len(values) if values else default

# exceptions
try:
    value = int(raw)
except ValueError as exc:
    raise SystemExit(f"not a number: {raw!r}") from exc
finally:
    handle.close()
```

## A.2 Tracebacks, decoded

Read a traceback bottom-up. The last line is the error type and message; the frame above it is where it happened; the frames below are how you got there.

| Message | Usual cause | Fix |
|---|---|---|
| `SyntaxError` | missing `:`, unclosed bracket, bad indent | read the caret position |
| `IndentationError` | tabs mixed with spaces | convert file to 4 spaces |
| `NameError` | typo, or use before assignment | check spelling and order |
| `TypeError: can only concatenate str` | `"a" + 1` | `f"a{1}"` or `str(1)` |
| `TypeError: 'NoneType' object is not subscriptable` | function returned `None` | check the return, handle absence |
| `KeyError` | key not in dict | `.get(k)`, or `if k in d` |
| `IndexError` | off-by-one or empty list | guard with `if rows:` |
| `AttributeError: 'str' object has no attribute 'read'` | passed text where a file was expected | check the argument order |
| `ValueError: invalid literal for int()` | non-numeric text | validate first, strip whitespace |
| `FileNotFoundError` | wrong relative path | print `Path.cwd()` and `__file__` |
| `ModuleNotFoundError` | wrong interpreter or not installed | `python -c "import sys; print(sys.executable)"` |
| `UnicodeDecodeError` | non-UTF-8 file | pass `encoding="latin-1"` or `errors="replace"` |
| `RecursionError` | missing base case | add the base case |

The habit that beats memorisation: reproduce the error in ten lines. A minimal reproduction either shows you the bug or gives you something to search for.

## A.3 Standard library tour

| Module | Use it for |
|---|---|
| `argparse` | command-line arguments, `--help`, usage errors |
| `csv` | reading and writing CSV with quoting |
| `collections.Counter` | counting things |
| `collections.defaultdict` | grouping without `setdefault` |
| `collections.deque` | a queue with fast `popleft` |
| `dataclasses` | records: fields, constructor, repr, equality |
| `datetime` | dates, times, durations, timezones |
| `decimal` | money, exact arithmetic |
| `enum` | fixed sets of named values |
| `functools.lru_cache` | memoisation in one line |
| `glob` | finding files by pattern |
| `hashlib` | checksums, content and ETags |
| `itertools` | `chain`, `groupby`, `islice`, `product` |
| `json` | reading and writing JSON |
| `logging` | levels, handlers, structured output |
| `math` / `statistics` | numbers, mean, median, quantiles |
| `os` / `pathlib` | paths and the filesystem (prefer `pathlib`) |
| `random` | sampling, shuffling, seeds |
| `re` | patterns in text |
| `shutil` | copying, moving, removing trees |
| `sqlite3` | a real database in one file |
| `subprocess` | running another program |
| `sys` | `argv`, `exit`, `stdin`, `stderr` |
| `tempfile` | throwaway files in tests |
| `textwrap` | wrapping and indenting text |
| `time` | `perf_counter` for measuring, `sleep` |
| `tomllib` | reading TOML config (3.11+) |
| `urllib.request` | HTTP without dependencies |
| `uuid` | unique identifiers |
| `zoneinfo` | timezone database (3.9+) |

Before installing a package, check whether one of those does the job. In this programme they almost always do.

## A.4 The `pathlib` cheat sheet

```python
from pathlib import Path

p = Path("data/sales.csv")
p.parent                 # data
p.name                   # sales.csv
p.stem                   # sales
p.suffix                 # .csv
p.exists()
p.is_dir()
p.resolve()              # absolute, symlinks resolved
p.read_text(encoding="utf-8")
p.write_text("x", encoding="utf-8")
p.open(encoding="utf-8")
p.with_suffix(".json")   # data/sales.json
p.parent / "other.txt"
list(Path("data").glob("*.csv"))
list(Path(".").rglob("*.py"))
p.mkdir(parents=True, exist_ok=True)
p.unlink(missing_ok=True)
```

## A.5 `pytest` in one page

```python
import pytest

def test_something():
    assert add(2, 3) == 5

@pytest.mark.parametrize("text,expected", [
    ("3", 3),
    ("-2", -2),
])
def test_parse(text, expected):
    assert parse(text) == expected

def test_raises():
    with pytest.raises(ValueError, match="empty"):
        parse("")

def test_with_tmp(tmp_path):
    p = tmp_path / "in.txt"
    p.write_text("a\nb\n", encoding="utf-8")
    assert count_lines(p) == 2

@pytest.fixture
def rows():
    return [{"level": "INFO"}, {"level": "ERROR"}]

def test_with_fixture(rows):
    assert count_errors(rows) == 1
```

- File names `test_*.py`, functions `test_*`.
- One behaviour per test, named after the behaviour.
- `-q` quiet, `-k pattern` select, `-x` stop at first failure, `-vv` show diffs.
- Assert on values, not on truthiness: `assert result == 3` beats `assert result`.

## A.6 `logging` in ten lines

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("logreport")

log.debug("parsed %d lines", len(lines))   # lazy formatting: no f-string
log.info("report written to %s", out)
log.warning("skipped %d malformed lines", skipped)
log.error("could not read %s: %s", path, exc)
```

Logs go to stderr; command output goes to stdout. That separation is what makes `logreport > report.md` work.

| Level | Use for |
|---|---|
| DEBUG | values you need when diagnosing |
| INFO | normal milestones: started, wrote 120 rows |
| WARNING | something recovered: skipped 3 bad rows |
| ERROR | an operation failed; the program may continue |
| CRITICAL | the program cannot continue |

## A.7 Exit codes

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | general failure |
| 2 | usage error (bad arguments) |
| 64 | command line usage (sysexits) |
| 65 | bad input data |
| 66 | input file missing |
| 70 | internal software error |
| 73 | cannot create output |
| 130 | interrupted (Ctrl-C) |

`argparse` exits with 2 on bad arguments, which is why 2 is not free for other meanings.

## A.8 Git commands for a solo learner

```bash
git status                      # what changed
git diff                        # what changed, line by line
git add -A && git commit -m "..."   # snapshot
git log --oneline -10           # recent history
git log -S "def summarise"      # when did this appear
git diff HEAD~1                 # last commit's change
git restore <file>              # discard uncommitted changes to a file
git switch -c experiment        # try something safely
```

Commit at every green test run. A commit is a save point, not an announcement.

## A.9 Glossary

| Term | Meaning |
|---|---|
| argument / parameter | value passed in / name it binds to |
| assertion | a statement that must be true, or the test fails |
| blocking I/O | work that waits on disk or network |
| call stack | the chain of functions currently running |
| comprehension | expression that builds a collection in one line |
| dataclass | class generated from field declarations |
| decorator | function that wraps another (`@lru_cache`) |
| dependency | code your project needs to run |
| docstring | string literal documenting a module or function |
| duck typing | behaviour matters, type does not |
| exception | object representing a failure, raised and caught |
| fixture | reusable test setup |
| generator | function yielding values lazily (`yield`) |
| idempotent | running it twice gives the same result |
| immutable | cannot be changed after creation (str, tuple) |
| import path | the dotted name Python resolves to a module |
| interpreter | the program running your `.py` file |
| iteration | visiting items one at a time |
| JSON | text format for nested data |
| keyword argument | passed by name (`timeout=5`) |
| lazy | computed only when needed |
| mutable | can be changed in place (list, dict) |
| `None` | absence of a value; not zero, not empty |
| `pathlib` | standard library for filesystem paths |
| pyproject | the file declaring a project's metadata and tools |
| refactor | change structure without changing behaviour |
| regression | a bug that used to work |
| REPL | interactive Python prompt |
| scope | where a name is visible |
| slicing | `rows[1:5]` |
| stdlib | the standard library |
| stub | replacement for a dependency in a test |
| traceback | the report of where an error happened |
| type hint | annotation of an expected type |
| unit test | test of one function in isolation |
| UTF-8 | the default text encoding you should assume |
| venv | isolated Python environment |
| yield | suspend a generator and produce a value |

## A.10 Where to go next

- **FDE-130** takes the same language further: complexity, sorting, searching, graphs, and an algorithm visualiser you deploy.
- **FDE-140** supplies the discrete maths those algorithms lean on.
- When you meet a library, read its README, then its tests. The tests are the documentation that cannot lie.

The measure of this course is not that you know Python. It is that a stranger can install your tool, run it, read the failure messages, and trust the output. That is what the next three years of this programme build on.
