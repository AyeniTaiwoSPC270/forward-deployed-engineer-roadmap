# 4 · Verification is the job

> Generating code is the cheap part. Knowing that it is right is the work, and it is the part nobody can do for you.

## The trust budget

Every line of code you did not write spends trust. You start each session with a finite amount, and the only way to replenish it is evidence: a test that failed before and passes now, a diff you read, a behaviour you observed. A developer who merges generated code without evidence is not faster; they are borrowing against a debt that comes due in production.

The professional habit is to make trust cheap. If verification takes ten seconds, you do it every time. If it takes an hour, you skip it under deadline pressure and the debt compounds. So the design goal is not "verify more" — it is "make verification fast enough to always happen".

Four things make verification cheap:

1. **A fast test suite** that runs in seconds for the module you touched.
2. **A type checker** that catches shape errors before runtime.
3. **A small diff** you can read in a couple of minutes.
4. **A reproducible environment** where "works on my machine" is not a category.

## The ladder

Verify in this order, and stop at the first failure. Each rung is cheaper than the next, so you want to fail early.

**Rung 1 — Does it run?** Import the module, call the function with one realistic input. Most generated code fails here: an invented import, a missing argument, a `None` where a list was expected. Thirty seconds.

**Rung 2 — Does the existing suite still pass?** Run the module's tests, then the full suite before you commit. Generated code that adds a parameter and updates no callers is a classic. Two minutes.

**Rung 3 — Does the new test fail without the change?** This is the one people skip, and it is the one that catches tests which assert nothing. Comment out the implementation, run the test, watch it fail for the right reason. If it still passes, the test is decoration.

**Rung 4 — The edges.** Empty, one, many, duplicate, unicode, maximum, negative, concurrent. The model wrote the happy path because the happy path is what the prompt described. You are responsible for the boundaries, and the boundaries are where the money is.

**Rung 5 — Types and lint.** `mypy` or `pyright`, plus the linter. Cheap, mechanical, and it catches the "looks fine" class of error that reading misses.

**Rung 6 — Read the diff.** Every line. Not a skim: a read. You are looking for the things no test covers — a swallowed exception, a changed default, a deleted check, a log line with a secret.

**Rung 7 — Observe the behaviour.** Run the actual flow: the route, the CLI, the page. Tests lie in a specific way — they test what you thought to assert. Ten seconds of using the thing catches the rest.

## Worked example: the pagination bug

A generated cursor paginator:

```python
def page(items, limit, cursor=None):
    start = int(cursor) if cursor else 0
    chunk = items[start:start + limit]
    nxt = str(start + limit) if start + limit < len(items) else None
    return chunk, nxt
```

Rung 1 passes. Rung 2 passes. Rung 3 passes with a test asserting two pages are returned. Then the edge tests:

- `limit=0` → returns an empty page and `next = "0"`; the caller loops forever.
- Insert a row at the front between calls → the second page repeats an item, because offset pagination shifts.
- `cursor="abc"` → `ValueError` from `int()`, uncaught, 500 to the client.
- 100k items → slicing is fine, but the list is fully materialised in memory, which the specification said not to do.

Four defects, none visible in the generated test, all found in ten minutes by writing the edges first. This is the normal ratio: the model gets the shape right and the boundaries wrong, and the boundaries are the job.

## Write the test first

The most reliable way to get a good implementation from a model is to give it a failing test. It converts the task from "write code that does something reasonable" into "make this assertion true", which is a much narrower target.

Test-first also gives you the two things you need for review: a definition of done that is executable, and a demonstration that the test is meaningful. When the model writes both the test and the code, ask it to write the test first and show it failing. Some models will comply; all of them produce better tests when the test is the deliverable rather than an afterthought.

For behaviour with many inputs, property-based tests are unusually effective. Describe the invariant — "the output is sorted", "the sum is preserved", "no duplicate ids", "decoding then encoding is identity" — and let Hypothesis generate the cases. Models are good at stating invariants and bad at imagining counterexamples; property tests invert that weakness.

## What cannot be verified cheaply

Some claims cannot be checked by running a test: "this is the right architecture", "this query will scale", "this is secure". For those, the verification is different:

- **Architecture**: write the decision down (an ADR), state the alternative you rejected and why, and ask a colleague to attack it. The model can help enumerate options; it cannot take responsibility.
- **Scale**: measure. A generated index recommendation is a hypothesis; `EXPLAIN ANALYZE` on production-shaped data is evidence.
- **Security**: threat-model the boundary, then test the specific abuse case. "It uses parameterised queries" is not verification; "I sent `' OR 1=1 --` and got zero rows" is.

The pattern is the same at every level: replace the model's confidence with an observation you made yourself.

## Verification debt

Track it. A useful weekly measure: how many merged lines came from a model, and how many of those lines have a test that would fail if the line were wrong. The ratio is your verification coverage, and it should approach one for anything that matters.

Teams that measure only velocity see the debt later, as a rise in escaped defects with no obvious cause. The cause is always the same: generation outran verification, and the review queue became a rubber stamp.

## The professional stance

You are not paid to write code. You are paid to be responsible for a system. The assistant can type faster than you and cannot be responsible for anything. Every merge is your signature, and the oral defence in this programme exists because that signature has to be defensible out loud, without notes.

So the question before any merge is not "does it look right?" but "what have I observed that would be different if this were wrong?" If you cannot answer, you have not verified — you have hoped.

:::resources
WATCH | ArjanCodes — Testing code written by an AI | https://www.youtube.com/results?search_query=arjancodes+testing+ai+generated+code | 25 min; the practical loop
WATCH | mCoding — Property-based testing with Hypothesis | https://www.youtube.com/results?search_query=mcoding+hypothesis+property+based+testing | 20 min; invariants over examples
READ | Martin Fowler — "Test pyramid" | https://martinfowler.com/articles/practical-test-pyramid.html | why cheap tests must be plentiful
:::

:::practice "Break it on purpose"
Take a generated function from earlier in this course. Delete one line at a time and run the tests. Every deletion that leaves the suite green is a hole in your verification. Write the test that closes it. Aim for zero survivors on the lines that matter.
:::

:::checklist
- I ran it, not just read it.
- The new test fails without the change.
- The edges are tested: empty, one, many, duplicate, invalid, maximum.
- Types and lint are clean.
- I read every line of the diff.
- I can say what observation would prove this wrong.
:::
