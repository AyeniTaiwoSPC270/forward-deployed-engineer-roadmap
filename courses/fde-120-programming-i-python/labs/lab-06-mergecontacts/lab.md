# Lab 6 — Two exports, one customer list

**Time:** 4 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 12

## Goal

The marketing team exports contacts from two systems: the old CRM and the new newsletter tool.
The same person appears in both, with different capitalisation, stray spaces, and a name that was
updated in one system and not the other. Build `merge.py` to produce one clean list and a report
of what happened.

This is the lab where dicts and sets stop being syntax and become the tool: a dict to group, a set
to answer "which sources?", and `max`/`min` with a key to pick the winner.

## Required interface

```bash
python merge.py <primary.csv> <secondary.csv> [--out merged.csv]
```

### Input

Both files share this header (extra columns ignored):

```csv
email,name,signup_date
```

- `signup_date` is ISO `YYYY-MM-DD`; anything else is an error naming the file and row.
- `email` is normalised with `strip().lower()` before comparison.
- A row whose email is empty after normalisation is **rejected**: counted, not fatal, not merged.

### Merge rules

Group all accepted rows by normalised email — across both files, and within each file.

For each email:

- `name` comes from the row with the **latest** `signup_date`. On a date tie, the row from the
  **primary** file wins. If the tie is within one file, the later row wins.
- `sources` is `primary`, `secondary`, or `both` if the email appears in both files.
- `signup_date` is the **earliest** date seen for that email, formatted `YYYY-MM-DD`.

Output rows are sorted by email, then name, and written with header
`email,name,sources,signup_date`.

### Report

With `--out`, the merged CSV is written to that path and stdout gets:

```text
primary: 3 rows
secondary: 3 rows
merged: 4 contacts
duplicates: 2
rejected: 1
wrote merged.csv
```

- `rows` counts accepted rows per file, after rejecting empties.
- `duplicates` = accepted rows in both files − merged contacts.
- `rejected` is the total across both files.

Without `--out`, print **only** the CSV to stdout, header first, with `\n` line endings.

## Errors and exit codes

| Situation | Exit | stderr |
|---|---|---|
| success | 0 | — |
| missing file | 66 | `merge: no such file: <path>` |
| missing column | 65 | `merge: <label>: missing column <name>` |
| bad date | 65 | `merge: <label> row N: bad date '...'` |
| empty file or no data rows | 65 | `merge: <label>: no rows` |
| `argparse` misuse | 2 | usage |

`<label>` is `primary` or `secondary`. On failure stdout is empty and no output file is written.

## Acceptance criteria

1. Grace appears once, with the secondary (later) name and the primary (earlier) signup date.
2. Alan appears once with `sources=both`, the primary name (later date) and the 2024 date.
3. The rejected row with an empty email is counted and does not appear in the output.
4. Emails are lowercased and trimmed in the output; Unicode names survive.
5. A date tie between files picks the primary record; a tie inside one file picks the last row.
6. The report numbers match the fixtures exactly.
7. Without `--out`, stdout is a clean CSV with no report lines.
8. No third-party imports; grouping uses a dict, source detection a set.

## How it is marked

| Criterion | Points |
|---|---|
| Grouping across and within files | 25 |
| Winner selection: name by latest, date tie-break, earliest date | 25 |
| `sources` and duplicate/rejected accounting | 20 |
| CSV output: columns, order, `\n`, `--out` vs stdout | 15 |
| Validation and exit codes | 10 |
| Structure: `read`, `merge`, `main` separated | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **`groups.setdefault(email, []).append(row)`** is the grouping idiom. `collections.defaultdict`
   is the tidier alternative once you have seen both.
2. **`max(rows, key=...)` with a tuple** encodes two rules at once:
   `key=lambda r: (r["signup_date"], r["source"] == "primary")`. `False < True`, so on equal
   dates the primary row wins; within a file, `max` already returns the first maximal element —
   if you need the *last*, enumerate or reverse the list first.
3. **`{r["source"] for r in rows}`** is the set answer to `sources`. `len(...) > 1` means `both`.
4. **`min(r["signup_date"] for r in rows)`** works because `date` objects compare, and
   `.isoformat()` gives you the exact string back.
5. **Write CSV with `newline=""`.** Without it, Windows produces blank lines between records.
   For stdout use `lineterminator="\n"` so tests and pipes agree.
6. **Validate before writing anything.** Read both files, merge, then open the output file —
   a half-written CSV left behind after a validation error is worse than no file.

## The professional detail

"Duplicates" is a business word, not a technical one. The report exists so someone can say *"we
expected 2 duplicates and got 40 — the newsletter tool is exporting the same person under two
addresses"*. A merge that silently picks a name is unusable; a merge that explains its choices is
a product.
