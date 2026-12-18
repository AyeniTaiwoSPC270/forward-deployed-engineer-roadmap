# 12 · Legacy code and characterisation tests

> You cannot safely change code you do not understand, and you cannot understand 40,000 lines by reading. You pin its behaviour, then you move.

## The situation you will actually meet

Client engagements rarely start on a greenfield. They start with a system that has been running for nine years, written by four agencies, with one test file, no README, and a database whose schema is the only documentation. The customer wants a feature, and the feature touches the oldest part.

This is the highest-value use of an assistant in the whole course, and the most dangerous, because the model will confidently "clean up" code whose quirks are load-bearing.

## Characterisation tests

The technique comes from Michael Feathers: before changing behaviour, write tests that pin the behaviour that exists — including the behaviour you think is wrong. Not tests of what the code should do; tests of what it does.

A characterisation test is deliberately unopinionated:

```python
def test_legacy_price_rounding():
    # Current behaviour: this customer is charged 1 cent more than expected.
    # It has been like this since 2019 and finance reconciles against it.
    assert calculate_price(Decimal("10.005")) == Decimal("10.01")
```

The comment matters. It records that the oddity is known, so the next person does not "fix" it and break reconciliation.

The loop for a legacy module:

1. Find the entry point the feature touches.
2. Write a test that calls it with a realistic input and asserts the current output.
3. Run it. If it fails, you misunderstood the contract; adjust the test to match reality.
4. Repeat for the branches: empty, error, boundary, the customer with the comma in the balance.
5. Only then change the code, with the pins in place.

Generated tests are genuinely useful here, because the task is mechanical: enumerate the branches and pin them. But **you must run each test against the unmodified code and accept the actual output**, not the expected output the model imagined. A generated characterisation test that asserts the "correct" value will fail on the first run, and the temptation is to change the code to match. That is the opposite of characterisation, and it is how a refactor becomes an incident.

## Mapping before touching

Before generating anything, build a map:

- The routes and their handlers.
- The tables each handler reads and writes.
- The external calls, with timeouts and retry behaviour.
- The scheduled jobs and their side effects.
- The places where money, permissions or personal data are handled.

You can build most of this with search, not with a model: `rg "def .*route"`, `rg "requests\.|httpx\.|boto3"`, `rg "UPDATE|INSERT"`. The model is useful for the last step — reading a handler and summarising its side effects — provided you check the summary against the code.

Write the map into the repository as `docs/system-map.md`. It is the artefact you hand to the next engineer, and it is what makes the engagement look professional rather than heroic.

## The strangler pattern

Do not rewrite. Wrap.

1. Put the new behaviour behind an interface the old code can call.
2. Route a small percentage of traffic (or one customer) to the new path.
3. Compare outputs — a shadow run, or a diff of results for the same inputs.
4. Increase traffic as the comparison stays clean.
5. Delete the old path when nothing calls it.

The model is good at step 1 (writing an adapter with a fixed interface) and at step 3 (writing the comparison script). It is bad at deciding what "clean" means, because that requires knowing which differences are acceptable — a question about the business, not the code.

A shadow comparison is the single most valuable generated artefact in a legacy engagement: run both paths on the same 10,000 real requests, diff the outputs, and categorise the differences. That report is evidence, and it is what buys you permission to change the system.

## What the model gets wrong in legacy code

**It modernises without being asked.** Type hints on a Python 2 codebase, f-strings in a project that targets 3.5, `pathlib` where the code uses `os.path` because a Windows share breaks otherwise. Every one is an improvement and a risk.

**It removes the weird check.** `if customer_id == 0: return None` looks like dead code; it handles the anonymous user created in 2017. The characterisation test is what stops the deletion.

**It trusts the docstring.** The docstring says "returns the net amount"; the code returns gross. The docstring is nine years old. Characterise the code, not the comment.

**It rewrites the test to match the code.** A generated test that fails gets "fixed" by changing the assertion, which converts a discovery into a false pass.

**It ignores the database.** A "simple" refactor changes the order of two queries, and the second one relied on the first's transaction. No unit test sees this; the shadow run might.

## Working with the customer

Legacy work is as much communication as engineering. Three habits:

**Say what you will not touch.** A written boundary — these five modules, these two tables — protects the schedule and the relationship.

**Show the pins.** "We have 60 characterisation tests covering the pricing path; here is the list" is a sentence that buys trust. It says: we know what we are standing on.

**Report differences, not opinions.** The shadow report with 43 differences, 31 explained by timezone, 12 escalated, is worth more than any amount of "the code is messy".

## A worked sequence

A logistics client wants a new "estimated delivery" field on the order API. The pricing and order modules are nine years old.

Day 1: map the order handler, the three tables it touches, and the two external calls. Write `docs/system-map.md`.

Day 2: write 24 characterisation tests for the order handler: happy path, missing address, international, the customer with the null postcode, the archived product. Every test runs against the current code and passes.

Day 3: add the field behind a feature flag, computed by a new module with its own tests. The old path is untouched.

Day 4: shadow-run both paths on a day of production traffic (replayed, redacted). 12 differences, all explained by a timezone assumption in the new module. Fix it, re-run, zero.

Day 5: enable for 5% of traffic, then 100%. The old calculation stays for a month, then is deleted with the tests that pinned it.

This is unglamorous and it is what senior FDE work looks like. The model wrote maybe a third of the code and none of the judgement, which is the correct ratio.

:::resources
WATCH | Michael Feathers — Working effectively with legacy code | https://www.youtube.com/results?search_query=michael+feathers+working+effectively+with+legacy+code | 60 min; the source of the technique
WATCH | GOTO Conference — Strangler Fig pattern | https://www.youtube.com/results?search_query=strangler+fig+pattern+martin+fowler | 20 min; incremental replacement
READ | Martin Fowler — "StranglerFigApplication" | https://martinfowler.com/bliki/StranglerFigApplication.html | the pattern in five minutes
:::

:::practice "Pin a function"
Find a function in any real codebase (yours, or an open-source project) with no tests. Write five characterisation tests that pass against the current code, including one that pins behaviour you find odd. Write a one-line comment explaining why the oddity exists or that it is unknown.
:::

:::checklist
- I mapped the module before changing it.
- Characterisation tests pass against unmodified code.
- The map and the test list are committed.
- The new path runs behind a flag with a shadow comparison.
- The old path is deleted only after the comparison is clean.
:::
