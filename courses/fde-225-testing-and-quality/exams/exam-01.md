# FDE-225 — Testing & Quality Engineering

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. Section A is short answers; B is tracing; C is diagnosis from evidence; D is a written design. No computer, no notes. Write in the answer book, numbering every answer.

---

## Section A — Concepts (25 marks)

Answer **five** of the six questions. Each is worth 5 marks. A one-sentence answer can earn full marks; a paragraph that restates the question cannot.

**A1.** A colleague says "the suite has 94% coverage, so we're safe". Give two distinct reasons this inference can be wrong, and state what you would look at instead.

**A2.** Explain the difference between a stub, a spy, and a fake, using the same collaborator (an email sender) for all three. Which one do you prefer for a test of "the invoice email contains the right total", and why?

**A3.** "Do not mock what you do not own." Explain the failure this rule prevents, and describe the adapter pattern that replaces the mock.

**A4.** A test passes alone and fails when the full suite runs. Name three mechanisms that could cause this, and for each, the observation that would confirm it.

**A5.** Define mutation score. Explain why a surviving constant mutant (`100` → `101`) is often more informative than a surviving statement deletion, and name one class of survivor that no test can kill.

**A6.** A team gates merges on a required check, then adds `[skip ci]` to about one commit in five. Explain what has happened to the meaning of the check, and give the two most likely root causes.

---

## Section B — Trace (25 marks)

Read the code and the tests, then answer without running anything.

```python
# pricing.py
def total_cents(items, discount_percent=0, member=False):
    subtotal = 0
    for item in items:
        subtotal += item["qty"] * item["unit_cents"]
    if member:
        subtotal = subtotal - (subtotal * 5 // 100)
    if discount_percent:
        subtotal = subtotal - (subtotal * discount_percent // 100)
    return subtotal
```

```python
# test_pricing.py
def test_member_discount():
    items = [{"qty": 2, "unit_cents": 500}]
    assert total_cents(items, member=True) == 950

def test_percent_discount():
    items = [{"qty": 1, "unit_cents": 1000}]
    assert total_cents(items, discount_percent=10) == 900

def test_empty_cart():
    assert total_cents([]) == 0
```

**B1.** (4 marks) Trace `total_cents([{"qty": 3, "unit_cents": 333}], discount_percent=15, member=True)`. Show the value of `subtotal` after each arithmetic step and give the final result.

**B2.** (4 marks) For the three tests shown, state whether every branch in `pricing.py` is executed, naming any that is not. Then state which line `test_empty_cart` does not execute at all, and why the coverage that line already has from the other tests does not prove the empty case works.

**B3.** (5 marks) Write the smallest additional test that kills the mutant changing `subtotal * 5 // 100` to `subtotal * 5 / 100`, and explain why the existing member test does not kill it. (Consider `items = [{"qty": 1, "unit_cents": 999}]`.)

**B4.** (4 marks) The `test_percent_discount` assertion uses `==` on an integer. Under what change to `pricing.py` would this test keep passing while the product becomes wrong for customers? Give one concrete change.

**B5.** (4 marks) A developer adds `assert total_cents(items, member=True) == total_cents(items) - 50` to the file, where `items` totals 1000 cents. Is this a good test? Justify in two sentences.

**B6.** (4 marks) The suite is run with `pytest -p randomly` and `test_member_discount` fails intermittently with `KeyError: 'qty'`. Both tests in the file read from a module-level `ITEMS` list; the other test calls `ITEMS.clear()` at the end. Explain the interaction and the correct fix.

---

## Section C — Diagnosis (25 marks)

Each item gives you evidence from a failing pipeline. State the most likely cause, the next command or observation you would use, and the fix. Marks are for the reasoning, not for guessing the tool.

**C1.** (6 marks)

```
FAILED tests/test_orders.py::test_total_is_rounded - assert 100.00000000000001 == 100.0
1 failed, 214 passed in 3.41s
```

The same test passed on the developer's machine. The CI runner is a different architecture. The value comes from `sum(price * qty for ...)` where `price` is a float in dollars.

**C2.** (6 marks)

```
FAILED tests/test_api.py::test_charge_retries - requests.exceptions.ConnectionError:
  HTTPSConnectionPool(host='api.sandbox.payments.example', port=443): Max retries exceeded
```

Reproduced locally once in five runs. The test calls the vendor SDK directly. There is no cassette and no adapter.

**C3.** (7 marks)

```
FAILED tests/test_dashboard.py::test_widget_visible - playwright._impl._errors.TimeoutError:
  Locator.wait_for: Timeout 5000ms exceeded.
  - waiting for locator("#widget-3") to be visible
```

The element is rendered by a request that resolves after the initial page load. The test does `page.wait_for_timeout(1000)` before the assertion. It passes locally and fails on CI about once a week.

**C4.** (6 marks)

```
$ pytest -q
214 passed in 41.20s
$ pytest -q -p randomly
1 failed, 213 passed in 40.88s
```

No test failed in the same file twice. The failing test changes each run. Coverage is 92%. Mutation score on the pricing module is 71%.

What is the most probable class of defect, and what are the first two things you would measure or change? Do not propose "add a retry".

---

## Section D — Design (25 marks)

A client has a FastAPI service with a SQLite database, a background job that sends receipts, and a React front end. They have 38 tests: 30 exercise HTTP endpoints end to end against a live server, 6 test formatting helpers, and 2 are commented out because "they were flaky". CI takes 22 minutes and fails about twice a week for unrelated reasons. The team has started merging with red checks.

Write a plan, in prose or a table, that covers:

**D1.** (6 marks) The target shape of the suite: which layers, roughly how many tests in each, and what you would delete or convert from the existing 38.

**D2.** (6 marks) The three highest-value tests to add first, each with one sentence on the bug it would catch that the current suite cannot.

**D3.** (5 marks) How you would make the background job testable without a real broker, and the specific failure mode your test must cover.

**D4.** (4 marks) What the CI pipeline should look like, in order, with a time budget per stage, and which check is required.

**D5.** (4 marks) How you would restore trust in red over the next month: what you measure, what you publish, and what you do with the two commented-out tests.

---

*End of paper. Total: 100 marks. Pass: 70.*
