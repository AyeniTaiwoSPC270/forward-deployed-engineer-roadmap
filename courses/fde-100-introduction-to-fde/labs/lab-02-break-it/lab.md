# Lab 2 — Break it on purpose

**Time:** 4 hours · **Weight:** 30% of the lab mark · **Due:** Sunday of week 2

## Goal

Produce six specific failures, in code you wrote, so that seeing each one again takes you
seconds rather than an afternoon. Every experienced engineer carries a mental index of error
messages; this lab builds yours deliberately.

## The task

Write `submission/errors.py` with six functions, each of which fails in a particular way when
called. The failures must be real: the tests call your functions and expect the exception to
be raised.

| Function | Must raise | Notes |
|---|---|---|
| `missing_name()` | `NameError` | Use a variable you never defined |
| `bad_types()` | `TypeError` | Add a string to an integer |
| `missing_key()` | `KeyError` | Read a key that is not in a dictionary |
| `missing_file()` | `FileNotFoundError` | Open a path that does not exist |
| `divide_by_zero()` | `ZeroDivisionError` | Divide by zero |
| `wrong_answer()` | *(nothing — returns a wrong value)* | Takes two numbers, returns their difference instead of their sum |

Each function returns the exception rather than handling it — do not catch anything.

Then write `submission/errors.md`: for each of the six, the exact message your machine
produced, the line the traceback pointed at, and one sentence on what the message tells you
that a bare "it failed" does not. Paste the traceback in a code block.

Finally, answer this in `submission/errors.md`, after the six sections:

> Which of these six would a test catch, and which would only a person notice? Answer for each.

That question is the point of the lab. A `TypeError` is caught by any test that runs the
function; `wrong_answer()` passes every test that does not assert the right value, and it
would ship.

## Acceptance criteria

1. `submission/errors.py` defines all six functions, importable, with no side effects on
   import (no printing, no crashing at import time).
2. Each of the first five raises the specified exception when called.
3. `wrong_answer(2, 3)` returns `-1` — wrong, deterministically.
4. `submission/errors.md` documents all six, with real tracebacks and the "what the message
   tells you" sentence.
5. The final question is answered for all six, one line each.
6. No `try`/`except` anywhere in `errors.py`.

## How it is marked

| Criterion | Points |
|---|---|
| Six functions behave as specified | 30 |
| Three real tracebacks pasted, unedited | 15 |
| Explanations name the stage (parse, runtime, logic) | 25 |
| The "test versus person" answer is correct for all six | 30 |

Pass mark 70.

## Hint ladder

1. **`NameError` at import time.** Python runs top-level code on import. Put the failing code
   *inside* the function body, not at module level.
2. **A test says "DID NOT RAISE".** Your function caught the exception, or the failing line is
   unreachable. Check for an early `return`.
3. **`wrong_answer` looks too easy.** It is. The difficulty is admitting that no error appears,
   which is why it is on the list.
4. **You cannot reproduce the traceback.** Call each function from a small script with
   `python -c "import errors; errors.missing_name()"` from inside `submission/`.

## Running the tests

```bash
python -m pytest tests/ -v
```

## Why this lab exists

Because in week three you will write code that fails, and the difference between fixing it in
two minutes and losing a day is recognising which of the three kinds of failure you are looking
at. Recognising them is a reflex, and reflexes are built by repetition, not by reading.
