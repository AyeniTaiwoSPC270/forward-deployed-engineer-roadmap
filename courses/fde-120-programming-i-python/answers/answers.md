# FDE-120 Examination — model answers

**Marker's copy. 100 marks. Pass 70.**

> Award marks for the reasoning, not only the final token. Where several answers are defensible,
> the note says so; accept any answer that names the same mechanism. Do not award a mark for a
> number with no working where the question asked for working.

## Section A — Short answers (20 marks, 2 each)

**A1 (2).** `[]` is a non-empty container test: an empty list is falsy, so `if items:` skips the
block. `if items is not None:` asks a different question — "was a list supplied at all?" — and is
true for `[]`. *1 mark for falsy empty container, 1 for the identity check.*

**A2 (2).** `==` compares values, using `__eq__`; `is` compares object identity, i.e. whether two
names point at the same object. `is` is correct for `None`, `True`/`False`, and sentinels —
`if value is None`. *1 each.*

**A3 (2).** The default list is created once, when the `def` executes, and shared by every call
that omits the argument, so items accumulate across calls. The fix is `bucket=None` followed by
`if bucket is None: bucket = []`. *1 for created once, 1 for shared/accumulating.*

**A4 (2).** `d[key]` raises `KeyError` for a missing key; `d.get(key, 0)` returns the default `0`
instead. `get` is for optional data, `[]` is for data that must be there. *1 for no KeyError,
1 for the default.*

**A5 (2).** The file is closed. `with` calls `__exit__` whether the block completes or raises, so
the file descriptor is released and buffers are flushed/discarded consistently. *2 marks; 1 if
they say "closes it" without the exception case.*

**A6 (2).** `str` is text (code points); `bytes` is raw bytes. Comparing them raises `TypeError`
because there is no defined mapping between the two without an encoding. You must `.decode()` the
bytes (or `.encode()` the string) first, naming the encoding. *1 for text vs bytes, 1 for
encode/decode being required.*

**A7 (2).** A list of `(element, count)` tuples, the `n` highest counts, ties in insertion order
rather than any guaranteed sort. Since `Counter` preserves first-seen order, ties follow the input
order, so tests that depend on tie order must sort explicitly on `(-count, key)`. *1 for the shape,
1 for ties being unspecified.*

**A8 (2).** Stability means rows with equal scores keep their earlier order, so a report sorted
first by region and then by score leaves each region's rows in the same relative order — you do
not need a compound key to get two-level ordering. *1 for preserved order, 1 for the example.*

**A9 (2).** It converts every failure, including `KeyboardInterrupt`-adjacent bugs and typos, into
silent wrong behaviour: the program continues with missing data and reports success. Failures
should be caught at a boundary that can name them and exit non-zero. *1 for hiding bugs, 1 for
wrong-but-successful output.*

**A10 (2).** 65 is a data error (the input parsed as a file but its content was invalid); 66 is a
resource error (the file could not be opened at all). *1 each.*

## Section B — Reading code (30 marks)

**B1 (6).**

```text
'zoe-angström'
12
['zoe', 'angström']
```

`strip()` removes the outer spaces, `lower()` makes `Å` into `å` so the `å` replacement applies,
`ë` becomes `e`; `ö` was not in the replacement list and survives. Length is 12 characters
(`z o e - a n g s t r ö m`). *2 marks per line; a single character error in the slug costs 1, not
the whole line.*

**B2 (6).**

```text
[('a', 3), ('b', 2), ('c', 1)]
['b', 'a', 'c']
```

The sort key is `(-count, word)`, so descending count and alphabetical on ties. `list(counts)`
gives keys in **insertion** order: `b` was seen first. A candidate who writes `['a', 'b', 'c']`
has confused sorted output with dict order — 0 for that line. *4 for the first line, 2 for the
second.*

**B3 (8).**

```text
[2, 2, 2]
[0, 1, 2]
a b
```

The first lambda closes over the **variable** `i`, which is `2` by the time it is called. The
factory rebinds `n` as a parameter per call, so each lambda sees its own `n`. The sort comparison
uses `<` on strings, so `a` precedes `b`. *3, 3, 2.*

**B4 (10).**

```text
('INFO', 'started')
None
('WARN', 'spaced  message')
```

