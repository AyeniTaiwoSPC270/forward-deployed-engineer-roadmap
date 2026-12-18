# Lab 1 — Traceback triage

**Time:** 3 hours · **Weight:** 12% of the lab mark · **Due:** Saturday of week 7

## Goal

Six small functions ship broken. Each one raises an exception on input a reasonable colleague
would type. Your job is to read the traceback, find the cause, and repair the function — without
changing what it is supposed to do.

This is the most common task in your first year of work: the code exists, the tests fail, and
nobody knows why. Reading a traceback properly is the skill.

## Starting point

```bash
cp starter/repair.py submission/repair.py
python -m pytest tests/ -q
```

`starter/repair.py` is deliberately broken. Read it before you change anything. Fix it in
`submission/repair.py` — the grader only looks there.

## Required interface

`submission/repair.py` must define these six functions, unchanged in name, argument order and
signature. Behaviour is specified exactly; do not "improve" the contract.

```python
def parse_quantity(text: str) -> int
def mean(values: list[float]) -> float
def append_tag(tags: list[str], tag: str) -> list[str]
def count_words(text: str) -> dict[str, int]
def setting(config: dict, key: str, default=None)
def safe_divide(total: float, count: int) -> float
```

### `parse_quantity(text)`

Accepts text like `" 12 "`, `"12"`, `"1_000"`, `"-4"`. Strips whitespace and underscores before
converting.

- Returns the integer.
- Raises `ValueError` with a message containing the offending value in `repr` form when the text
  is not an integer: `"7.5"`, `"twelve"`, `""`.
- Never raises `TypeError`: passing `None` must raise `ValueError` mentioning `None`.

### `mean(values)`

- Returns the arithmetic mean as a `float`.
- An empty list returns `0.0` — do **not** raise `ZeroDivisionError`.
- A single value returns that value as a float.
- Accepts tuples and generators? No: list or tuple only. Do not mutate the input.

### `append_tag(tags, tag)`

- Returns a **new** list with `tag` appended, leaving `tags` untouched.
- Calling it twice with the same `tags` must not accumulate the tag in a default argument.
- Passing `tags=None` is allowed and yields `[tag]`.
- Must not mutate `tags` in place.

### `count_words(text)`

- Lowercases, splits on any whitespace, and strips punctuation `.,!?;:"'()` from both ends of
  every token.
- Skips empty tokens produced by stripping.
- Returns a `dict[str, int]` with insertion order following first appearance.
- `count_words("")` and `count_words("   ")` return `{}`.
- Hyphenated words stay one token: `"forward-deployed"` counts once.

### `setting(config, key, default=None)`

- Returns `config[key]` when present.
- Returns `default` when the key is absent — including when the value is `None`, `0`, `""` or
  `False` (present keys are returned as-is; falsy is not missing).
- Supports a dotted path: `setting({"a": {"b": 3}}, "a.b")` returns `3`.
- A missing intermediate key returns `default` rather than raising `KeyError` or `TypeError`.
- A path that lands on a non-dict returns `default`.

### `safe_divide(total, count)`

- Returns `total / count` as a float.
- `count == 0` returns `0.0` rather than raising.
- Accepts `count` of any numeric type, including `0.0`.
- The result is rounded to 6 decimal places.

## The broken starters, and what each teaches

| Function | Symptom you will see | The lesson |
|---|---|---|
| `parse_quantity` | `AttributeError: 'NoneType' object has no attribute 'strip'` | validate before you call methods |
| `mean` | `ZeroDivisionError` on `[]` | empty is not an error, it is a case |
| `append_tag` | tags accumulate across calls | never use a mutable default argument |
| `count_words` | `"the."` and `"the"` counted separately | normalise before you count |
| `setting` | `KeyError` on a nested miss | `.get` chains still explode on non-dicts |
| `safe_divide` | `ZeroDivisionError`, and `0.1 + 0.2` output | guard the denominator, round the display |

## Example

```python
>>> parse_quantity(" 1_000 ")
1000
>>> mean([])
0.0
>>> append_tag(["a"], "b")
['a', 'b']
>>> count_words("The cat, the hat!")
{'the': 2, 'cat': 1, 'hat': 1}
>>> setting({"a": {"b": 3}}, "a.b")
3
>>> setting({"a": {"b": 3}}, "a.c", "fallback")
'fallback'
>>> safe_divide(1, 3)
0.333333
```

## Acceptance criteria

1. All six functions behave as specified, including the edge cases in the table above.
2. `parse_quantity` raises `ValueError`, never `TypeError`, and the message includes `repr` of
   the input.
3. `append_tag` does not mutate its argument and has no shared default state.
4. `count_words` preserves first-appearance order.
5. `setting` handles dotted paths and falsy values correctly.
6. No imports beyond the standard library; no `try/except: pass` that swallows everything.
7. `submission/repair.py` contains no `print` calls and no commented-out original code.

## How it is marked

| Criterion | Points |
|---|---|
| `parse_quantity` including error type and message | 20 |
| `mean` including empty and single value | 15 |
| `append_tag` purity and `None` handling | 15 |
| `count_words` normalisation and order | 25 |
| `setting` dotted paths and falsy values | 15 |
| `safe_divide` guard and rounding | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Run the failing test and read the bottom line first.** The last line names the error; the
   line above it names the file and line number where it happened. Everything above is the path
   that got you there.
2. **`None.strip()` means the argument was `None`.** Check the type before using a method, or
   convert inside `try/except (AttributeError, TypeError)`.
3. **A mutable default is created once, at definition time.** `def f(tags=[])` shares one list
   across every call. The fix is `tags=None` plus a new list inside.
4. **For `count_words`, build the cleaned token first**, then decide whether to count it. Two
   loops is fine and clearer than one clever comprehension.
5. **For dotted paths, walk the path one segment at a time** and check `isinstance(current, dict)`
   at each step. `dict.get` on a non-dict is the bug you are avoiding.
6. **Falsy is not missing.** Use `if key in config`, not `config.get(key) or default`.

## The professional detail

Every one of those six bugs appears in real code review constantly: unchecked `None`, unguarded
division, mutable defaults, inconsistent normalisation, truthiness mistaken for presence, and
floats printed raw. Recognising the *shape* of the traceback is faster than debugging from the
symptom, and a reviewer will notice that your fix is two lines rather than a rewrite.
