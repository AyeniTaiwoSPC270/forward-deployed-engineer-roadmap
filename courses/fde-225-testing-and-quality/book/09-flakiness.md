# Flakiness and the reproducible bug

> A flaky test is a test that has not told you which of its two possible answers it believes.

Flakiness is the most corrosive defect a suite can have, because its cost is not the failure — it is the habit. Once people learn that red sometimes means nothing, they stop reading failures, and the suite becomes a green light that occasionally blinks. Everything in this book depends on red meaning something.

## The taxonomy

Almost every flake is one of seven things. Learn the list and diagnosis becomes a checklist rather than a hunt.

**1. Time.** The test reads the real clock. It passes at 10:00 and fails at 23:59, or passes in UTC and fails in UTC+2. Includes timeouts sized to a fast laptop.

**2. Order and shared state.** A previous test left a row, a file, an environment variable, or a singleton mutated. Passes alone, fails in the suite.

**3. Concurrency.** Two threads or two test workers touch the same resource. Often a port, a temp filename, or a database row.

**4. Async and waiting.** The test asserts before an event has been delivered. `sleep(0.5)` is a guess; the fix is to wait for a condition, not a duration.

**5. Network and external services.** A real HTTP call to a third party, a DNS lookup, a package index. Slow, rate-limited, occasionally down.

**6. Randomness.** Unseeded `random`, `uuid4` used as a key, hash iteration order, `set` ordering.

**7. Resource limits.** File descriptors, memory, disk. Shows up on CI's smaller runner and never locally.

:::box note "The eighth, dishonourable mention"

**Nondeterministic assertions on unstable collections.** `assert list(set(...)) == [...]` depends on hash order, which is stable within a process and random across processes (`PYTHONHASHSEED`). It will pass locally forever and fail on CI once a month. Sort before asserting.

:::

## Diagnose by reproduction, not by re-run

The instinct is to hit "re-run failed jobs". That converts a reproducible defect into a rumour. The professional response is to make it reproducible on purpose.

**Run it repeatedly.** `pytest --count=100` (pytest-repeat) turns a 1-in-50 flake into a certainty within a minute.

**Run it in isolation and in company.** Alone, then with the file, then with the suite. If it only fails with the suite, it is shared state or order.

**Randomise order.** `pytest-randomly` prints the seed it used; re-run with `-p randomly --randomly-seed=<seed>` to replay the exact order.

**Bisect the suite.** `pytest --lf` gives the last failure; then run file by file until the contaminating test is found. The contaminator is usually the test that does not clean up, not the test that fails.

**Instrument the failure, not the pass.** When it fails, print the clock, the ids, the row count, the port. A flake you can describe precisely is already half fixed.

## The five whys of a flake

An example, from a real class of bug:

1. *Why did the test fail?* `assert order.status == "paid"` got `"pending"`.
2. *Why was it pending?* The webhook handler had not run yet.
3. *Why not?* The test slept 200 ms, and the handler took 260 ms under CI load.
4. *Why a sleep?* Because there was no way to know when the handler finished.
5. *Why not?* The handler runs in a background thread with no completion signal.

The fix is at level five: make the handler's completion observable — a queue that the test can await, or a synchronous mode for tests — not at level three (`sleep(2)`).

:::pullquote

Retrying a flaky test is not a fix. It is a decision to keep paying for the same bug, in smaller instalments, forever.

:::

## Quarantine, honestly

Sometimes a flake cannot be fixed today. The honest move is quarantine, with terms:

- Mark it `@pytest.mark.xfail(strict=True, reason="FDE-412: webhook race")`. `strict=True` means it fails loudly if it starts passing, so it cannot be forgotten.
- File the ticket, assign an owner, and set a date.
- Remove it from the gating set so it does not block others — but keep it running, with its result reported.
- Review the quarantine list every sprint. Anything older than a month gets fixed or deleted.

What you must not do is delete the test and call it cleanup, or add a blanket retry plugin that hides all flakes equally. Retries are acceptable for a known-slow external boundary, with a cap of one, and only when the retry is logged and counted.

## Measuring flake rate

The number to track is **flaky test rate**: tests that failed and then passed on retry, divided by tests that ran. Teams that measure it typically find 1–5%; above that, the suite is not trustworthy. Track it weekly, list the top ten offenders by name, and fix them in order. A flake that fails one run in a hundred still costs every developer a re-run once a fortnight and, more importantly, trains them to ignore red.

:::practice "Hunt one flake"

Take a suite you own and run it fifty times with `pytest --count=50 -x`. If nothing fails, introduce a deliberate flake — a `time.sleep(0.01)` before an assertion that depends on a thread — and practise diagnosing it with the list above. Knowing the diagnosis procedure before you need it at 5 p.m. on a Friday is the point.

:::

:::checklist
- Is any test reading the real clock, an unseeded random value, or the network?
- Does the suite pass when run in a random order and when each file runs alone?
- Are retries logged and counted, rather than silently swallowed?
- Does every quarantined test have an owner, a ticket, and a review date?
:::

:::resources
WATCH | "Flaky tests: causes and cures" — a conference talk with real postmortems | https://www.youtube.com/results?search_query=flaky+tests+causes+and+cures+talk | 40 minutes; the taxonomy will look familiar
READ | pytest-randomly | https://pytest-randomly.readthedocs.io/ | seed replay is the key feature
READ | Google Testing Blog, "Flaky Tests at Google" | https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html | the scale of the problem, and the policies
:::
