# FDE-110 · Answer Key

> Award the point only if you would defend the answer out loud. Log in the dashboard.

---

## `Q1` (10 × 1)

1. `"34"` (concatenation) and `7` (arithmetic).
2. Lists are mutable; tuples are immutable and hashable — use a tuple for a fixed record (e.g. a coordinate) and a list for a growing collection.
3. `[1, 2, 3, 4]`.
4. `b = a` binds the same object; both names point at one list. Copy with `b = a.copy()` or `list(a)` (shallow).
5. `True` — any non-empty string is truthy, including `"False"`.
6. `[2, 3]` and `[3, 2, 1]`.
7. When you need lookup by key in roughly constant time rather than scanning — e.g. counting, grouping, caching.
8. Mutating the list while iterating over its indices skips elements (and can raise `IndexError`). Build a new list, or iterate over a copy.
9. `is` compares identity — it is the correct test for `None` because `None` is a singleton and `==` can be overloaded.
10. `[k for k, v in d.items() if v > 10]`.

## `Q2` (10 × 1)

1. Any three with correct causes — e.g. `ValueError` (bad conversion), `KeyError` (missing dict key), `FileNotFoundError` (wrong path).
2. `except Exception` catches everything including bugs you did not anticipate; the tuple catches only what you can handle. The narrow version prevents masking real defects.
3. Always — including on exception, `return`, and `break`. Matters for closing files/connections and releasing locks.
4. `"w"` truncates or creates; `"a"` appends, creating if absent.
5. The context manager closes the file even if the body raises or returns.
6. Whether the command succeeded — 0 on success, non-zero on failure (and each code can mean something specific).
7. Parsing, validation, `--help`, type conversion, and required/optional handling — for free.
8. It hides every error including the one you needed to see, e.g. a typo'd attribute inside a loop that silently produces zero results.
9. `from e` preserves the original exception as `__cause__`, so the traceback shows the chain instead of losing it.
10. Stream line-by-line instead of `read()`; process in chunks / use a generator; or filter before loading.

---

## `E1` (10)

### Part A (6, 2 per bug)
1. **Line 3:** `open` without `with` — the file is never closed. Fix: `with open(path) as f:`.
2. **Line 5:** `if value > 0` missing the colon — `SyntaxError`.
3. **Line 4:** `int(line)` raises `ValueError` on blank lines or a header. Fix: `line.strip()` and skip empties, or wrap in `try`.
Also acceptable: `readlines()` loads the whole file (use `for line in f`).

### Part B (2)
```
[1]
[1, 2]
[3]
```
1 pt for the first two lines, 1 pt for the third. The reason: the default argument is created once, at definition time — a classic mutable-default bug.

### Part C (2)
```python
import re
def count_words(text):
    words = re.findall(r"[a-z']+", text.lower())
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return counts
```
2 = correct on punctuation, case and empty input · 1 = works but crashes on empty string or misses punctuation stripping.

**Total 10.** Below 7 → redo the week's lab before `A3`.
