# Decorators, generators, and context managers

> Three language features do most of the work in real Python code, and none of them is in a beginner tutorial. They are not tricks. Each one solves a problem you have already met, and each has a rule that keeps it readable.

## Functions are values

Everything here follows from one fact: in Python, a function is an object like any other. You can assign it, store it in a list, pass it to another function, and return it.

```python
def shout(text):
    return text.upper() + "!"

f = shout              # no parentheses: the function itself
print(f("hello"))      # HELLO!
print(shout.__name__)  # shout
```

That is why `sorted(rows, key=lambda r: r["amount"])` works: `key` is a function, and `sorted` calls it. Once this is obvious, decorators stop being syntax and become consequence.

## A decorator is a function that wraps a function

A decorator takes a function, returns a new function that usually calls the original, and the `@` syntax is shorthand for reassignment.

```python
import functools, time

def timed(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            print(f"{fn.__name__} took {time.perf_counter() - start:.3f}s")
    return wrapper

@timed
def load(path):
    ...
```

`@timed` is exactly `load = timed(load)`. Four rules keep this from becoming a mess.

**Always use `functools.wraps`.** Without it, the wrapped function loses its name and docstring, and every traceback says `wrapper`, which makes debugging miserable.

**Always forward `*args, **kwargs`.** A decorator that only accepts one argument breaks on the second caller.

**Put the `finally` around the call** so the timing or cleanup happens even when the function raises. A decorator that logs success but not failure is lying about production.

**Keep decorators small.** A decorator that validates, retries, caches, times and logs is five behaviours in one unreadable line. Stack five small decorators instead; the order is then visible.

Decorators that take arguments need one more layer:

```python
def retry(times=3, exceptions=(Exception,)):
    def decorate(fn):
        @functools.wraps(fn)
        def wrapper(*a, **kw):
            for attempt in range(times):
                try:
                    return fn(*a, **kw)
                except exceptions:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorate

@retry(times=3, exceptions=(TimeoutError,))
def fetch(url): ...
```

The mental model: `retry(3)` returns a decorator; the decorator takes the function and returns the wrapper. Three layers, one purpose each. If you cannot say which layer you are in, simplify.

Where you will meet decorators in real code: web frameworks (`@app.get("/users")`), test frameworks (`@pytest.fixture`), caching (`@functools.lru_cache`), authentication (`@login_required`), and task queues (`@task`). You will write few, and read many, which is the right ratio.

## Generators: producing values lazily

A function with `yield` returns a generator: an object that produces values one at a time, pausing between them.

```python
def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
        for row in csv.reader(f):
            yield dict(zip(header, row))

for row in read_rows("huge.csv"):
    if row["status"] == "error":
        print(row)
```

The file is never fully loaded. Memory stays flat whether the file has a thousand rows or ten million. That is the entire argument for generators, and it is decisive in data work, which is most of what an FDE does.

Three properties to know.

**They are single-use.** Iterating a generator twice yields nothing the second time, silently. If you need two passes, either materialise it with `list(...)` (and accept the memory) or call the function twice.

**They are lazy.** Nothing runs until someone asks for a value. A generator that opens a file does not open it until the first `next()`, and if you never iterate, the file is never opened. This surprises people when they put the generator inside a `try` and the exception appears somewhere else.

**They compose.** Generator expressions and pipelines stay lazy end to end:

```python
errors = (r for r in read_rows(path) if r["status"] == "error")
amounts = (float(r["amount"]) for r in errors)
total = sum(amounts)
```

No intermediate lists, one pass, constant memory. When a job that used to crash with `MemoryError` needs fixing, this is usually the change.

`yield from` delegates to another iterable, which is how you flatten nested structures without a manual loop. And `send()` lets a generator receive values, which is the machinery under `async`/`await`; you do not need to use it directly, but recognising `yield` inside `async` machinery explains a lot of error messages.

## Context managers: guaranteed cleanup

A context manager is the `with` statement's contract: run setup, give me the thing, and **run cleanup no matter what happens inside**.

```python
with open("data.csv", encoding="utf-8") as f:
    rows = f.read().splitlines()
```

If `read()` raises, the file still closes. That guarantee is why you should never write `f = open(...)` without a `with` in application code, and why the same pattern appears for locks, database transactions, temporary directories and HTTP sessions.

Writing one is two shapes. The class shape implements `__enter__` and `__exit__`; the generator shape is shorter and covers most needs:

```python
from contextlib import contextmanager

@contextmanager
def transaction(conn):
    conn.execute("BEGIN")
    try:
        yield conn
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
```

Two details that matter. The cleanup must run on **every** path, including exceptions, which is what the `try/finally` (or `except` + `raise`) gives you. And if `__exit__` returns `True`, it **swallows** the exception — almost never what you want. Returning `None` propagates it.

`contextlib` gives you the common ones for free: `suppress` to ignore a specific exception deliberately, `closing` for objects with `close()`, `ExitStack` to manage a dynamic list of contexts, and `nullcontext` for a no-op where a context is optional. `suppress` used sparingly is honest; used broadly it is the silent `except` from chapter 9 wearing a nicer hat.

## How the three fit together

A file-processing pipeline in real code uses all three at once:

```python
@timed
def process(path):
    with transaction(conn):
        for row in read_rows(path):          # generator: constant memory
            upsert(row)
```

The decorator handles observability, the context manager handles atomicity, the generator handles volume. None of them is clever; each removes a class of bug you would otherwise handle by hand, badly, in every function.

The failure mode to avoid is using them to be impressive. A decorator that rewrites the function's signature, a generator that is really a state machine, a context manager whose `__exit__` does half the work — all of these are harder to debug than the explicit version. The test is simple: can a reader who knows Python but not your code follow it in one pass? If not, write it plainly.

:::practice "Replace three hand-written patterns"
1. Write a `@timed` decorator with `functools.wraps`. Apply it to two functions with different signatures and confirm both work.
2. Write `read_rows` as a generator. Process a 100 MB CSV and watch memory in Task Manager or `top`. Compare with `readlines()`.
3. Iterate the same generator twice. Observe the silent empty second pass, then fix it deliberately.
4. Write a `transaction` context manager with `@contextmanager`; force an exception inside and confirm the rollback ran.
5. Write a decorator with an argument, `@retry(times=3)`, and count the attempts in a log.
6. Find one place in your own code where an `open()` is not in a `with`. Fix it and explain what could have leaked.
:::

:::resources
WATCH | Decorators, generators, and context managers — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+decorators+generators+context+managers | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can write a decorator with `functools.wraps` from memory.
- I reach for a generator whenever the data does not fit in memory.
- Every resource I open is inside a `with`, and my cleanup runs on failure.
:::
