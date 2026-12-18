# FDE-120 Examination

**Programming I: Python · Term 1 · 2 hours · 100 marks · pass 70**

> Closed book. One side of A4 of your own notes is allowed. No browser, no interpreter, no
> autocomplete. Where a question asks for output, write it exactly, including quotes and blank
> lines.

**Name:** ______________________  **Date:** ____________  **Score:** ______ / 100

## Instructions

1. Answer in the spaces provided. Marks are for reasoning as well as the final value; where a
   question says "explain", a bare answer scores half.
2. Code must be valid Python 3.10+. Indentation is marked when it changes meaning.
3. Time guide: A 20 min, B 30 min, C 30 min, D 25 min, E 15 min.
4. Section C snippets are all taken from code that "worked on the developer's machine". Assume
   the tests were green.

## Section A — Short answers (20 marks, 2 each)

Answer in one or two sentences.

**A1.** Why does `if items:` behave differently from `if items is not None:` for `items = []`?

**A2.** State the difference between `==` and `is`, and give one case where `is` is correct.

**A3.** Why is `def add(item, bucket=[]):` a bug even though it runs?

**A4.** What does `d.get(key, 0)` give you that `d[key]` does not?

**A5.** What is guaranteed when a `with open(...)` block exits by raising an exception?

**A6.** A `str` and a `bytes` object can hold the same characters. Why can you not compare them
directly, and what must happen first?

**A7.** What does `Counter(...).most_common(3)` return, and why is its order not fully specified
for ties?

**A8.** `sorted(rows, key=lambda r: r["score"])` is stable. Give a concrete reason that matters
when sorting a report.

**A9.** Why is `except Exception: pass` worse than letting the program fail?

**A10.** Exit code 65 and exit code 66 usually mean different things in this course's tools. State
the distinction in one line.

## Section B — Reading code (30 marks)

Write the exact output. If a line raises, write the exception type and the line that raised.

**B1 (6 marks).**

```python
name = "  Zoë Ångström "
slug = name.strip().lower().replace("ë", "e").replace("å", "a").replace(" ", "-")
print(repr(slug))
print(len(slug))
print(slug.split("-"))
```

**B2 (6 marks).**

```python
counts = {}
for word in "a b a c b a".split():
    counts[word] = counts.get(word, 0) + 1
print(sorted(counts.items(), key=lambda pair: (-pair[1], pair[0])))
print(list(counts))
```

**B3 (8 marks).**

```python
funcs = []
for i in range(3):
    funcs.append(lambda: i)
print([f() for f in funcs])

def make(n):
    return lambda: n
print([make(i)() for i in range(3)])

rows = [{"n": "b"}, {"n": "a"}]
rows.sort(key=lambda r: r["n"])
print(rows[0]["n"], rows[-1]["n"])
```

**B4 (10 marks).**

```python
import re
LINE = re.compile(r"^(?P<level>INFO|WARN)\s+(?P<msg>.+)$")

def parse(line):
    m = LINE.match(line.strip())
    return m.groupdict() if m else None

for line in ["INFO  started", "warn  lower", "WARN   spaced  message  "]:
    result = parse(line)
    print(None if result is None else (result["level"], result["msg"]))
```

## Section C — Debugging (25 marks)

Each snippet is wrong. State the bug in one sentence, give the corrected line(s), and name the
test that would have caught it.

**C1 (8 marks).**

```python
def chunks(items, size):
    out = []
    for start in range(0, len(items), size):
        out.append(items[start:start + size - 1])
    return out

assert chunks([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
```

**C2 (8 marks).**

```python
def collect(tag, seen={}):
    seen.setdefault(tag, []).append(len(seen))
    return seen
```

A test calls `collect("a")`, then `collect("b")`, then `collect("a")` in the same process and
expects the third call to return `{"a": [0, 0], "b": [1]}`. It gets something else.

**C3 (9 marks).**

```python
def worst(rows):
    rows.sort(key=lambda r: r["days_cover"])
    return rows[0]

rows = [
    {"sku": "A", "days_cover": 3.0},
    {"sku": "B", "days_cover": None},
]
print(worst(rows))
```

On the developer's machine this prints the row with `3.0`. In CI it raises `TypeError`. Explain
both behaviours in one sentence each, then fix the function.

## Section D — Writing code (15 marks)

**D1.** Write `summarise(path)` that reads a UTF-8 file of one integer per line and returns a dict:

```python
{"count": 4, "total": 10, "min": 1, "max": 4, "mean": 2.5}
```

Rules:

- blank lines are skipped, surrounding whitespace is allowed;
- a non-integer line raises `ValueError` with the message `line 3: not an integer` (1-based line
  numbers, header-free file);
- an empty file returns `{"count": 0, "total": 0, "min": None, "max": None, "mean": 0.0}`;
- `mean` is rounded to two decimal places;
- the file must be closed even if the body raises.

Marks: 5 for parsing and line numbers, 4 for the empty case, 3 for closing safely, 3 for a
signature and docstring a colleague could use.

## Section E — Judgement (10 marks)

**E1 (5 marks).** A customer's CSV opens in Excel with `ï»¿email` as the first header instead of
`email`, and every row ends with a stray `\r`. Name the two causes and the two one-line fixes.

**E2 (5 marks).** You have written a 90-line script that a customer will run weekly, and that a
colleague will need to call from a web handler. Do you keep it a script, turn it into a package,
or both? Argue the trade-off in three sentences and name what breaks if you choose wrong.

---

**End of paper.** Total: 100 marks. Pass: 70.
