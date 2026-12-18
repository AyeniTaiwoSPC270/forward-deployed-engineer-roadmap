# Lab 3 — Stock report from a spreadsheet export

**Time:** 4 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 9

## Goal

A warehouse manager exports stock levels to CSV every Monday and reads them by eye. You are
replacing that with `stockcheck.py`: it validates the export, computes days of cover, decides
what to reorder, and prints a Markdown report that can be pasted straight into the team wiki.

By the end you will have written the loop-over-rows logic, the validation-with-line-numbers
logic, and the sort-with-`None` logic that every data tool needs.

## Required interface

```bash
python stockcheck.py <file.csv> [--json]
```

Default output is a Markdown report on stdout. `--json` prints a single JSON object instead.

### Input format

UTF-8 CSV with this header, in any column order:

```csv
sku,name,on_hand,reorder_point,daily_sales,unit_cost
A-100,Widget,4,10,2.0,3.50
```

| Column | Type | Rule |
|---|---|---|
| `sku` | text | trimmed, must not be empty |
| `name` | text | trimmed, kept as-is (Unicode preserved) |
| `on_hand` | integer | `>= 0` |
| `reorder_point` | integer | `>= 0` |
| `daily_sales` | float | `>= 0`; `0` means no demand |
| `unit_cost` | float | `>= 0` |

Data rows start at **line 2**. Extra columns are ignored. Blank lines are skipped by `csv`.

### Derived values

- `days_cover` = `round(on_hand / daily_sales, 1)` when `daily_sales > 0`, else `null`. It is
  printed as `—` in Markdown and one decimal place otherwise (`2.0`, `40.0`).
- `status`:
  - `critical` if `on_hand <= reorder_point` (equality counts — you are already at the trigger);
  - else `watch` if `days_cover` is not null and `< 14`;
  - else `ok`.
- `order_qty` = `max(0, ceil(28 * daily_sales) - on_hand)` when status is not `ok`, else `0`.
- Rows are sorted by `days_cover` ascending, `null` last, ties broken by `sku`.

### Markdown output

```markdown
# Stock report

5 SKUs · 3 need action · stock value $787.20

| SKU | Name | On hand | Days cover | Status | Order |
|---|---|---|---|---|---|
| A-100 | Widget | 4 | 2.0 | critical | 52 |
| D-400 | Gizmo | 12 | 4.0 | watch | 72 |
| B-200 | Gadget | 60 | 40.0 | ok | 0 |
| C-300 | Doohickey | 0 | — | critical | 0 |
| E-500 | Thing | 100 | — | ok | 0 |

Order 124 units in total.
```

- "need action" counts rows whose status is not `ok`.
- Stock value is `sum(on_hand * unit_cost)` formatted with a comma thousands separator and two
  decimals: `${value:,.2f}`.
- The file ends with a newline after the total line.

### `--json` output

```json
{
  "count": 5,
  "items": [
    {"sku": "A-100", "name": "Widget", "on_hand": 4, "reorder_point": 10,
     "daily_sales": 2.0, "unit_cost": 3.5, "days_cover": 2.0,
     "status": "critical", "order_qty": 52}
  ]
}
```

Same order as the Markdown table. Numbers stay numbers; `days_cover` is `null` when undefined.

## Errors and exit codes

| Situation | Exit | stderr |
|---|---|---|
| success | 0 | — |
| file missing or not a file | 66 | `stockcheck: no such file: <path>` |
| missing column | 65 | `stockcheck: missing column: <name>` |
| non-numeric field | 65 | `stockcheck: row N: bad number (...)` |
| negative value | 65 | `stockcheck: row N: negative value` |
| empty `sku` | 65 | `stockcheck: row N: empty sku` |
| no data rows | 65 | `stockcheck: no data rows` |
| `argparse` misuse | 2 | usage |

On every non-zero exit, stdout must be empty: build the whole report before printing anything.

## Acceptance criteria

1. Markdown report matches the example byte for byte (minus the row data you generate).
2. Sorting puts `null` coverage last, regardless of how many there are.
3. `on_hand == reorder_point` is `critical`, not `watch`.
4. `14.0` days cover is `ok`; `13.9` is `watch`.
5. `order_qty` rounds **up** — you cannot order 30.8 units.
6. Error messages name the row number as it appears in the file, header being line 1.
7. Unicode names survive unchanged in both output modes.
8. No third-party imports.

## How it is marked

| Criterion | Points |
|---|---|
| Validation: columns, numbers, negatives, empty sku, rows | 25 |
| Derived values: cover, status boundaries, order qty | 25 |
| Markdown structure, totals, formatting | 20 |
| Sorting including `None` last | 10 |
| JSON mode | 10 |
| Exit codes, empty stdout on failure, `main` returns int | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **`csv.DictReader` gives you dicts keyed by header.** `enumerate(reader, start=2)` gives the
   file line number for error messages, because line 1 is the header.
2. **`csv` leaves strings.** Convert explicitly and catch `ValueError` around the conversions only,
   so the message can say which row and which failure.
3. **Sorting with `None` is easy if `None` never reaches the key comparison.** Use a tuple whose
   first element is `days is None`: `False < True`, so real numbers sort first, `None` last.
4. **`math.ceil`, not `round`.** `ceil(30.8) == 31`. `int(x + 0.999)` is a bug waiting for a
   float that is already whole.
5. **Format money with an f-string spec**, `f"${value:,.2f}"`. Building it by concatenating
   `round()` output loses trailing zeros.
6. **Raise, don't print.** A custom `DataError` raised deep in parsing and caught once in `main`
   keeps every failure on the same path, so no half-written report can reach stdout.

## The professional detail

The warehouse export will one day contain `N/A`, a negative count from a stock adjustment, and a
duplicated header because someone concatenated two months of files. None of these should produce
a traceback in front of a customer, and none should produce a report that silently drops rows.
Exit 65 with a row number is the difference between a five-minute fix and an afternoon of
"which file is wrong?".
