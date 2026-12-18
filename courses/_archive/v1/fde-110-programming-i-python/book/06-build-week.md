# Build week: a tool you would actually use

> Twelve hours, one tool, and a hard rule: it must be something a stranger can install and run from the instructions alone.

## The shape of the week

| Day | What you do | Output |
|---|---|---|
| Mon | Re-read the brief; write the CLI's help text first | `--help` that a stranger understands |
| Tue | Write `profile_rows` against three handwritten rows | functions that pass two tests |
| Wed | Add file reading; point it at the ugliest CSV you own | first real output |
| Thu | Add edges: empty file, one column, 200 columns, `--limit` | a failing test per edge, then a pass |
| Fri | Write the README with a copy-pasteable example | instructions you can follow cold |
| Sat | Run it on three real files; fix what breaks | a tool that has survived contact |
| Sun | Record the demo; write the log | `P1` submitted |

## Write the help text first

This is the cheapest design tool you own. If you cannot describe the tool in four lines,
you do not know what you are building.

:::terminal
$ datapeek --help
usage: datapeek [-h] [--limit N] [--json] [-v] path

Profile a CSV file: row count, column kinds, nulls, distinct values, ranges.

positional arguments:
  path           path to the CSV file

options:
  -h, --help     show this help message and exit
  --limit N      profile only the first N rows
  --json         emit JSON instead of a table
  -v, --verbose  repeat for more detail
:::

If the help text is vague, the code will be too. If it is specific, half the implementation
is already decided.

## Keep the layers apart

```text
cli.py       argparse, printing, exit codes — no data logic
io.py        read_csv, write_json — no decisions about validity
profile.py   pure functions: rows in, facts out — no I/O, no printing
```

Three payoffs, all immediate:

- `profile.py` is tested without touching the disk, so tests run in milliseconds;
- when the customer's export is semicolon-delimited, you change `io.py` only;
- when somebody wants JSON output, `cli.py` gains one flag and `profile.py` is untouched.

The failure mode this prevents is the 400-line `main()` where reading, validating,
printing and formatting are interleaved, and every change risks three others.

## Handle the edges before the happy path

Write these tests on Thursday, even though the happy path is more fun:

```python
def test_empty_file_has_zero_rows(tmp_path): ...
def test_single_column_has_no_ranges(tmp_path): ...
def test_header_only_is_not_an_error(tmp_path): ...
def test_duplicate_header_names_are_disambiguated(tmp_path): ...
def test_not_a_csv_raises_dataerror(tmp_path): ...
```

Each one is a customer's file you have not seen yet. `argparse`'s `type=` handles the
obvious CLI mistakes; these tests handle the data mistakes, which are the ones that arrive
by email at 18:55 on a Friday.

## The README is part of the deliverable

Four sections, no more:

1. **What it does** — one sentence, no jargon.
2. **Install** — `pip install -r requirements.txt`, exact.
3. **Run** — a copy-pasteable example with a real file and its real output.
4. **Limits** — what it does not do. This section is why people trust the tool.

Stating limits is not weakness. "Handles UTF-8 and latin-1; will not parse Excel files"
saves a support conversation and prevents a wrong number from being believed.

:::box watch "Record a 90-second demo"
Screen-record yourself running the tool on a real file: broken input visible, errors
visible, then the report. It is the first artefact in your portfolio that a non-technical
person can understand without help, and it takes fifteen minutes.
:::

## Marking, and what each part is really asking

| Component | Points | What is being judged |
|---|---|---|
| Tests pass | 6 | the tool behaves as documented |
| Correctness on unseen files | 4 | you handled edges, not just your sample |
| CLI design | 3 | help text, exit codes, stdout vs stderr |
| README | 2 | a stranger can run it |

Notice that "clever code" is nowhere on that list. Nobody is grading your elegance at
this stage; they are grading whether it works when they run it.

## After this course

You now have the language. `FDE-120` takes it into data structures and algorithms, where
the question changes from "does it work" to "does it still work when the customer's file
is four million rows". The habits — pure functions, explicit failure, tests as
specification — do not change at all, which is why they were worth eight weeks.
