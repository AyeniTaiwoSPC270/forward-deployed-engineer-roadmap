# Fail loudly, and mean it

> A traceback is not an error. A traceback is a message from your program telling you exactly where its understanding of the world broke. The skill is making that message useful.

## Exceptions are control flow, not accidents

When data is wrong, a function should stop. The only question is whether it stops with a
message a human can act on, or with one that sends them to the wrong file.

```python
class DataError(Exception):
    """Bad input: the file or row cannot be trusted."""

class RowError(DataError):
    def __init__(self, line: int, reason: str):
        super().__init__(f"line {line}: {reason}")
        self.line = line
```

Now `raise RowError(41, "amount is not a number: 'twelve'")` produces
`line 41: amount is not a number: 'twelve'`. The person running it at 2 a.m. does not need
to know your architecture. They need the line number and the offending value.

## Three kinds of failure, three different reactions

| Kind | Example | Correct reaction |
|---|---|---|
| **The data is wrong** | `amount` is `"N/A"` | Skip, count, report. Do not crash a 40,000-row run on row 12. |
| **The input is unusable** | the file does not exist | Stop immediately. Nothing downstream can be trusted. |
| **Your assumption is wrong** | a key you required is absent | Stop, and fix your code — not the data. |

The distinction is the whole of `A3`. A log analyser that dies on one malformed line is
useless; one that reports "skipped 7 lines that did not match, first at line 903:
`GET /health`" is a tool.

:::box warning "The bare except"
`except:` and `except Exception: pass` are the same bug wearing different clothes: they
swallow the evidence. Catch the specific exception you expect, at the layer that can
actually do something about it, and let everything else surface.
:::

## Idiomatic handling

```python
try:
    amount = float(row["amount"].replace(",", ""))
except (KeyError, ValueError) as exc:
    skipped.append((line_no, str(exc)))
    continue
```

Three details: the exception tuple names only what you expect; `continue` is the policy
decision, visible in one word; and the reason is kept for the report rather than printed
into the middle of your output.

`try/except/else/finally` exists and `else` is underused — put the success-only work in
`else` so the `try` block stays one line and nothing is accidentally caught:

```python
try:
    handle = open(path, encoding="utf-8")
except OSError as exc:
    raise DataError(f"cannot read {path}: {exc}") from exc
else:
    with handle:
        return handle.read()
```

`raise ... from exc` keeps the original traceback attached. Losing it is how you turn a
five-minute diagnosis into an hour.

## Modules: the same three rules as functions

```text
datapeek/
  __init__.py
  cli.py        # argument parsing and printing only
  profile.py    # pure functions: rows in, facts out
  io.py         # reading and writing files only
```

`cli.py` never parses a date. `profile.py` never prints. `io.py` never decides what is
valid. Once the boundaries are that sharp, you can test `profile.py` without a file, and
you can replace the file reader when the customer's export changes format.

Package imports work because of `__init__.py` and because you run from the project root —
one more reason not to hardcode relative paths from the working directory.

## `argparse`: the front door

```python
import argparse

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="datapeek", description="Profile a CSV file.")
    p.add_argument("path", help="path to the CSV")
    p.add_argument("--limit", type=int, default=None, help="profile only the first N rows")
    p.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    p.add_argument("-v", "--verbose", action="count", default=0, help="repeat for more detail")
    return p
```

You get `--help`, `--version`, type conversion, default values and error messages for
free. `type=int` means `"abc"` is rejected before your code sees it. `action="count"` gives
you `-v`, `-vv` without extra flags.

Make `main()` tiny and return an exit code:

```python
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        profile = profile_file(Path(args.path), limit=args.limit)
    except DataError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(render(profile, as_json=args.json))
    return 0
```

Errors go to **stderr**, results to **stdout**. That one line is what makes your tool
usable in a pipeline: a shell can redirect the answer and still show the complaint.

:::practice "Make it fail on purpose"
1. Add a custom exception to your `A2` cleaner and raise it when the header row is
   missing a required column.
2. Run it against a file with the wrong header. Confirm the message names the column and
   the exit code is non-zero (`echo $?`).
3. Delete the `except` clause, run again, and read the traceback from the bottom up.
   Write down the line where your assumption broke.
:::

## The habit that transfers

Every deployment eventually produces an error message that a stranger reads at an
unhelpful hour. The engineer who wrote `line 41: amount is not a number: 'twelve'` saves
their customer an hour and their own reputation a small amount of damage. The one who
wrote `except: pass` is why the file was empty and nobody noticed for a week.
