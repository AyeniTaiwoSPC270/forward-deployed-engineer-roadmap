# Transform data, don't loop over indexes

> The moment you write `for i in range(len(rows))`, you have thrown away everything Python is good at. This chapter is the replacement.

## Four containers, four jobs

| Container | Use it when | Lookup cost | Ordered? |
|---|---|---|---|
| `list` | order matters, duplicates allowed | O(n) to find | yes |
| `dict` | you look things up by key | O(1) | insertion order |
| `set` | membership and de-duplication | O(1) | no |
| `tuple` | a fixed record, e.g. a row | O(n) | yes, immutable |

The practical rule: **if you find yourself searching a list for something, you wanted a
dict.** That one substitution turns a script that takes four minutes on a customer's
50,000 rows into one that takes under a second — and it is the difference between
"works on the sample" and "works on the export".

## A worked transformation

Here is the shape of nearly every data task you will do in this programme: take rows of
strings, build records, group, aggregate, sort, report.

```python
rows = [
    "north,2026-01-04,412.50",
    "south,2026-01-04,298.00",
    "north,2026-01-05,51.20",
    "",                                  # blank line, as exported
]

def parse(row: str) -> tuple[str, str, float] | None:
    if not row.strip():
        return None
    region, day, amount = row.split(",")
    return region, day, float(amount)

records = [r for r in map(parse, rows) if r]

totals: dict[str, float] = {}
for region, _day, amount in records:
    totals[region] = totals.get(region, 0.0) + amount

for region, total in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
    print(f"{region:<8} {total:>10,.2f}")
```

Four things to notice, because they recur in every assignment:

- `parse` returns `None` for junk rather than raising — the *decision* about junk lives
  in the caller;
- `[r for r in map(parse, rows) if r]` filters and transforms in one pass;
- `totals.get(region, 0.0)` avoids `KeyError` without an `if` branch;
- `key=lambda kv: kv[1]` sorts by value, not key.

## Comprehensions, and when not to

A comprehension is a `for` loop with the boilerplate removed. Use it when the body is a
single expression:

```python
names = [r["name"].lower() for r in records]
big = {k: v for k, v in totals.items() if v > 1000}
regions = {r[0] for r in records}          # set comprehension: de-dupe
```

Do not use it when the body needs a condition *and* an action, or needs a comment. Nested
comprehensions are a party trick; a reader should not need a pencil.

## The three data bugs you will actually ship

:::box warning "Bugs that pass every demo"
**Case and whitespace.** `"North"`, `"north"`, `" north"` are three regions. Normalise on
entry: `value.strip().lower()`.
**Missing versus zero.** `float("")` raises; `float("0")` does not. Decide which one a
blank cell means, once, and write it down.
**Mixed types in one column.** A column of numbers with one `"N/A"` in it becomes a
column of strings, and every total after that is text concatenation.
:::

These are exactly the failures `A2` is built around: a messy CSV in, clean JSON plus a
report out. The report matters as much as the JSON — a customer needs to know you
dropped 14 rows and why.

## Sorting is a skill

`sorted()` is stable, so you can sort twice for a two-level order, and `key=` takes any
function:

```python
sorted(records, key=lambda r: (r[1], -r[2]))   # by day, then biggest amount first
```

Never sort formatted strings. `"10"` sorts before `"9"`, and money formatted with commas
sorts by digit count. Sort the numbers, format at the edge.

:::practice "Same question, three ways"
Given `rows` of `"region,day,amount"`:
1. Total per region, sorted descending — using a loop and a dict.
2. The same, using `collections.Counter` or `defaultdict`.
3. The number of distinct days per region, in one comprehension-driven pass.
Then time all three on 100,000 generated rows and write down which you would ship and why.
:::

## What an FDE does with this

The customer hands you an export. It has 400,000 rows, mixed casing, two date formats and
a column that is sometimes a number. You have one afternoon to say something true about
it. The difference between "I'll get back to you" and "here is what is wrong with your
data, in five lines" is entirely the contents of this chapter.
