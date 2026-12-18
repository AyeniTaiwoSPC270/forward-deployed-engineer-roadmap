# Lab 2 — Cleaning a customer's CSV

**Time:** 4 hours · **Weight:** 40% of the lab mark · **Due:** Saturday of week 5

## Goal

A shop owner exports orders from three different systems and concatenates the files. The result
has spaces around headers, spaces around values, Windows line endings, and rows where the amount
is blank. Every downstream tool — their spreadsheet, your report, their accountant — chokes on
it. Write the normaliser.

The output is a file, not a printout: it will be opened by Excel, loaded by pandas, and
diffed against tomorrow's export. That makes it a data contract, and the details matter more
than they look.

## The input

`starter/messy.csv`:

```
Date, Amount ,Customer
2026-11-01, 1200 ,Acme Ltd
2026-11-02,900, Beta Corp
2026-11-03,,Gamma
2026-11-04,1500 ,Acme Ltd
```

Problems, all of which must be handled:

1. The header has inconsistent spacing and case.
2. Values have leading and trailing spaces.
3. One row has an empty amount.
4. The file may use CRLF line endings (the starter does, as exported from Windows).

## Required interface

```bash
./clean.sh <input.csv> <output.csv>
```

**Output file**

- Header, normalised: trimmed, lowercased, spaces replaced with underscores →
  `date,amount,customer`
- One line per kept row, fields trimmed, comma-separated, no spaces after commas.
- Rows are kept **in input order**.
- Line endings are LF (`\n`), even if the input was CRLF.
- Rows are dropped when the amount is empty, not a number, zero, or negative.
- The output file is created fresh; if it exists, it is overwritten.

**stderr** — exactly two lines:

```
kept: <N>
dropped: <M>
```

**Exit codes**

| Situation | Code |
|---|---|
| success | 0 |
| wrong number of arguments | 64 |
| input file does not exist | 66 |
| output cannot be written (e.g. directory does not exist) | 73 |

## Example

```bash
$ ./clean.sh starter/messy.csv out.csv
kept: 3
dropped: 1
$ cat out.csv
date,amount,customer
2026-11-01,1200,Acme Ltd
2026-11-02,900,Beta Corp
2026-11-04,1500,Acme Ltd
```

## Acceptance criteria

1. Header normalised for every column, however many columns there are.
2. Values trimmed; CR stripped from the end of every line.
3. Empty, non-numeric, zero and negative amounts dropped and counted.
4. Kept rows preserve input order and never gain extra spaces.
5. LF output even when the input is CRLF.
6. stderr has the two counts; stdout has nothing on success.
7. Exit 64 / 66 / 73 behave as specified, and no partial output file is left after a failure.
8. `shellcheck clean.sh` reports no errors.

## How it is marked

| Criterion | Points |
|---|---|
| Header and value trimming | 20 |
| Amount validation and rejection count | 25 |
| Exact output bytes (commas, no spaces, LF) | 20 |
| stderr counts and clean stdout | 10 |
| Exit codes, including unwritable output | 15 |
| CRLF input handled | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **The header keeps its spaces.** You are trimming `$0` instead of the fields. Normalise each
   field in a loop and print the rebuilt line.
2. **The output still has CRLF.** `awk` passes the `\r` through as part of the last field. Trim
   `[[:space:]]`, which includes `\r`, from both ends of every field.
3. **Rows that should be dropped are kept.** `$2 != ""` is not enough: `"abc"` is also non-empty.
   Require a numeric shape — `^[0-9]+(\.[0-9]+)?$` — or let `awk` convert and check the result.
4. **The counts are wrong.** `NR` counts input lines including the header. Keep your own
   `kept`/`dropped` counters and print them in `END`.
5. **The output file is created before the input is validated.** Check the input first, then
   write. A failed run must leave no half-written CSV for the accountant to open.

## Why this lab is harder than it looks

There are three temptations, and the tests catch all of them: normalising in your head and
hard-coding `date,amount,customer` (breaks on a fourth column), splitting on commas without
handling spaces (breaks on `"Acme, Ltd"`, which is a later lab), and writing the file before
validating the input (leaves corrupt output on failure).

The professional version handles the first two by construction and the third by ordering the
work: **validate, then write.**
