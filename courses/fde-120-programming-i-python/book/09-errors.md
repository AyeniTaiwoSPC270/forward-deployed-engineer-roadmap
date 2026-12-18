# Errors, exceptions, and failing well

> A program that crashes loudly at the boundary is easier to operate than one that returns `None` and hopes.

Exceptions are how Python reports that something could not be done. They are not a special case bolted on; they are the normal control flow for failure, and how you use them decides whether your program is debuggable.

## What an exception is

```python
try:
    value = int(text)
except ValueError:
    value = 0
```

When `int` cannot parse, it raises a `ValueError` instance. The `except` clause catches it. If nothing catches it, the exception propagates up the call stack until something does, or the program prints a traceback and exits with status 1.

The exception carries information: a message, and (in Python 3.11+) a chain of causes. That chain is what makes a traceback useful:

```python
try:
    config = json.loads(text)
except json.JSONDecodeError as exc:
    raise ValueError(f"config is not valid JSON: {path}") from exc
```

`from exc` preserves the original as `__cause__` and prints "The above exception was the direct cause…". Without it, you throw away the detail that explains the failure.

## Catch narrowly, and only what you can handle

```python
# wrong
try:
    result = process(data)
except Exception:
    pass

# right
try:
    result = process(data)
except ValueError as exc:
    log.warning("skipping row: %s", exc)
    result = None
```

A bare `except:` catches `KeyboardInterrupt` and `SystemExit` too, which means Ctrl-C stops working. `except Exception` is better but still hides programming errors like `TypeError` — bugs you want to see, not swallow.

The rule: catch the specific exception you know how to handle, and do something meaningful — log with context, return a documented fallback, or re-raise with more information. An empty `except` block is a lie that costs someone a day.

## `else` and `finally`

```python
try:
    handle = open(path)
except OSError as exc:
    raise SystemExit(f"cannot read {path}: {exc}") from exc
else:
    with handle:
        return handle.read()
finally:
    log.debug("read attempt finished")
```

- `else` runs when no exception occurred — it keeps the `try` block narrow.
- `finally` runs either way — cleanup goes here.

In practice, `with` handles most cleanup and `finally` is for things `with` cannot express (stopping a timer, releasing a lock you acquired manually).

## Raising: the message is the interface

```python
def parse_port(text: str) -> int:
    try:
        port = int(text)
    except ValueError:
        raise ValueError(f"port must be an integer, got {text!r}") from None
    if not 1 <= port <= 65535:
        raise ValueError(f"port out of range 1-65535: {port}")
    return port
```

Two details that separate professional errors from beginner ones:

1. **Include the offending value**, with `!r` so whitespace is visible. `got ' 80'` tells you about the space; `got 80` does not.
2. **Include the rule** you expected. "invalid input" is not an error message; "port out of range 1-65535: 70000" is.

Never raise `Exception("error")`. Use a built-in type (`ValueError`, `TypeError`, `KeyError`, `FileNotFoundError`, `PermissionError`) or define your own.

## Custom exceptions

```python
class ConfigError(Exception):
    """Raised when configuration is missing or invalid."""

class MissingKey(ConfigError):
    def __init__(self, key: str):
        super().__init__(f"missing configuration key: {key}")
        self.key = key
```

Custom exceptions matter when a caller needs to distinguish your failures from someone else's. One per module is usually enough; a hierarchy deeper than two levels is a sign of over-engineering.

Catch your own type at the boundary, and let it become an exit code:

```python
try:
    run(config)
except ConfigError as exc:
    print(f"error: {exc}", file=sys.stderr)
    raise SystemExit(78)          # EX_CONFIG
```

## Exit codes as part of the error design

A command-line program communicates through three channels: stdout (data), stderr (diagnosis), and the exit status (success or failure). Chapter 1's lab used 64 for usage and 66 for missing input; those are `sysexits.h` conventions and they are worth adopting:

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | general failure |
| 2 | misuse of shell builtin (avoid) |
| 64 | usage error |
| 65 | data error |
| 66 | no input |
| 73 | cannot create output |
| 78 | configuration error |

The rule that makes them useful: **nothing on stdout when you fail**. A pipeline that reads stdout must never parse half a report.

## `assert` is not validation

```python
assert isinstance(value, int)      # removed under python -O
```

`assert` is for invariants during development. It is compiled out with `-O`, so it must never guard user input or security decisions. Use `if ...: raise` for anything that must hold in production.

## The three failure strategies

Every function chooses one:

1. **Raise** — the caller cannot continue without this. Most parsing, most I/O setup.
2. **Return a documented absent value** — `None` or `[]`, when absence is normal and expected. `find_user` returning `None`.
3. **Return both data and problems** — for batch processing, where one bad row should not stop the file.

```python
def load_rows(path):
    good, bad = [], []
    ...
    return good, bad
```

Mixing strategies inside one function is the problem. A function that sometimes raises and sometimes returns `None` forces the caller to do both, and the caller will do one.

## Retries and timeouts belong in the design

Network calls fail transiently. The pattern:

```python
import time

def with_retries(fn, attempts=3, base=0.5):
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except (TimeoutError, ConnectionError) as exc:
            if attempt == attempts:
                raise
            time.sleep(base * 2 ** (attempt - 1))
```

Three rules for retries:

- **Only retry idempotent operations**, or operations with an idempotency key. Retrying a payment without one charges twice.
- **Cap the backoff** and add jitter. Synchronised retries are a self-inflicted DDoS.
- **Set timeouts everywhere.** A call with no timeout can hang forever, and a hung process is an outage.

## Reading a traceback in someone else's code

```
Traceback (most recent call last):
  File "app.py", line 88, in handle
    summary = summarise(rows)
  File "report.py", line 21, in summarise
    return total / len(rows)
ZeroDivisionError: division by zero
```

Bottom-up: the error is a division by zero in `summarise`, on an empty list. The fix is not `try/except ZeroDivisionError` in `app.py`; it is deciding what an empty summary means and handling it where the data is known to be empty. Masking it at the call site leaves the wrong concept in place.

That distinction — fix the cause, not the symptom — is the whole difference between error handling and error hiding.

:::practice "Make failures legible"
Take your `load_rows` from chapter 8 and:

1. define `class RowError(ValueError)` that carries the line number;
2. raise it with a message containing the line number and the offending value;
3. at the CLI boundary, catch it and print `error: line 12: amount is not a number: 'n/a'` to stderr, then exit 65;
4. run it on the messy fixture and paste the exact output.

Then answer: why is `from None` correct here, and when would `from exc` be correct instead?
:::

## What good looks like

Good code raises early with a specific message, catches narrowly, and converts exceptions to exit codes at the edge. It has timeouts on every network call, retries only what is safe to retry, and never swallows an error to keep going.

The habit to build: every `except` block should answer "what do I do about it?" If the answer is "nothing", the block should not exist.

:::resources
WATCH | Errors, exceptions, and failing well — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+errors+exceptions+failing | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
