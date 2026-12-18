# One reason to fail

> If two asserts can fail in one test, the failure message is a puzzle, not a diagnosis.

A test that fails for one reason can be read in the time it takes to look at it. A test that fails for five reasons — a setup problem, three assertions, a teardown — requires you to work out which one actually broke, which usually means re-running it with prints. The discipline is cheap and it is what separates a suite people trust from one they tolerate.

## Arrange, act, assert

The three-part structure is not a style preference. It is the only structure that makes the failure recognisable at a glance.

```python
def test_refund_cannot_exceed_charge():
    # Arrange — one charge, already captured
    charge = make_charge(amount_cents=2500, status="captured")

    # Act — the thing under test, once
    result = refund(charge, amount_cents=3000)

    # Assert — the consequence
    assert result.status == "rejected"
    assert result.reason == "amount_exceeds_charge"
```

Rules that follow from it:

- **One act.** If the test calls the function twice, it is two tests. Two acts make the failure ambiguous: did the first call leave state, or is the second call wrong?
- **No assertions in arrange.** A failing setup assert hides the real failure. If setup can be wrong, test the setup separately.
- **No logic in assertions.** `assert all(x.status == "ok" for x in results)` tells you nothing about which item failed. Write the assertion that names the item.

## Why "one reason" is about failure, not assertion count

Three assertions about one outcome are fine. `status == "rejected"` and `reason == "amount_exceeds_charge"` are two facts about one event; if the refund is accepted, both fail together, and the message says the same thing. That is one reason.

Two unrelated outcomes in one test is the problem:

```python
def test_checkout():
    order = create_order(...)
    assert order.total == 4200          # pricing
    receipt = pay(order)
    assert receipt.email_sent is True    # notifications
    assert inventory.reserved == 1       # inventory
```

When this fails, you learn "checkout" is broken. That is the same information as a stack trace. Split it into three tests: pricing, payment, reservation. Each failure now names the system that is wrong.

## The test name is the failure message

In pytest, a failure prints the test name. Make it a sentence that is true only when the code is correct.

Bad names: `test_refund`, `test_refund_2`, `test_refund_works`, `test_edge_case`.

Good names: `test_refund_rejected_when_amount_exceeds_charge`, `test_refund_of_ten_cents_keeps_two_decimal_places`, `test_second_refund_returns_original_refund_id`.

The pattern is **subject + condition + expected outcome**. It reads as a claim, and when it fails you already know which claim broke.

:::box note "Names are free"

Renaming a test costs one line. Not renaming it costs every future reader the time to open the body. This is the cheapest quality improvement available in any codebase.

:::

## The setup problem

Most bad tests are bad in arrange. Two symptoms:

**The setup is longer than the test.** A thirty-line fixture, six mocks, a database seed, and then `assert result == 1`. When setup dominates, the test is really asserting that the whole system still works, and it will fail whenever anything in that thirty lines changes. Move the setup into a named factory and test the factory once.

**The setup contains the logic under test.** If arrange computes the expected value with the same function the act uses, the test can never fail:

```python
expected = calculate_tax(amount)      # same function
result = calculate_tax(amount)
assert result == expected              # always true
```

This is a tautology and it is common, especially in tests written after the code. Expected values must be written as literals — numbers you worked out by hand — or computed by a deliberately different, dumber method.

## Testing the happy path only

The happy path is the case where all your assumptions hold. Bugs live where assumptions break: empty lists, zero, negative numbers, duplicate keys, unicode, clocks at midnight, a value one byte over the limit.

The discipline is a short list you run before declaring a function tested:

- **Zero and one.** Empty list, single element, zero amount.
- **Boundaries.** The limit, one under, one over.
- **Duplicates.** Two records with the same key.
- **Absence.** Missing optional field, null, empty string.
- **Order.** Is the result order-dependent? Test with input out of order.

These are not exhaustive; they are where the bugs are.

:::practice "Break your own test"

Write a test for a function you wrote last week. Run it green. Now change the function so it is subtly wrong — off by one, wrong field name, inverted condition. Does the test fail? If not, it is not testing what you thought. Fix the test, not the function, then revert the function.

:::

## Parameterisation

When the same claim holds for six inputs, do not copy the test six times. Parameterise it, so the failure names the input:

```python
import pytest

@pytest.mark.parametrize("total,people,expected", [
    (1000, 3, [334, 333, 333]),
    (1000, 1, [1000]),
    (0, 4, [0, 0, 0, 0]),
    (1, 3, [1, 0, 0]),
])
def test_split_sums_to_total(total, people, expected):
    assert split(total, people) == expected
```

One body, four cases, and a failure prints the parameters that broke. This is how you get broad input coverage without a maintainability tax — but note it is one *reason* (the split rule) with many examples, which is exactly what parameterisation is for.

:::resources
WATCH | "How to write good tests" — naming and structure walkthrough | https://www.youtube.com/results?search_query=how+to+write+good+unit+tests+naming+structure | watch one worked example end to end
READ | pytest docs, "Parametrizing tests" | https://docs.pytest.org/en/stable/how-to/parametrize.html | the `ids=` argument is worth knowing
READ | Kent Beck, *Test-Driven Development: By Example*, chapters 1–3 | https://www.google.com/search?q=Test-Driven+Development+By+Example+Kent+Beck | the original one-reason-to-fail argument
:::
