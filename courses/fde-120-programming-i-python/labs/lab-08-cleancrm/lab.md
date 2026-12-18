# Lab 8 — The capstone: clean a CRM export

**Time:** 6 hours · **Weight:** 9% of the lab mark (capstone) · **Due:** Saturday of week 14

## Goal

This is the last lab of the course and the closest to a real ticket. A sales team hands you
`contacts.csv`, exported from a CRM by someone who typed in a hurry. Half the emails are
capitalised, one has two `@` signs, phone numbers are in four formats, one row has no name, and
the same person was imported twice.

Build `cleancrm.py` to produce two files: `contacts.csv` with clean, deduplicated records, and
`rejects.csv` with every row you refused and the reason. Then report the counts.

It uses everything: `csv`, `re`, sets, exceptions, argument parsing, `pathlib`. There is no new
syntax in this lab. That is the point.

## Required interface

```bash
python cleancrm.py <contacts.csv> [--out-dir DIR]
```

`--out-dir` defaults to `.` and is created if missing.

### Input

UTF-8 CSV; the header must contain `name,email,phone,company` (extra columns ignored, order
irrelevant). Data rows start at line 2.

### Cleaning rules

| Field | Rule |
|---|---|
| `name` | Collapse every run of whitespace to one space and trim. Fewer than 2 characters → reject `missing name`. |
| `email` | Trim, lowercase, then match `^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$`. No match → reject `invalid email`. |
| `phone` | Remove every non-digit. If the input starts with `+`, require 8–15 digits and output `+` + digits. If it has no `+`: exactly 10 digits → `+1` + digits; 11 digits beginning with `1` → `+` + digits; anything else → reject `invalid phone`. |
| `company` | Collapse whitespace and trim. May be empty. |

Checks run in that order: a row with a missing name and a bad email reports `missing name`.

Duplicate detection runs **after** cleaning, on the cleaned email, within the file: the first
occurrence is kept, every later one is rejected with reason `duplicate`.

### Output files

`contacts.csv`, sorted in input order, header:

```csv
email,name,phone,company
ada@example.com,Ada Lovelace,+15550109999,Analytical Engines Ltd
```

`rejects.csv`, in input order, header:

```csv
row,reason,name,email,phone,company
4,invalid email,Alan Turing,alan@@example.com,+44 20 7946 0958,
```

- `row` is the original file line number (header is line 1).
- The other columns are the **raw** values, before cleaning and without trimming — so the person
  fixing the export can find the original row.
- `email` in a reject is the cleaned email when the reason is `duplicate`, the raw value otherwise.
- Values containing commas are quoted by `csv`; do not hand-format.

Both files use `newline=""` and UTF-8.

### Report on stdout

```text
rows: 8
accepted: 4
rejected: 4
duplicates: 1
wrote contacts.csv, rejects.csv
```

`rows = accepted + rejected`.

## Errors and exit codes

| Situation | Exit | stderr |
|---|---|---|
| success | 0 | — |
| missing input file | 66 | `cleancrm: no such file: <path>` |
| missing column | 65 | `cleancrm: missing column <name>` |
| empty file or no data rows | 65 | `cleancrm: no rows` |
| `argparse` misuse | 2 | usage |

Resource errors (66) and data errors (65) happen **before** any output file is opened. A failed
run must leave no `contacts.csv` behind.

## Acceptance criteria

1. On `fixtures/contacts_dirty.csv`: 8 rows, 4 accepted, 4 rejected, 1 duplicate.
2. Output email order is `ada@…, grace@…, zoe@example.se, barbara@…` — original order, not sorted.
3. `  Ada   Lovelace ` becomes `Ada Lovelace`; `ADA@Example.COM ` becomes `ada@example.com`.
4. `(555) 010-9999` → `+15550109999`; `+46 8 123 456` → `+468123456`; `12345` rejected.
5. `alan@@example.com` rejected as `invalid email`; `jo@localhost` too.
6. Empty name rejected as `missing name`; a one-character name too.
7. The duplicate keeps the first record and rejects row 7.
8. `rejects.csv` preserves raw whitespace and the original phone formatting.
9. A missing column exits 65 and creates no files; a missing input exits 66.
10. No third-party imports; regexes are module-level constants.

## How it is marked

| Criterion | Points |
|---|---|
| Email regex and cleaning | 20 |
| Phone normalisation, all three accepted forms and rejection | 20 |
| Name/company whitespace, empty-name rejection | 10 |
| Duplicate detection and first-wins | 10 |
| `rejects.csv`: row numbers, reasons, raw values | 20 |
| Report, ordering, UTF-8, quoting | 10 |
| Exit codes, no partial output, structure | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Write the regex before the code.** `^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$`
   rejects `jo@localhost` because the final `\.[a-z]{2,}` is mandatory, and rejects `alan@@`
   because the local part cannot contain `@`. Test it on six strings in the REPL first.
2. **Lowercase before matching.** `ADA@Example.COM` is valid once lowercased; matching first
   costs you a special case.
3. **`re.sub(r"\D+", "", phone)`** strips everything that is not a digit; check the `+` on the raw
   string before stripping.
4. **One function per field, each raising `ValueError(reason)`.** Then the row loop is a single
   `try`, and `rejects.csv` gets the reason without a chain of `elif`s.
5. **A set is the duplicate detector.** `if email in seen: reject("duplicate")` — but only after
   `clean_row` has succeeded, otherwise invalid rows pollute the set.
6. **Build before writing.** Process everything into two lists, then `mkdir` and write. If you
   open the output first, a `missing column` error leaves a truncated file behind.

## The professional detail

This is the lab that most resembles the first week of a forward-deployed engagement: a customer
hands over a spreadsheet, and the deliverable is not "a script" but **two files and a count**.
The rejects file is the part that gets you invited back. It lets the customer fix their export
without asking you which rows you dropped, and it is the evidence that you did not silently lose
data. Customers forgive a rule they disagree with; they do not forgive a row that vanished.
