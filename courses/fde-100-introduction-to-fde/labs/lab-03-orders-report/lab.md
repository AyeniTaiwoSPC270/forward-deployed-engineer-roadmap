# Lab 3 — The orders report

**Time:** 4 hours · **Weight:** 40% of the lab mark · **Due:** Saturday of week 3

## Goal

Build a program that reads a dirty CSV of orders, validates every row without crashing, and
prints a summary a shop owner could act on. Then prove it works with a test you wrote.

This is the first artefact of your public portfolio. It must be in a public repository with a
README by Sunday.

## The data

`starter/orders.csv` contains eight rows and three kinds of problem: a blank price, a negative
quantity, and a date in the wrong format. There is no single right answer for what to do with
bad rows; there is a right *habit*: decide, write the decision down, make the program do it
consistently, and report what was rejected.

Copy `starter/orders_report.py` to `submission/orders_report.py` and fill in the functions.
The file has the signatures and the docstrings; the tests depend on those exact names.

## Required interface

```python
read_rows(path)            -> list[dict]        # header-keyed rows, as read
parse_row(row, line_no)    -> (record, problem) # exactly one is None
summarise(records)         -> dict[str, dict]   # date -> {"orders": int, "revenue": float}
main(path)                 -> int               # prints the report, returns exit code
```

`main` must return `0` when the report was produced, even if rows were rejected — a rejected
row is data, not a crash. It returns `1` only if the file cannot be read at all.

## Report format

```
date           orders      revenue
2026-11-23          2        6,300
2026-11-24          1        1,500
2026-11-25          1        3,000

4 orders, 10,800 total

3 rows rejected:
  line 4: price missing
  line 6: quantity -1
  line 7: date format '26/11/2026'
```

Column widths and the thousands separator are part of the specification; the tests do not
enforce the spacing, but the markers in the oral defence do. A report that is hard to read is
not finished.

## Acceptance criteria

1. `read_rows` returns every data row, including the bad ones.
2. `parse_row` never raises: bad rows return `None, "line N: reason"`.
3. `parse_row` rejects: missing or non-numeric price, zero or negative price, zero or
   negative quantity, and any date that is not exactly `YYYY-MM-DD`.
4. `summarise` groups by date, counts orders and sums `qty * unit_price`, sorted by date.
5. `main` prints the summary and the rejection list, then returns `0`.
6. A missing input file returns `1` and prints the reason, without a traceback.
7. `submission/test_orders_report.py` contains at least three tests, all passing.

## How it is marked

| Criterion | Points |
|---|---|
| `parse_row` handles all four rejection cases without raising | 25 |
| `summarise` is correct, sorted, and uses the right types | 20 |
| `main` output is readable and matches the format | 20 |
| Three or more meaningful tests, passing | 20 |
| Public repository with README and a clean commit history | 15 |

Pass mark 70. Tests are run with `python -m pytest tests/ -v` from this folder.

## Hint ladder

1. **`ValueError` escapes `parse_row`.** You are converting outside the `try`, or catching only
   one exception type. Wrap every conversion, catch `(KeyError, ValueError)`.
2. **`main` prints a traceback for a missing file.** Check existence first, or catch
   `FileNotFoundError` around the read and return `1` with a one-line message.
3. **The total is a long float.** Round only for display; keep the float in the data and format
   with `,.0f` at the edge.
4. **Your test passes but the program is wrong.** The test is asserting on data that does not
   exercise the bug. Feed it the bad rows.

## What good looks like

Someone else can clone the repository, run `python orders_report.py`, and get the report above
without asking you a single question. That is what "deployed" means at this stage, and the
README is half the work.
