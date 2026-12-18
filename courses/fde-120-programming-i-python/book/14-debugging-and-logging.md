# Debugging and logging

> Printing is a diagnostic tool. Logging is an operational contract. They are not the same thing, and confusing them is why nobody can debug production.

A bug you cannot reproduce is a bug you cannot fix, and the only defence is evidence gathered before the failure. This chapter is about gathering that evidence deliberately: in the debugger, in print statements, in the log, and in the message you send a customer.

## The method, before the tools

1. **Reproduce it.** Smallest input that shows the problem. If you cannot reproduce, you are guessing.
2. **Locate it.** Bisect: does the data arrive correctly? If yes, the bug is downstream. Print at the boundary, not everywhere.
3. **Explain it.** "It fails because ___." If you cannot fill the blank, gather more evidence.
4. **Fix the cause**, then add a test that fails without the fix.
5. **Check the neighbours.** The same bug usually exists in two more places.

Skipping step 3 is the most expensive shortcut in software. A fix without an explanation is a change that happens to work, and it will come back.

## `print` debugging, done well

`print` is not shameful; undisciplined `print` is. Three upgrades:

```python
print(f"{path=}")                 # path=PosixPath('data/sales.csv')
print(f"{len(rows)=}")            # len(rows)=142
print(f"{row!r}")                 # repr: quotes and types visible
```

The `=` form prints the expression and its value, which answers "which variable is this?" without a second line. `!r` shows strings with quotes so `' '` is visible.

Where to put them:

- at the boundary where data enters your code (after parsing, before processing);
- at the branch you think is being taken (and the one you think is not);
- at the value you are about to divide by, index with, or send.

Not: inside a loop over 10,000 items, unless you print a counter and the first three.

## The debugger

```python
breakpoint()      # drops into pdb, Python 3.7+
```

Then: `n` (next), `s` (step into), `c` (continue), `p expr` (print), `l` (list source), `q` (quit). In VS Code, click the gutter to set a breakpoint and press F5 — same idea with a UI.

Use the debugger when you need to see state at a specific moment, or when the failure depends on several variables at once. It is faster than twenty prints and does not require editing the code.

For a program that crashes, `python -m pdb script.py` starts under the debugger and stops at the exception, with the locals available. That is often the fastest path to "why is this `None`?".

## Logging: the operational contract

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger(__name__)

log.info("loaded rows=%d rejected=%d path=%s", len(rows), len(rejects), path)
```

The rules that matter:

1. **Log to stderr**, not stdout, for command-line tools. stdout is data; stderr is diagnosis. A pipeline reading stdout must not receive log lines.
2. **Use `%s`-style lazy formatting**, not f-strings, in log calls. `log.debug("row=%s", row)` skips formatting when the level is off; `log.debug(f"row={row}")` builds the string always.
3. **One line, with numbers.** `loaded rows=142 rejected=3` is parseable and greppable.
4. **Levels mean something**: DEBUG for development detail, INFO for state changes an operator cares about, WARNING for something recoverable, ERROR for something that failed a unit of work, CRITICAL for "the process cannot continue".

```python
log.info("start path=%s", path)
log.warning("rejected line=%d reason=%s", line, reason)
log.error("import failed rows=%d", done, exc_info=True)
```

`exc_info=True` inside an `except` block attaches the traceback. Without it, an error log says "failed" and nothing else, which is the least useful log line in existence.

## What to log, and what never to

Log:

- start and end of a job, with counts and duration;
- every external call's target, status and latency (not headers);
- every rejection, with the reason and the line number;
- configuration at startup, with secrets redacted.

Never log:

- passwords, tokens, API keys, session cookies;
- full request bodies that may contain personal data;
- card numbers, even partially, unless your compliance team says otherwise;
- an entire 10 MB payload to debug one field.

```python
def redact(value: str) -> str:
    return value[:2] + "***" if value else "***"
```

The test: would you be comfortable if this log line appeared in a customer support ticket? Assume it will.

## Debugging a traceback you did not write

1. Read the bottom line: exception type and message.
2. Find the first frame in **your** code — that is usually where the wrong assumption lives.
3. Look at the values in that frame (run under `pdb`, or add one print).
4. Ask which of your inputs made it fail: `None`, empty list, string instead of int, timezone, missing key.
5. Check the same failure mode in code you wrote nearby.

A stack trace through a library is a map of the library's expectations. The error is usually that you violated one, and the docs' "raises" section names it.

## Reproducing a production bug

You have a log line and no stack trace. The sequence:

1. Extract the exact input from the log (request id, parameters).
2. Replay it locally against the same code version (`git log --oneline` to confirm the version).
3. If it does not reproduce, list what differs: environment variables, time zone, data volume, concurrency, clock.
4. Reproduce with the smallest difference that matters, then fix and test.

If you cannot reproduce, add logging that would have answered the question, deploy it, and wait. That is a legitimate strategy — as long as the logging is temporary, targeted, and removed afterwards.

## Timing and profiling, briefly

```python
import time

start = time.perf_counter()
do_work()
log.info("do_work elapsed_ms=%.1f", (time.perf_counter() - start) * 1000)
```

`perf_counter` is monotonic and high-resolution; `time.time()` can jump when the clock is adjusted. For finding the slow part, `python -m cProfile -s cumtime script.py` gives a sorted list of where the time went. Do not optimise before measuring: the slow line is rarely the one you suspect.

## A worked debugging session

Symptom: a nightly job exits 1 and the log says `KeyError: 'amount'`.

1. Reproduce with the same input file: it fails on row 4021.
2. Print the row: `{' id': '7', 'region': 'EU', 'amount': '10'}`. The header has a leading space, so the key is `' amount'`, not `'amount'`.
3. Why did it work yesterday? Yesterday's file came from the new export tool; today's came from the old one. The old tool writes ` id ` with spaces around every header.
4. Fix: strip headers at the boundary, add a test with a spaced header, rerun.
5. Check neighbours: the reject report also uses `row["amount"]` and would have crashed next. Fix both.

The lesson is not "strip headers". It is that the log line with the row in it answered the question in one step, and a log line saying "failed to process row" would have taken an hour.

:::practice "Instrument a broken script"
Write a script that reads a CSV and prints the total `amount`, using `float()` without validation. Create a CSV with one empty amount. Run it and capture the traceback.

Then:
1. add logging at the boundary (rows read, rejected, path);
2. add `try/except ValueError` around the conversion, logging the line number;
3. make the script exit 65 when any row is rejected;
4. paste the final stderr output.

Finally, answer: why is the log line more useful than the traceback for the operator?
:::

## What good looks like

Good debugging is a loop of hypothesis and evidence, not a sequence of random edits. Good logging is one line per event, with numbers, to stderr, with secrets redacted, and with `exc_info=True` where an exception occurred.

The measure of a professional: when the bug happens in production at 03:00, the logs answer the first three questions without a deploy.

:::resources
WATCH | Debugging and logging — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+debugging+logging | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
