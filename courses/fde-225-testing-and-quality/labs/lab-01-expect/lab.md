# Lab 1 — Assertions that explain

**5 hours · 23 hidden tests · pass 70**

## Goal

Build `expect.py`, the assertion layer this course keeps recommending: the failure output names the path that diverged, the expected value, and the actual value — with no extra prints. Then use it on your own code.

## Required interface

A module, imported by the hidden tests (`sys.path` already includes `submission/`).

```python
class ExpectationError(AssertionError):
    path: str

def equal(actual, expected, path="value") -> None
def raises(exc_type, fn, match=None) -> BaseException
def contains(haystack, needle, path="value") -> None
```

### `equal`

Compares recursively. On mismatch raises `ExpectationError` whose:

- `.path` is the *deepest* path that differs, using `.key` for mapping keys and `[i]` for sequence indices, prefixed by the caller's `path` (e.g. `order.items[1].qty`);
- `str(err)` contains the path, the expected value and the actual value, each via `repr`, in that order, one per line, in the form:

```
order.items[1].qty
  expected: 2
  actual:   3
```

Rules:

- Different types are never equal; `1 == True` is False here (`bool` is not an `int` for this function).
- A length difference is reported at the container path, with the two lengths.
- Missing keys are reported at the key path (`order.currency`), with `expected: 'USD'` and `actual: <missing>`.
- Stops at the first difference (depth-first, keys in sorted order; list indices ascending).
- `equal(x, x)` passes for any `x`, including `None`, `0`, `""`, `[]`, `{}`.

### `raises`

Calls `fn()`. If it raises an instance of `exc_type`, returns the exception. Otherwise raises `ExpectationError` with a message that says either that nothing was raised, or what type was raised instead. When `match` is given, the string form of the exception must contain it as a substring; otherwise raise `ExpectationError` mentioning both the pattern and the actual message.

### `contains`

For strings and sequences, checks membership. For mappings, checks the key exists. On failure, `ExpectationError` with the `path` and a repr of the container.

## Constraints

- Standard library only. `pytest` is not imported by `expect.py`.
- No printing; the failure is the exception.
- The hidden tests call your functions directly. Signature names must match exactly.

## What the hidden tests check

- Nested list and dict differences report the deepest path, not the container.
- Key order does not affect which difference is found first.
- `bool` versus `int` is a difference, in both directions.
- Length mismatch reports the container path.
- A missing key says `<missing>` rather than `None`.
- `raises` distinguishes "did not raise" from "raised the wrong type", and honours `match`.
- `contains` works for `str`, `list`, and `dict`, and fails with the path on a miss.
- Passing cases raise nothing at all.

## Approach

Write `_diff(actual, expected, path)` returning either `None` or a small record `(path, expected, actual)`. Recursion is four cases: types differ, mappings, sequences, everything else. Build the message in one place so `.path` and `str(err)` cannot disagree.

Then run it against your own test suite from FDE-210: replace three `assert a == b` lines with `equal(a, b, "response.body")` and break the code to read the output.

:::terminal
$ python -m pytest tests/ -q
$ python -c "import expect; expect.equal({'a': [1, 2]}, {'a': [1, 3]}, 'payload')"
:::
