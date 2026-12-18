# Coverage and its lies

> Coverage tells you which lines ran. It cannot tell you whether anything was checked.

Coverage is the most quoted and least understood number in software. A team says "we're at 85%", a manager nods, and nobody asks what the remaining 15% is or whether the 85% asserts anything. That is the useful question, and answering it takes about ten minutes.

## What the number actually is

`coverage.py` instruments your code, records which lines executed during the suite, and divides executed by executable. Three variants matter:

- **Line coverage** — did the line run at all?
- **Branch coverage** — did both sides of each `if` run?
- **Path coverage** — did every combination of branches run? Effectively impossible for real functions, and nobody seriously reports it.

Branch coverage is the minimum worth looking at. A function like:

```python
def ship(order, address):
    if order.is_paid:
        return courier.book(address)
    return None
```

reaches 100% line coverage with one test where `is_paid` is true. The `return None` line never runs, and the branch that matters — the one where someone tries to ship an unpaid order — is untested. Branch coverage catches this; line coverage does not.

:::figure ""

```
line coverage    ████████████████████░░░░  87%    the line ran
branch coverage  ████████████████░░░░░░░░  71%    both sides ran
assertion cov.   ████░░░░░░░░░░░░░░░░░░░░  ?      someone checked the result
mutation score   ███░░░░░░░░░░░░░░░░░░░░░  14%    a change to the code was caught
```

:::

## The first lie: execution is not verification

```python
def test_does_not_crash():
    build_report(orders)

def build_report(orders):
    if orders:
        return f"{len(orders)} orders"
    return "no orders"
```

`test_does_not_crash` gives this function 100% line coverage and 50% branch coverage, and asserts nothing. Delete the `return` statement and the test still passes. Coverage counted the execution; nobody counted the checking.

The rule of thumb: **coverage measures the tests' reach, not their grip.** A suite can have 95% coverage and catch nothing, or 60% coverage of the right 60% and catch almost everything.

## The second lie: the last 10% is not worth the same

Coverage is usually reported as one number, but the distribution matters more. The uncovered 15% is typically:

- Error handlers for conditions that are hard to trigger (`except OSError` around a disk write).
- Defensive branches that cannot be reached (`if x is None` where the type says it never is).
- Configuration and entry points (`if __name__ == "__main__"`).
- Genuinely untested business logic.

The first three are low value; the last is the reason to look. Read the uncovered lines. If they are all `raise` statements in handlers, coverage is fine. If they include a pricing branch, coverage is lying about the system.

Coverage tools can exclude lines deliberately:

```ini
[coverage:run]
omit = */tests/*, */migrations/*
[coverage:report]
exclude_lines =
    if TYPE_CHECKING:
    raise NotImplementedError
    if __name__ == .__main__.:
```

Excluding boilerplate is honest. Excluding the function that keeps failing is not.

## The third lie: 100% is a goal that changes behaviour

When 100% is a target, people write tests to touch lines, not to check behaviour. The result is a suite of assertion-free calls, mocks that return the expected value, and `# pragma: no cover` on anything awkward. The number goes up and the product gets no safer. Goodhart's law, applied to CI.

Use coverage as a **diagnostic**, not a **score**. Look at it when you wonder what you forgot. Do not gate a merge on a percentage unless the team has agreed that the percentage is a floor, not a target, and that excluded lines are reviewed.

:::box note "What to gate on instead"

A merge gate on *changed* lines is defensible: new code should come with tests, old code can be improved gradually. `diff-cover` reports coverage of the diff. A rule like "80% of added lines, or a written reason in the PR" is enforceable and doesn't reward touching old lines with empty tests.

:::

## Reading a coverage report properly

1. Open the HTML report, not the summary. It shows the exact lines.
2. Sort by missed **branches**, not missed lines.
3. For each file with branches missed, ask: is this handler, boilerplate, or logic?
4. For the logic files, write the missing test — or delete the unreachable branch.

That loop takes twenty minutes and is worth more than a month of staring at a percentage.

:::practice "Cover the branch, not the line"

Pick a function with an `if` in your own code. Run coverage. Write the single test that flips the branch you have never exercised — usually the failure path. Then break that failure path deliberately (return the wrong error) and confirm the new test fails. If it does not, you have just demonstrated the first lie on your own code.

:::

:::checklist
- Is the reported number branch coverage, not line coverage?
- Have you read the uncovered lines in the last month?
- Does any test exist only to raise the percentage?
- Are exclusions limited to boilerplate, and reviewed when added?
:::

:::resources
WATCH | "Coverage is not the goal" — a talk on what coverage misses | https://www.youtube.com/results?search_query=code+coverage+is+not+testing+talk | 30 minutes; the demos are sobering
READ | coverage.py docs, "Branch coverage" | https://coverage.readthedocs.io/en/latest/branch.html | short, and the config section is the practical part
READ | "How to Misuse Code Coverage" (Brian Marick) | https://www.google.com/search?q=How+to+Misuse+Code+Coverage+Marick | old, still exactly right
:::
