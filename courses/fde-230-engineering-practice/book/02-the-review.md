# The review as a design conversation

> A review is not a gate. It is the cheapest design conversation you will ever have.

Most teams review code as if the purpose were to catch mistakes. That is the smallest of its three jobs. A review catches defects, yes, but it also spreads knowledge of the change to a second person — the one who will be paged — and it forces the author to explain a design in prose, which is where bad designs usually become obvious.

A review that only catches defects is a tax. A review that changes the design is leverage.

## The three questions a review answers

**Is this the right change?** Not "is this code correct" but "is this the thing we should be doing". A perfectly implemented feature that duplicates an existing one, or that solves the symptom rather than the cause, is a review finding — and the most valuable one, because it is cheapest to fix before merge.

**Is it correct under the conditions we will actually run it?** Empty lists, duplicate requests, a timeout, a client with 4,000 records, a database that returns `NULL` for a column the code assumes is present. Reviewers find these because they have been burned by them.

**Can we operate it?** What happens on deploy, what it logs, what metric moves if it breaks, how to turn it off. This is the question juniors skip and seniors ask first.

## The reviewer's contract

If you ask someone to review, you owe them:

- **A diff small enough to hold.** Above roughly 400 changed lines, review quality collapses; people approve what they did not read. Split the change or expect a rubber stamp.
- **A description with the four artefacts**: what, why, how it was verified, how to recover.
- **A self-review.** Read your own diff in the browser before requesting review. You will find a debug print, a commented-out block, or a file you did not mean to add, almost every time.
- **A question, if you have one.** "I'm unsure about the retry policy in `charge()`" gets a better review than "PTAL".

If you are asked to review, you owe them:

- **A response within one working day**, even if it is "I can't get to this until Thursday".
- **Comments about the code, not the person.** "This will break when `items` is empty" beats "you didn't think about empty items".
- **A distinction between blocking and non-blocking.** Prefix with `nit:` for taste, `question:` for genuine uncertainty, `blocking:` for must-fix. Without this, every comment reads as blocking and the author stops listening.
- **Approval when it is good enough.** A review that demands perfection on a reversible change is a bottleneck pretending to be a standard.

:::box warn "The review that teaches nothing"

A comment that says "use a list comprehension" teaches a preference. A comment that says "this loop opens a database connection per row; at 4,000 rows the request will exceed the 10-second proxy timeout — can we batch?" teaches a constraint, a consequence, and a measurement. Write the second kind.

:::

## Reading for risk, in order

Given a diff, read in this order and stop when you have found something that changes the answer:

1. **The description and the test changes.** What is claimed, and what is pinned? A diff with no test change in a tested area is a question.
2. **The interfaces.** Function signatures, API routes, database schema, config keys, environment variables. These are the changes that break callers and deployments.
3. **The error paths.** New `try`, new early `return`, new `None`, new status code. This is where most production bugs live.
4. **The data.** Migrations, backfills, indexes, anything that touches existing rows irreversibly.
5. **The body**, in file order, last. By then you know what you are looking for.

Reviewers who start at line one of the first file spend their attention on formatting and arrive at the migration exhausted.

## What not to review

Style that a formatter can enforce should be enforced by the formatter, not by a human. If your team argues about quote marks in review, the pipeline is failing you. Automate everything mechanical — formatting, import order, lint, type errors — and reserve the human attention for naming, boundaries, error behaviour, and risk.

:::terminal
$ git diff --stat main...HEAD
 src/billing/charge.py      |  42 ++++++---
 src/billing/refund.py      |  18 ++--
 tests/test_charge.py       |  61 +++++++++++++
 3 files changed, 96 insertions(+), 25 deletions(-)

$ git diff main...HEAD -- src/billing/charge.py
:::

## The review as a record

A pull request is a permanent document: the diff, the discussion, the approval, the pipeline result, and the merge commit all in one place. Six months later, when someone asks "why does the retry use 1.5 seconds?", the answer should be in that thread, not in someone's memory.

Write review comments as though the next reader is a new engineer with no context — because in six months, that is exactly who will read them.

:::practice
Take a diff you wrote in the last month. Write the review you wish you had received: three comments, at least one of them `blocking:`, each naming a condition and a consequence. Then decide whether the diff would have passed your own review.
:::

:::resources
WATCH | The review as a design conversation — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+review+design+conversation | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- My last pull request had a description with all four artefacts.
- I self-reviewed before requesting.
- I used `nit:`, `question:`, `blocking:` deliberately.
- I reviewed interfaces and error paths before the body.
- I approved something this month instead of asking for polish.
:::
