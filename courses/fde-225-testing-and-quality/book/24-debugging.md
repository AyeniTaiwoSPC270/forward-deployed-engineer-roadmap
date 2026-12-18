# From red test to root cause

> A failing test is the cheapest bug you will ever get. Its value depends entirely on what you do in the next ten minutes — and "add a sleep until it passes" destroys all of it.

## Read the failure properly

Three questions before touching code.

**What exactly failed?** The assertion, the line, the expected and actual values. Read the message, not just the test name.

**Did it fail for the reason the test intended?** A test named `rejects_expired_token` that fails on a `KeyError` is not testing expiry. The failure you got is often not the failure you wrote.

**Is it the test or the code?** A recent change to the fixture, the clock, or the seed can make a correct test fail. Check the test's assumptions before the product's.

The most common waste in debugging is fixing the wrong thing because the first error message was read too quickly.

## Reproduce, then shrink

A failure you cannot reproduce is a failure you cannot fix. Two steps.

**Reproduce deterministically.** Same seed, same clock, same data, same command. If it only fails in CI, get the CI artefact: the seed, the log, the container image, the environment variables.

**Shrink the input.** Remove everything not needed to trigger the failure. A 4,000-line fixture becomes eleven lines. The shrinking is not a chore before the real work; it usually *is* the work, because the minimal case names the cause.

```python
def bisect_input(items, pred):
    lo, hi = 0, len(items)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pred(items[:mid]):
            hi = mid
        else:
            lo = mid
    return items[:hi]
```

## Bisect the change, not the input

When something worked last week and does not now, the cause is in the difference. `git bisect` finds it in log(n) builds.

```bash
git bisect start
git bisect bad HEAD
git bisect good v1.4.0
git bisect run pytest tests/test_orders.py::test_total -x
```

The command must exit non-zero on failure; `pytest` does. With 500 commits, that is nine builds instead of 500.

The same idea applies below the commit level: comment out half the change, then half of the remainder. Binary search beats staring.

## Differential debugging

Compare a working case with a failing one, and list every difference. Then eliminate them one at a time, starting with the least obvious.

The list is usually short: a different header, a different timezone, a record that exists in one database and not the other, a colon instead of an equals sign in a config. The cause is almost always a difference you dismissed as irrelevant.

This is why "it works locally" is useful information rather than an excuse: the difference between the environments is the bug's location.

## The five common causes of a failing test

In rough order of frequency:

**Shared state.** A previous test left a row, a file, or a cached value behind. Fix: isolate, do not reorder.

**Time.** The test creates data with `now()` and asserts against a computed date; it fails at midnight, at month end, or in a different timezone. Fix: inject a fixed clock.

**Ordering.** A dict or a set iterated without sorting; a database query without `ORDER BY`. Fix: sort explicitly.

**Concurrency.** A background thread or an async task not awaited. Fix: await, or join with a timeout.

**Environment.** A missing variable, a different locale, a network call that CI blocks. Fix: make the dependency explicit, or stub it.

Each of these is a bug in the test or in the design, and each has a structural fix. None is fixed by retrying.

## Debugging with tests

Write a new test that captures the bug *before* fixing it. This is not ceremony: it proves the bug is where you think it is, and it guarantees the fix is verified.

The sequence:

1. Red: a failing test that reproduces the reported behaviour, at the smallest scope that shows it.
2. Diagnose: use the failing test as a harness — add logging, inspect state, narrow the input.
3. Fix: the smallest change that makes it pass.
4. Green: run the whole suite, not just the new test.
5. Keep the test, named after the behaviour.

Step 1 is the one people skip, and skipping it is why "fixed" bugs come back.

## When the bug is not in your code

Three possibilities, in order of likelihood:

**Your assumption about the dependency is wrong.** Read its source or its docs for the version you actually have. "It should return a list" is a hypothesis.

**The data is not what you think.** Print the actual value, not a description of it. A string `"null"` versus `null` has cost more hours than any other bug.

**The environment differs.** Proxy, DNS, timezone, locale, file permissions, encoding. `LC_ALL`, `TZ` and `PYTHONIOENCODING` are worth checking early.

The discipline is the same: verify the assumption rather than reasoning from it.

## Logging as a debugging tool

Add temporary logs at the boundaries — input, output, branch taken — not in every line. Then read the sequence as a story of what the code believed.

Better: structured logs with a request ID, so a failing test's log can be isolated from concurrent output. And assertions that print their inputs on failure:

```python
assert total == expected, f"total={total} expected={expected} lines={lines}"
```

A message that includes the inputs turns a five-minute investigation into a five-second one. Write those messages for the person who will read them at 2 a.m., who is you.

## After the fix

Two artefacts and one question.

**The regression test**: does it fail without the fix? Verify that, or it is not a regression test.

**The postmortem note**: one paragraph, in the commit message or the issue. What happened, why the tests missed it, what would have caught it.

**The question**: is this a class of bug? If yes, add a lint rule, a property test, or a type. Fixing one instance of a class and leaving the class is how the same incident recurs under a different name.

:::practice "Debug one real failure"
1. Find a failing test in a project you have, or break one deliberately.
2. Read the failure and state, in one sentence, what failed and why you believe it.
3. Verify that statement with a print or a debugger, before changing anything.
4. Shrink the input to the smallest case that still fails.
5. Fix it and confirm the new test fails without the fix.
6. Write the one-paragraph note: cause, why it was missed, what would have caught it.
:::

:::resources
WATCH | From red test to root cause — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+red+test+root+cause | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I reproduce and shrink before changing code, and I verify my diagnosis rather than assuming it.
- Every bug fix lands with a test that fails without the fix.
- I ask whether the bug is a class, and fix the class where I can.
:::
