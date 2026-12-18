# Tests for code you did not write

> The hardest testing problem is not writing new tests. It is putting a safety net under a module nobody understands, without changing its behaviour, so that you can change it later.

## Characterisation tests

A characterisation test does not assert what the code *should* do. It records what it *does* do.

The procedure:

1. Call the code with realistic inputs.
2. Observe the output.
3. Assert that output.
4. Mark anything surprising as a question, not a bug.

```python
def test_legacy_invoice_totals_for_known_input():
    # recorded from the current implementation, 2026-11-28
    # QUESTION: why is tax applied before discount? verify with finance
    inv = build_invoice(lines=[(2, 500), (1, 1250)], region="EU")
    assert inv.total == 2475
    assert inv.tax == 475
```

The test is a photograph, not a specification. Its value is that any future change that alters the output will be noticed, and the team can then decide whether the change was intended. The comment is the important part: it records that the behaviour is unexplained, so the photograph does not become a specification by accident.

## Finding the seams

A seam is a place where you can substitute behaviour without editing the code. Legacy code is hard to test because it has no seams: it constructs its dependencies internally, reads global state, and does IO inline.

Three seam types, easiest first.

**Link seam**: substitute a module or class at import time, via dependency injection or monkeypatching. Weak but immediate.

**Object seam**: a method call that can be overridden by a subclass in a test. Requires the class to be designed for it, or a small extraction.

**Preprocessor/build seam**: different code per build. Rare outside C.

When there is no seam at all, the first step is extraction without behaviour change: pull the hard-coded construction into a parameter, keep the default, verify with the characterisation tests that nothing changed.

```python
# before
def send_invoice(inv):
    client = SmtpClient("smtp.internal", 25)
    client.send(inv.email, render(inv))

# after — same behaviour, now testable
def send_invoice(inv, client=None):
    client = client or SmtpClient("smtp.internal", 25)
    client.send(inv.email, render(inv))
```

## Golden master testing

When the code is too tangled to unit test, compare whole outputs.

Generate a large set of representative inputs, run the current implementation, and save every output. Then any refactor must reproduce the outputs byte for byte.

```python
def test_golden_master(golden):
    for case in load_cases("cases/*.json"):
        got = run(case["input"])
        assert got == golden[case["name"]]
```

This is coarse but extremely effective for refactors: it will catch a changed rounding, a reordered field, a different date format. It is poor for pinpointing *why* something broke, so pair it with a small number of targeted tests once the behaviour is understood.

The danger: a golden master records bugs as requirements. Before freezing outputs, review them for anything obviously wrong, and write down what you deliberately froze.

## Approval testing, in practice

Approval tests are golden masters with tooling: the first run writes the output to a file, the developer reviews the diff, and approves it.

The review step is the whole value. An approval test that gets bulk-approved without reading is a test that asserts nothing. In a legacy rescue, the review is where the team learns the behaviour — which is the actual goal.

## Ordering the work

The sequence that works:

1. **Pick a module at the boundary of the change you need to make.** Not the whole system.
2. **Find the entry points** and the observable outputs: return values, database writes, emitted events.
3. **Write characterisation tests** for the current behaviour at those points.
4. **Extract seams** so the tests run without a network, a clock, or a global.
5. **Refactor under green**: small steps, run the tests after each.
6. **Add specification tests** for the behaviour you are about to change, then change it.
7. **Repeat** on the next module.

Steps 1–5 are often a day for a small module. The payoff is that step 6 becomes a normal change instead of a gamble.

## What not to test

Characterisation testing everything is a trap; you will spend weeks freezing behaviour you will delete.

Skip:

- code you are about to delete
- code with no callers
- trivial accessors and generated code
- code whose behaviour is already covered indirectly

Cover first: the paths you must change, the ones with recent incident history, and the ones with money or PII flowing through them.

## The uncomfortable truth

Legacy code is untested because testing it was hard, and it is hard because it was written without seams. The fix is not a testing tool; it is a sequence of small, behaviour-preserving extractions, each verified. That is slow, unglamorous work, and it is the only reliable way to make a system changeable again.

The compensating reward: every extraction makes the next one easier, and after a few weeks the module that everyone avoided becomes ordinary.

:::practice "Rescue one module"
1. Find a module with no tests and one caller.
2. List its entry points and observable outputs.
3. Write three characterisation tests with realistic inputs; comment anything surprising.
4. Extract one seam (a clock, a client, a path) without changing behaviour; verify green.
5. Set up a golden master over twenty inputs and refactor one function.
6. Add a specification test for the behaviour you actually need to change, then change it.
:::

:::resources
WATCH | Tests for code you did not write — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+tests+code+did+write | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Characterisation tests record current behaviour and flag the parts nobody can explain.
- I extract seams before refactoring, and refactor only under green.
- I do not freeze behaviour I am about to delete.
:::