Line 1: `INFO\s+` then `.+` gives `started`. Line 2: level matching is case-sensitive, so
`warn` fails and `parse` returns `None`. Line 3: `strip()` removes the trailing spaces, `\s+`
consumes the three spaces after `WARN`, and `.+` keeps the internal double space. *3, 4, 3; a
candidate who prints `None` for the third line or `('WARN', 'spaced  message  ')` loses the
third mark only.*

## Section C — Debugging (25 marks)

**C1 (8).** The slice end is `start + size - 1`, which drops the last element of every chunk —
`[1]`, `[3]`, `[5]` instead of pairs. Corrected:

```python
out.append(items[start:start + size])
```

The test that catches it is any assertion on a full chunk, e.g. the given
`chunks([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]`; notice the final short chunk also needed the
Python slice to clamp, which it does. *4 for naming `- 1`/off-by-one, 2 for the fix, 2 for a test
that compares whole chunks rather than lengths.*

**C2 (8).** Same mutable-default bug as A3, with a nested structure: `seen={}` is one dict shared
by all calls, so state leaks between tests and between customers. Corrected:

```python
def collect(tag, seen=None):
    if seen is None:
        seen = {}
    seen.setdefault(tag, []).append(len(seen))
    return seen
```

The catching test is simply calling it twice with a fresh expectation — or running the suite in a
different order, which is why this bug is order-dependent. *4 for the shared default, 3 for the
fix, 1 for a test that calls it more than once or asserts the second call's return.*

**C3 (9).** `None` is not comparable to `float`: on the developer's machine (no `None` in the data,
or Python 2-era code) it sorted fine; in CI the fixture includes `None`, and `<` between `float`
and `NoneType` raises `TypeError`. Corrected:

```python
def worst(rows):
    present = [r for r in rows if r["days_cover"] is not None]
    if not present:
        return None
    return min(present, key=lambda r: r["days_cover"])
```

(The test that catches it supplies a row with `None`; a solution that returns `None` for all-`None`
input is also correct if documented.) *3 for the CI explanation, 3 for the developer explanation,
3 for a fix that either filters or sorts with a `(is None, value)` key.*

## Section D — Writing code (15 marks)

**Model answer:**

```python
def summarise(path):
    """Return count, total, min, max and mean of integers in a UTF-8 text file."""
    numbers = []
    with open(path, encoding="utf-8") as fh:
        for number, line in enumerate(fh, start=1):
            text = line.strip()
            if not text:
                continue
            try:
                numbers.append(int(text))
            except ValueError:
                raise ValueError(f"line {number}: not an integer") from None
    if not numbers:
        return {"count": 0, "total": 0, "min": None, "max": None, "mean": 0.0}
    total = sum(numbers)
    return {
        "count": len(numbers),
        "total": total,
        "min": min(numbers),
        "max": max(numbers),
        "mean": round(total / len(numbers), 2),
    }
```

*Parsing and line numbers 5:* iterating the file gives lines with `\n`; `enumerate(..., start=1)`
gives the right number after skipping blanks; `raise ... from None` suppresses the chained
`ValueError` noise. *Empty case 4:* all five keys, `min`/`max` as `None`, `mean` as `0.0` — a
division by zero here loses all 4. *Closing safely 3:* `with`, or `try/finally`; a version that
opens the file and never closes it, or closes only on success, loses 3. *Signature/docstring 3:*
the dict shape is part of the contract; a docstring that does not mention the empty case loses 1.

## Section E — Judgement (10 marks)

**E1 (5).** The `ï»¿` is a UTF-8 BOM decoded as Latin-1 (or a UTF-8 BOM read as text); the `\r` is
a CRLF file opened in a mode that does not translate newlines, or read with `newline=""` and then
split on `\n`. Fixes: open with `encoding="utf-8-sig"` to strip the BOM; open with `newline=""`
and use `csv` (or `.strip()` each field) to handle `\r\n`. *1 mark per cause named, 2 for the
matching fixes, 1 for mentioning `csv`/`utf-8-sig` by name.*

**E2 (5).** Both: keep the logic as functions in a module with a thin `main()` and a console entry
point, so the customer runs a command and the colleague imports a function. A pure script forces
the web handler to shell out and parse text; a pure package with no CLI forces the customer to
write Python. The trade-off is one extra file and a five-line `__main__`. *2 for "both" with the
module/CLI split, 2 for the two failure modes, 1 for naming the cost.*
