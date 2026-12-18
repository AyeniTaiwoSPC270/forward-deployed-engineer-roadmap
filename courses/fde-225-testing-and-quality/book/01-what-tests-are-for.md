# What a test is for

> Nobody outside your team will ever read your tests. They will read your outages.

The first thing to get straight is that a test is not proof. It cannot be. A test is a concrete example of behaviour you decided to keep, written somewhere a machine will re-check it. That is a weaker promise than "correct" and a much stronger one than "it worked when I looked at it".

## Three jobs, one mechanism

A test earns its place by doing at least one of three jobs.

**It catches a change.** Someone edits a function six months from now, an existing example stops holding, the build goes red before the change ships. This is the job everyone thinks of, and it is the least interesting one, because a test that catches a change is only as valuable as the change is likely.

**It documents a decision.** A test named `test_refund_is_capped_at_the_original_charge` records a business rule that no product document mentions. When a client asks "can we refund more than they paid?", the test answers in five seconds. Tests are the only documentation that fails when it becomes wrong.

**It designs the code.** Writing the call site before the implementation forces you to name things from the outside. If the test is awkward to write — six arguments, three mocks, a database — the design is awkward, and you have found out before writing two hundred lines instead of after.

:::box note "The test you delete"

Every suite has tests that do none of these. They assert that a getter returns what the constructor was given. They restate the implementation. They break on every refactor and catch nothing. Deleting them raises the value of the suite, because attention is the scarce resource.

:::

## A test is an example, not a specification

Consider a function that splits a bill.

```python
def split(total_cents: int, people: int) -> list[int]:
    ...
```

A specification would say: for every total and every positive headcount, the parts sum to the total and differ by at most one cent. A test says: `split(1000, 3) == [334, 333, 333]`. The test is one point in an enormous space. It is cheap, readable, and fast. It does not cover the space.

This gap is the whole subject of Part Three. Coverage measures how much of the *code* your examples touch. Nothing measures how much of the *space* they cover, which is why experienced engineers still ship bugs in code with a hundred tests.

## What a failing test actually tells you

A red test tells you one of four things, and you must know which before you touch anything:

1. **The code is wrong.** The common case. Fix the code.
2. **The test is wrong.** The example encoded an assumption that was never true — a timezone, an ordering, a float. Fix the test, and be suspicious of why it passed before.
3. **The requirement changed.** The test was right and is now obsolete. Delete it deliberately, in the same commit as the behaviour change, and say so in the message.
4. **The test is unstable.** It passes alone and fails in the suite. This is not a code bug and not a requirement change; it is a defect in the test, and it is the most expensive of the four because it trains people to re-run instead of read.

The dangerous response is the fifth one: change the assertion until it is green. That converts a signal into noise, and you will not remember doing it.

:::pullquote

A test suite is a machine for converting confidence into a number. If the number can be produced without the confidence, you have built a very expensive green light.

:::

## Why teams stop testing

Nobody argues against tests. Teams stop writing them for three reasons, and each has an answer.

**They are slow.** A suite that takes twenty minutes to run gets run before merging, not before committing. The answer is not "be disciplined"; it is to make the fast layer fast enough that people use it — under ten seconds for the unit layer — and push the slow layer into CI where waiting is free.

**They break constantly.** A suite that fails on unrelated changes teaches people to ignore red. The cause is almost always tests coupled to implementation details rather than behaviour: asserting on log strings, mocking internals, snapshotting entire payloads. Coupling is a design problem that shows up as a testing problem.

**They were never worth much.** This is the honest one. A suite full of `assert response.status_code == 200` with no assertion about the body has low value and high maintenance. People correctly notice this and correctly stop.

## The contract you are making

When you add a test, you are promising the team three things: it fails when the behaviour it names is broken; it passes reliably when the behaviour is intact; and a human can tell which of those happened from the failure message. Break any of the three and the test is a liability.

The rest of this book is the craft of keeping all three. Chapter 2 is about how many tests of each kind you need. Chapter 3 is about making a test fail for exactly one reason. Chapter 4 is about the message. Chapters 5 and 6 remove the two biggest sources of unreliability — collaborators and the clock — and Part Three is about measuring whether any of it worked.

:::practice "Twenty minutes, no computer"

Take a feature you have built: a form that saves a record, a script that renames files, anything. Write down, in plain sentences, the five examples you would want a machine to re-check forever. Then mark each one: does it catch a likely change, document a decision, or improve a design? If an example does none, cross it out. Most people cross out two.

:::

:::resources
WATCH | "Testing" — a working engineer on why tests exist | https://www.youtube.com/results?search_query=why+do+we+write+tests+software+engineering | 25 minutes on the economics, not the syntax
READ | pytest documentation, "Get Started" | https://docs.pytest.org/en/stable/getting-started.html | the tool this course uses; read the first two pages only
READ | Martin Fowler, "On the Diverse And Fantastical Shapes of Testing" | https://martinfowler.com/articles/2021-test-shapes.html | the pyramid argument, by someone who has watched it fail
:::
