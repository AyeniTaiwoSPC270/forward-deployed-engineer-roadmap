# Debugging is a method, not a mood

> The difference between a good debugger and a stuck one is not intelligence. It is whether they form a hypothesis and design a test, or change things and hope.

## The loop

Debugging is the scientific method with worse lighting. Five steps, repeated.

1. **Reproduce.** Get a case that fails reliably, in the smallest form you can.
2. **Observe.** Collect the actual facts: the error, the inputs, the state, the timing.
3. **Hypothesise.** Write one sentence: "I think X causes Y because Z."
4. **Predict.** Say what you would see if the hypothesis is true, and what you would see if it is false.
5. **Test.** Change one thing, or add one observation, and compare with the prediction.

Then repeat. The loop fails when people skip step 4 — they test without knowing what a pass looks like, so every result is ambiguous — or when they change several things at once, so nothing is attributable.

## Reproduce first, always

A bug you cannot reproduce is a bug you cannot fix, only frighten. Before theorising, make it happen on demand.

**Shrink the input.** A 4,000-row CSV that triggers the parser bug becomes 3 rows. Binary search the rows: delete half, test. Ten minutes of bisection beats an hour of staring.

**Shrink the path.** Call the function directly instead of through the UI. Disable the cache. Use the smallest dataset. Every layer you remove is a layer that cannot be the cause.

**Make it deterministic.** Seed the randomness, freeze the clock, pin the timezone. Flaky bugs are real bugs with a hidden input, and the hidden input is usually time, ordering, or shared state.

**Capture the environment.** Version, config, data volume. "Works on my machine" is a statement about a difference, and the difference is the clue.

## Read the error properly

Most errors are solved by reading them completely, which almost nobody does.

**The last line is the failure.** `KeyError: 'amount'`, `ECONNREFUSED 127.0.0.1:5432`, `nil pointer dereference`.

**The line above is where.** File and line number, and the function. Read that line, not the whole file.

**The frames above are the path.** How did execution get here? Often the bug is two frames up: the caller passed the wrong thing.

**The first error, not the last.** In a cascade, the first exception is the cause and the rest are consequences. Scroll to the top of the log, not the bottom.

Then translate the message. `ECONNREFUSED` means nothing is listening on that port, which is a different problem from a timeout (something is listening but not answering) and a different problem from a DNS failure (`ENOTFOUND`). The distinction tells you which layer to inspect.

## Bisect everything

Binary search is the most underused debugging tool and it applies far beyond code.

**Bisect commits.** `git bisect start`, mark a good commit and a bad one, and let git find the change that introduced the bug in log₂(n) tests. A 500-commit range is nine tests. This is the correct first move for a regression, and it is almost always faster than reading diffs.

**Bisect configuration.** Halve the settings, test, repeat. The offending flag emerges.

**Bisect data.** Halve the rows or the tenants. The offending record emerges.

**Bisect the network.** `curl` from the same host, then from the same subnet, then from outside. The boundary where it starts working is the layer to investigate.

The pattern: whenever the search space is ordered or partitionable, halve it. Guessing is linear and biased; bisection is logarithmic and honest.

## Observations beat reasoning

A hypothesis is only as good as the observation that tests it. Three cheap observations solve most production bugs.

**Add one log line with the values, not a paragraph.** `log.info("order=%s total=%r items=%d", id, total, len(items))`. Print the actual value, especially when you are sure it is correct — that is where the bug lives.

**Query the data directly.** "The user has no orders" is a claim about a database. Check it. Half of all "impossible" bugs are a wrong assumption about the data, and the query takes seconds.

**Check the clock and the timezone.** Timestamps that look right in one place and wrong in another are a classic. Log UTC and the local zone explicitly during the investigation.

The rule: **if you have not observed it, you do not know it.** The code says what should happen; only the observation says what did.

## The five common causes

In rough order of frequency, across languages and systems.

1. **The data is not what you think.** Null where you expected a value, a string where you expected a number, a duplicate key, an empty list, an encoding difference.
2. **The code being run is not the code you edited.** A stale build, a cached module, a container image from before the fix, a different virtual environment.
3. **The environment differs.** An unset variable, a different locale, a different timezone, a missing permission, a different dependency version.
4. **The state is shared.** Two requests, two threads, a cache that persists between tests. The bug appears only in combination.
5. **The boundary is wrong.** Off-by-one, an inclusive range treated as exclusive, a pagination cursor that skips or repeats.

Before any deep theory, check these five. They account for most of what looks mysterious, and each takes under a minute to rule out.

## When you are truly stuck

Four techniques, in order.

**Explain it out loud to someone else.** The act of linearising the story exposes the assumption you did not notice. A rubber duck works; a colleague works better.

**Question the requirement.** "It should work" is an assumption. Maybe the input is invalid, maybe the caller is wrong, maybe the feature is not supposed to do that. Verify the expected behaviour, not just the actual.

**Look at what changed.** Deploys, config, data volume, certificates, dependencies, DNS. The answer is usually a change, and the change is usually recent.

**Stop and sleep.** Not a joke. Fatigue produces the same wrong hypothesis repeatedly, and a walk often resolves what an hour of staring cannot. Write down what you know before you stop, so you resume rather than restart.

What not to do: change three things at once, disable a check to see if it helps, or add a `try/except` to make the symptom go away. Each of those adds a second bug to the first.

## Writing it down

Keep a scratch file per investigation: time, observation, hypothesis, test, result. Three benefits.

You stop repeating tests you already ran. You can hand the investigation to someone else without a verbal download. And when you find it, the timeline is the first draft of the postmortem and the regression test.

The regression test matters most. A bug without a test comes back. Write the smallest test that fails on the old code and passes on the new one, and put the incident date in its name or docstring so the next person understands why it exists.

## Debugging someone else's service

In production, you often cannot add a log line, attach a debugger, or restart the process. Four techniques work without any of that.

**Read the metrics by dimension.** The aggregate error rate may be flat while one tenant, one endpoint or one region is at 40%. Slice before you conclude.

**Compare a working case with a failing case.** Same endpoint, different user; same user, different payload; same payload, different time. The difference between the two is the bug, and it is usually visible in the request itself rather than in the code.

**Use the timestamps.** When did it start? What changed at that minute — a deploy, a config push, a certificate expiry, a data import? The correlation is not proof, but it is the cheapest hypothesis to test.

**Trust the reproduction in staging only after you have matched the volume.** A bug that appears at 10 million rows and not at 10,000 is a query plan or a memory limit, and no amount of code reading will show it.

## The mindset

Debugging is not proof of incompetence. It is the normal state of working with complex systems, and the method is what makes it tractable. The engineer who says "I do not know yet; here is my next test" is more effective than the one who says "it must be the cache" for the fourth time.

:::practice "Debug three bugs by method"
1. Take a bug you fixed recently. Write the five-step loop as it actually happened, and where you skipped a step.
2. Reproduce it with the smallest possible input. Count how many rows or lines you removed.
3. Use `git bisect` on any repository with history to find a change. Time it.
4. Add one log line that prints the value you were most sure about. Run it.
5. Take a flaky test and make it deterministic by seeding, freezing time, or isolating state. Explain what the hidden input was.
6. Write the regression test for a bug you fixed, and confirm it fails when you revert the fix.
:::

:::resources
WATCH | Debugging is a method, not a mood — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+debugging+method+mood | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I reproduce before I theorise, and I shrink the case first.
- I bisect commits, config and data instead of guessing.
- Every bug I fix leaves a test that would have caught it.
:::
