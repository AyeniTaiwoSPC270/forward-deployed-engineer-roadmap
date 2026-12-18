# Your first program that does something real

> Not a calculator, not a to-do list. A program that reads a file of orders, finds the mistakes, and prints a summary someone could use — because that is the shape of the work.

You are going to build `orders_report.py`. It reads a CSV file of orders, prints a summary
per day, and flags rows it cannot make sense of. It is about fifty lines. It is also,
structurally, a small version of what data engineers and analysts do all day.

## The data

Save this as `orders.csv` in the same folder as your script. Deliberately, it contains
problems: a blank price, a negative quantity, a date in a different format.

```csv
date,item,qty,unit_price
2026-11-23,rice,3,1500
2026-11-23,beans,2,900
2026-11-24,rice,1,1500
2026-11-24,oil,2,
2026-11-25,beans,-1,900
2026-11-25,rice,2,1500
26/11/2026,oil,1,3200
2026-11-26,rice,4,1500
```

The correct answer is not obvious, and that is the point. What should the script do with the
row that has no price? Skip it and report it? Treat it as zero? Stop with an error? In a real
engagement you would ask the customer. Here, write down your decision in one line at the top
of the file, then implement it.

## The program, in pieces

Start with the shape, not the details. Every reporting script has four parts:

1. **Read** the file into rows.
2. **Validate** each row, collecting problems instead of crashing.
3. **Aggregate** the good rows.
4. **Report** the result, in a form a person can use.

### 1. Read

```python
import csv
from collections import defaultdict

def read_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))
```

Three things to notice. `newline=""` is required by the `csv` module on Windows. `encoding`
is explicit because the default varies by machine, and implicit encodings are how you get a
`UnicodeDecodeError` in production. `DictReader` turns each row into a dictionary keyed by
the header line, which is far less error-prone than counting commas.

### 2. Validate

```python
def parse_row(row, line_no):
    """Return (record, None) or (None, problem)."""
    try:
        day = row["date"].strip()
        qty = int(row["qty"])
        price = float(row["unit_price"])
    except (KeyError, ValueError) as exc:
        return None, f"line {line_no}: unreadable ({exc})"

    if qty <= 0:
        return None, f"line {line_no}: quantity {qty}"
    if price <= 0:
        return None, f"line {line_no}: price {price}"
    if len(day) != 10 or day[4] != "-":
        return None, f"line {line_no}: date format {day!r}"

    return {"date": day, "item": row["item"].strip(), "qty": qty,
            "price": price}, None
```

This function has one job and one exit convention. It never raises: bad data is expected, so
it becomes a message. Notice that the code checks *business* rules (quantity must be
positive) as well as *format* rules. Format checking without business rules is how you ship a
report full of nonsense that is technically well-formed.

The date rule is deliberately crude — `2026-11-23` is fine, `26/11/2026` is rejected. In
FDE-120 you will use `datetime.strptime` and handle several formats properly. For now,
rejecting loudly is better than guessing quietly.

### 3. Aggregate

```python
def summarise(records):
    by_day = defaultdict(lambda: {"orders": 0, "revenue": 0.0})
    for r in records:
        bucket = by_day[r["date"]]
        bucket["orders"] += 1
        bucket["revenue"] += r["qty"] * r["price"]
    return dict(sorted(by_day.items()))
```

`defaultdict` removes the "if the key isn't there yet, create it" dance. The `sorted()` makes
the output deterministic, which matters because a report that reorders itself between runs
looks broken to the person reading it.

Floats for money are wrong in real systems, and acceptable here only because the numbers are
small and the output is rounded. Write that down. Knowing when you are taking a shortcut is
different from not knowing.

### 4. Report

```python
def main():
    rows = read_rows("orders.csv")
    records, problems = [], []

    for i, row in enumerate(rows, start=2):   # start=2: line 1 is the header
        rec, problem = parse_row(row, i)
        if problem:
            problems.append(problem)
        else:
            records.append(rec)

    totals = summarise(records)

    print(f"{'date':<12}{'orders':>7}{'revenue':>12}")
    for day, t in totals.items():
        print(f"{day:<12}{t['orders']:>7}{t['revenue']:>12,.0f}")

    grand = sum(t["revenue"] for t in totals.values())
    print(f"\n{len(records)} orders, {grand:,.0f} total")

    if problems:
        print(f"\n{len(problems)} rows rejected:")
        for p in problems:
            print("  " + p)

if __name__ == "__main__":
    main()
```

`if __name__ == "__main__":` is the standard guard that runs `main()` only when the file is
executed, not when it is imported by a test. You will see it in every Python project for the
rest of your life.

Expected output with the sample data: 5 orders across three valid dates, one rejected for a
missing price, one for a negative quantity, one for the date format.

## The three things that will go wrong

**`FileNotFoundError`.** The script looks for `orders.csv` in the folder you ran it from, not
the folder the script is in. If you are unsure, print `Path.cwd()` at the top. This confuses
everyone once, and some people repeatedly.

**`UnicodeDecodeError`.** Your file was saved by Excel with a Windows encoding. Re-save as
CSV UTF-8, or pass `encoding="utf-8-sig"` to handle the byte-order mark Excel adds.

**A wrong total that looks plausible.** The most dangerous outcome. Before trusting the
script, compute the total for one day by hand and compare. If your script and your hand
disagree, one of you is wrong, and the machine is not automatically right.

## Make it yours

Three extensions, in increasing difficulty, and one of them is required for Lab 3:

1. **Change the report.** Print revenue per item instead of per day. Requires a different
   `defaultdict` key and nothing else.
2. **Add a rule.** Reject any order over 100 units and report it separately, because large
   orders should be checked by a person.
3. **Write a test.** Create `test_orders_report.py` with one test that feeds a known set of
   rows into `summarise` and asserts the total. Run it with `python -m pytest`. This is the
   moment you stop being someone who writes code and become someone who can prove it works.

## Why this exercise and not a to-do list

Because this is the job in miniature. Real inputs are dirty; real outputs are read by people
who will not read the error log; and the decision about what to do with bad rows is a
conversation, not a technical choice. A tutorial that gives you clean data teaches you to be
surprised later.

:::practice "Ship it small"
1. Type the program rather than copying it. Typing is how you meet the syntax errors.
2. Run it on the sample data, then break the data deliberately and confirm it does what you
   said it would.
3. Change the column order in the CSV and run it again. It should still work, because
   `DictReader` reads by name.
4. Add one column of your own to the data and to the summary.
:::

:::resources
WATCH | Python file input and CSV | https://www.youtube.com/results?search_query=python+csv+file+reading+writing | 20 min; Corey Schafer's version is the clearest
WATCH | Python dictionaries explained | https://www.youtube.com/results?search_query=python+dictionaries+explained | 15 min; focus on `defaultdict` at the end
READ | Python docs, `csv` module | https://docs.python.org/3/library/csv.html | Read the `DictReader` section only
READ | Real Python, "Reading and Writing CSV Files" | https://realpython.com/python-csv/ | The examples are close to this chapter
:::
