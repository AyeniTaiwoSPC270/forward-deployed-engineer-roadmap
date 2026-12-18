# FDE-110 · Assignment Briefs

**100 points total.** Every submission goes in `work/FDE-110/<ID>/` and includes a `NOTES.md`.

> **`NOTES.md` is 15% of every assignment mark**, and it is also how you learn to debug yourself. Five sections: what I built, what broke, how I fixed it, what I'd change, hours spent.

🧪 All code assignments are graded partly by `tests/` — run them before submitting:

```bash
cd tests && pip install -r requirements.txt && pytest -v
```

---

## `A1` · Assignment — Data wrangling in pure Python · 20 pts · set W5 · due W6 Sun

**Goal:** variables, strings, lists, dicts, loops, functions — nothing else.

**Do this:** given a provided `sales.csv` (no pandas, no third-party libraries), write a script that:
1. reads it with the `csv` module,
2. filters rows by a date range passed on the command line,
3. groups totals by region,
4. prints a fixed-width table sorted by revenue,
5. handles: missing file, bad date format, empty result, and a row with a non-numeric amount.

**CLI contract** (the tests grade exactly this):

```
python wrangle.py <csv> --start YYYY-MM-DD --end YYYY-MM-DD [--json]

default : fixed-width table, header row, sorted by total revenue desc
total    : a final line with the overall total
--json   : [{"region": "north", "total": 130.49}, ...] same order, regions lowercased
errors   : exit code 2 + a message on stderr, never a traceback
```

**Submit:** `A1/wrangle.py`, `A1/sample_output.txt`, `A1/NOTES.md`.

**Requirements checklist:**
- [ ] No imports beyond the standard library
- [ ] Every function has a docstring
- [ ] Errors handled with clear messages, not tracebacks
- [ ] Sorting is stable and correct for ties

**Rubric (20):** 8 correctness on the tests · 5 input validation and error handling · 4 code clarity (names, small functions) · 3 `NOTES.md`.

**Common trap:** using `.get()` on a dict that should have been a `defaultdict` — and writing 30 lines where 5 would do.

---

## `Q1` · Quiz — 10 pts · due W6

10 questions, 20 min: types, mutability, slicing, truthiness, `==` vs `is`, loop patterns. In `quiz.md`.

---

## `A2` · Assignment — Files, errors and structure · 20 pts · set W7 · due W8 Sun

**Goal:** the difference between a script and a program.

**Do this:** build a CLI "link checker" that takes a text file of URLs and reports which ones fail. Requirements:
1. `argparse` with `--file`, `--timeout`, `--retries`, `--json`.
2. Per-URL result: status, elapsed, error type.
3. Retry transient failures (timeout, 5xx) up to `--retries` with backoff.
4. Write a summary (counts by outcome) and exit non-zero if any URL failed.
5. A `try/except` structure where no exception can kill the run.

**Submit:** `A2/linkcheck_cli.py`, `A2/sample_report.json`, `A2/NOTES.md`.

**Rubric (20):** 7 behaviour against the tests · 5 error handling and retries · 5 CLI design and output · 3 `NOTES.md`.

---

## `Q2` · Quiz — 10 pts · due W9

10 questions: exception types, `try/except/else/finally`, file modes, context managers, `argparse` basics, exit codes.

---

## `A3` · Assignment — Modules, classes and tests · 15 pts · set W9 · due W10 Sun

**Goal:** write something another person could maintain.

**Do this:** refactor `A2` into a package:
```
linkcheck/
  __init__.py
  cli.py        # only parsing + printing
  checker.py    # only fetching + retry logic
  report.py     # only formatting
tests/test_checker.py
```
Write **at least 8 pytest tests** for `checker.py` using `unittest.mock` (no real network calls in tests).

**Submit:** the package, the tests, `A3/NOTES.md` explaining what you moved and why.

**Rubric (15):** 6 structure and separation · 5 test quality and coverage of the retry logic · 4 `NOTES.md` reasoning.

---

## `E1` · Exam — 10 pts · due W11

45 min, closed book, in `quiz.md` §Exam: read a 40-line program with 3 bugs, write the fixes, and state the output of two small snippets.

---

## `P1` · Project — `datapeek` · 15 pts · set W9 · due W12 Sun

**Goal:** portfolio artefact **#1** — a small, real, useful CLI tool.

**Do this:** build `datapeek`, a command-line CSV inspector. It answers, for any CSV:
- how many rows and columns,
- each column's type guess (int / float / date / text),
- null counts and percentages,
- top 5 values per column,
- duplicate row count.

**CLI contract** (the tests grade exactly this):

```
datapeek <file.csv> [--json]

default : report with row count, column count, and per column: name, guessed type
          (int | float | date | text), nulls, null %, top 5 values
--json  : {"rows": int, "columns": int, "duplicates": int,
           "column_details": [{"name", "type", "nulls", "null_pct", "top_values"}]}
```

Requirements: `pip install -e .` installs a `datapeek` command; handles a 200,000-row file in under 30 seconds without reading it entirely into memory (stream it); ≥12 tests; a README with a real example and its output.

**Submit:** the repo contents in `P1/`, plus `P1/NOTES.md`.

**Rubric (15):** 5 output correctness · 4 memory/streaming behaviour · 3 test coverage · 3 README quality and `NOTES.md`.

**Why this one matters:** it is the first thing in your portfolio, and it is the pattern every later project follows — real tool, real README, real tests.
