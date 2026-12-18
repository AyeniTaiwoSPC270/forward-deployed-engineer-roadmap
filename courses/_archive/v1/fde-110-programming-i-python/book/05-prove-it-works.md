# Prove it works

> You are not the customer. You do not have their data, their volume, or their patience. A test is a small, permanent argument that your function does what its docstring claims.

## The first test, and why it is three lines

```python
# tests/test_profile.py
from datapeek.profile import column_kind

def test_integers_are_numbers():
    assert column_kind(["1", "2", "-3"]) == "int"

def test_one_bad_value_means_string():
    assert column_kind(["1", "2", "N/A"]) == "string"

def test_empty_column_is_unknown():
    assert column_kind([]) == "unknown"
```

No framework ceremony. A file named `test_*.py`, functions named `test_*`, plain `assert`.
`pytest tests/ -v` finds them, runs them, and prints one line per test. That is the whole
contract, and it is why pytest won.

The third test is the one people forget: what does your function do with nothing? The
answer is a design decision, and if you do not decide it, a `ZeroDivisionError` will.

## What is worth testing

Test the **decisions**, not the plumbing. In `datapeek`, the interesting decisions are:

- what counts as an integer versus a float versus a string;
- what a blank cell means;
- how many decimal places a range is reported to;
- what happens with a single column, a single row, an empty file;
- whether the report is stable when run twice.

You do not test that `open()` works, or that `print()` prints. Those are the standard
library's tests.

:::box note "The bug you just fixed is a test that must exist"
Every time you fix something, add the test that would have caught it, before or alongside
the fix. That is how a codebase stops regressing, and it is the habit that makes people
want to work with you.
:::

## Arrange, act, assert

```python
def test_duplicate_rows_are_counted():
    rows = [{"region": "north", "amount": "10"}, {"region": "north", "amount": "10"}]
    profile = profile_rows(rows)                 # arrange + act
    assert profile.duplicates == 1               # assert
```

If a test needs more than those three beats, it is testing too much. A 40-line test with
five assertions is telling you the function has five jobs.

## Fixtures: the same bad file, forever

```python
import pytest

@pytest.fixture
def messy_csv(tmp_path):
    path = tmp_path / "messy.csv"
    path.write_text("\ufeffregion,day,amount\nNorth,2026-01-04,412.50\n\n", encoding="utf-8")
    return path

def test_bom_in_header_is_survivable(messy_csv):
    rows = read_sales(messy_csv)
    assert list(rows[0]) == ["region", "day", "amount"]
```

`tmp_path` is a fresh directory per test, cleaned up afterwards, so tests cannot affect
each other. Naming your fixtures after the *problem* they represent (`messy_csv`,
`truncated_json`) makes failure output self-explanatory.

## Reading a traceback without panic

Read from the bottom up:

```text
Traceback (most recent call last):
  File "cli.py", line 24, in main
    profile = profile_file(Path(args.path))
  File "profile.py", line 11, in profile_file
    rows = read_sales(path)
  File "io.py", line 9, in read_sales
    region = row["region"]
KeyError: '\ufeffregion'
```

The last line is the crash; the line above it is where it happened; the frame above that
is the caller. `\ufeffregion` tells you the header has a byte-order mark — the answer is
`encoding="utf-8-sig"`, and you now know this forever because a test would have caught it
on a fixture named `messy_csv`.

## The `P1` bar

`datapeek` is graded against a suite you did not write, which is the point. It is a
profiler for any CSV:

:::terminal
$ datapeek sales.csv
rows      41,204
columns   6

column    kind    nulls   distinct   range
region    string  0       4          north … south
day       date    0       180        2026-01-04 … 2026-06-30
amount    float   12      9,881      0.00 … 48,113.90
:::

To pass, it must handle a file with one column, a file with 200 columns, a file with no
rows, a file that is not CSV at all, and a column of 40,000 values without loading the
whole thing into memory if you promised `--limit`. Every one of those is a test, and the
tests are the specification.

:::practice "Write the failure first"
1. For `column_kind`, write a test for an empty column that you have not implemented.
2. Run pytest and watch it fail — read the failure message carefully.
3. Implement the minimum to make it pass.
4. Repeat for "one value is `N/A`".
This is the loop you will use for the rest of your career; it is called red, green, refactor
and it is not a religion, it is just faster than guessing.
:::

## Why this is graded so heavily

An FDE hands scripts to customers who run them without you. The ones that come back are
the ones with tests, because tests are how a script survives being edited by somebody who
is not its author — including you, in four months, having forgotten everything.
