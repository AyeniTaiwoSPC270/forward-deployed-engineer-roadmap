# Functions, arguments, and the call stack

> A function is a promise: give me these values, and I will give you that result. Most bad code is a broken promise.

Functions are how a program gets a vocabulary. Instead of "loop over the rows and add the numbers", you say `total(rows)`, and the reader can hold one idea at a time. This chapter is about writing functions that are honest — about what they take, what they return, and what they change.

## Definition, parameters, arguments

```python
def mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)
```

- `def` names the function; the name should be a verb or a question (`mean`, `load_rows`, `is_valid`).
- `values` is a **parameter**; `[3.0, 4.0]` in `mean([3.0, 4.0])` is an **argument**.
- The annotation `list[float]` and `-> float | None` are hints, not enforcement. They document and they enable tooling; Python will not stop you passing a string.

Returning `None` for an empty list is a decision, not a default. The alternative — raising — is also defensible. What is not defensible is returning `0` and letting the caller divide by it later.

## Return one thing, and make it obvious

A function should return one value. That value can be a tuple when the pieces belong together:

```python
def split_evenly(total: int, parts: int) -> tuple[int, int]:
    return divmod(total, parts)      # (quotient, remainder)
```

Two rules keep this honest:

1. **Always return the same type on every path.** A function that returns a dict sometimes and `None` other times forces every caller to remember. If absence is normal, document it and use `T | None`.
2. **Do not return a status code and a value.** Return the value or raise. `return None, "not found"` is how you get callers that ignore the second element.

```python
# good
def find_user(users, email):
    for user in users:
        if user.email == email:
            return user
    return None
```

## Scope, and the global that bites

Names defined inside a function are local. Reading a global is allowed; assigning one requires `global`, which is almost always a design smell.

```python
count = 0

def bump():
    global count       # avoid
    count += 1

def bump(count):       # better
    return count + 1
```

The second version is testable: call it, check the result, no hidden state. A function that mutates a module-level variable is a function you cannot run twice and compare.

`nonlocal` is the same problem one level down, inside closures. If you find yourself needing it, you probably wanted a class or a small object.

## Arguments: the four forms

```python
def fetch(url, *, timeout=10, retries=3):
    ...

fetch("https://example.com", timeout=5)
```

- **positional** — `url` must be given, positionally or by name.
- **keyword-only** — everything after `*` can only be passed by name. Use this when a bare `True` at the call site would be ambiguous: `fetch(url, retries=3)` reads; `fetch(url, 10, 3)` does not.
- **defaults** — evaluated once, at definition. Never use a mutable default.
- **`*args` / `**kwargs`** — accept arbitrary extra arguments; useful in decorators and wrappers, a liability in ordinary code because it hides the interface.

```python
def wrapper(*args, **kwargs):
    return original(*args, **kwargs)
```

A function whose signature is `def process(*args, **kwargs)` tells the caller nothing and cannot be checked. If you need it, you are writing a wrapper — say so in the name.

Python passes **references by value**: the name inside the function is a new label for the same object. So mutating a list argument is visible to the caller, but rebinding the name is not:

```python
def add_one(items):
    items.append(1)        # caller sees this

def replace(items):
    items = [1]            # caller does not
```

That asymmetry is the source of most "why didn't my function change anything?" questions. Decide per function whether it mutates, and say so in the name: `sort_in_place` vs `sorted_copy`.

## The call stack

When you call a function, Python pushes a frame: the arguments, the locals, and where to return. When the function raises, the traceback is that stack, printed.

```python
def a():
    return b()

def b():
    return 1 / 0

a()
```

```
Traceback (most recent call last):
  File "x.py", line 8, in <module>
    a()
  File "x.py", line 2, in a
    return b()
  File "x.py", line 5, in b
    return 1 / 0
ZeroDivisionError: division by zero
```

Read it bottom-up: the error happened in `b`, called from `a`, called from the module. The frames you did not write are still your problem — which is why the *first* frame in your own code is usually where to look.

Python's default recursion limit is 1000. Deep recursion raises `RecursionError`; that is a design signal, not something to raise. Algorithms that recurse naturally are in FDE-130; for now, prefer loops.

## Pure and impure

A **pure** function's result depends only on its arguments, and it changes nothing outside itself. `mean(values)` is pure. `save_report(path)` is not.

Pure functions are easy to test, easy to cache, and safe to reorder. Most of a well-designed program is pure, with a thin shell that does the I/O. The pattern is worth naming because it decides where bugs live:

```
read input  →  transform (pure)  →  write output
```

If the middle is pure, you can test it with literal data and no files, no network, no clock. Every lab in this course is built that way, and the test suites are the proof.

## Small functions, and the rule of three

A function should do one thing at one level of abstraction. The practical test: can you describe it in one sentence without "and"?

```python
# one sentence
def total_by_service(rows: list[dict]) -> dict[str, float]:
    return sum_by(rows, key="service", value="ms")

# "it loads the file and cleans it and groups it and prints it"
def process(path):
    ...
```

The rule of three: the first time you write something, write it inline; the second time, copy it; the third time, extract a function. Extracting after two uses often produces a function with the wrong shape; after three, the shape is visible.

## Docstrings that earn their place

```python
def retry(fn, attempts: int = 3, backoff: float = 0.5):
    """Call fn, retrying on exception with exponential backoff.

    Raises the last exception if every attempt fails.
    """
```

A docstring should say what the caller cannot infer: the contract, the side effects, the exceptions. It should not restate the signature (`"""Return the mean."""` above `def mean` is noise). If a function needs three paragraphs, it needs splitting.

## Recursion, briefly

```python
def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("negative")
    return 1 if n == 0 else n * factorial(n - 1)
```

Every recursive function needs a base case that returns without recursing, and a recursive case that moves toward it. Forget either and you get `RecursionError` or a wrong answer. Python does not optimise tail calls, so a recursion depth of 10,000 is a bug even if it is mathematically elegant.

:::practice "Turn a script into functions"
Take the log-summary loop from chapter 3 and split it into:

- `parse_line(line) -> dict | None` — pure, returns `None` for lines that are not log entries;
- `summarise(rows) -> dict` — pure;
- `format_summary(summary) -> str` — pure;
- `main(argv) -> int` — the only function that touches `sys.argv`, files and printing.

Then write three assertions for `parse_line` that you can check in the REPL. Notice that the impure part is now four lines long and the pure part is testable without a file. That split is the whole of this chapter.
:::

## What good looks like

Good functions are short, named for what they return, typed at the boundary, and honest about mutation. They take few arguments (more than four is a data structure in disguise), return one type, and raise rather than returning sentinel values.

The measure of a good function is not elegance. It is whether the next person can change one thing without reading everything.

:::resources
WATCH | Functions, arguments, and the call stack — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+functions+arguments+call+stack | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
