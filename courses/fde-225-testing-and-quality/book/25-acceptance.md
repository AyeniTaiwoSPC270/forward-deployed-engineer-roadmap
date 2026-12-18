# From the client's sentence to a passing test

> The client says "invoices should be sent automatically". Somewhere between that sentence and a test is the entire risk of the project, and the job is to close that gap before writing code.

## The sentence is not a requirement

"Automatically" hides five decisions: when, to whom, in what format, retried how, and what happens when the address is wrong. Each is a test, and each is a question the client has an opinion about.

The FDE's move is to turn the sentence into a table.

| Question | Answer | Test |
|---|---|---|
| When is it sent? | On issue, and monthly on the 1st | `sends_on_issue`, `sends_on_first` |
| To whom? | Billing email, else account owner | `falls_back_to_owner` |
| What format? | PDF attached, plain-text body | `has_pdf_attachment` |
| On failure? | 3 retries, then mark failed and alert | `retries_then_alerts` |
| Bad address? | Mark invalid, do not block the invoice | `invalid_email_does_not_block` |

Every row is now a test name and an acceptance criterion. The table is the contract, and it is written in language the client can correct — which is far cheaper than correcting code.

## Given, when, then

The format that keeps a test readable to a non-programmer:

```
Given an issued invoice with a valid billing email
When the send job runs
Then an email is sent with a PDF attachment
And the invoice is marked as sent
```

The structure forces three things: the precondition is explicit (so the test is isolated), the action is single (so the failure is attributable), and the outcome is observable (so the test asserts behaviour, not internals).

```python
def test_sends_invoice_with_pdf(invoice, mailer, job):
    invoice.issue(billing_email="ap@example.com")     # given
    job.run()                                        # when
    sent = mailer.sent_to("ap@example.com")           # then
    assert len(sent) == 1
    assert sent[0].attachment_name.endswith(".pdf")
    assert invoice.status == "sent"
```

## Acceptance tests versus unit tests

An acceptance test checks the client's requirement end to end, through the same interface the user or the scheduler uses. A unit test checks a piece.

Write the acceptance test first: it fails, it documents the requirement, and it defines "done". Then implement with unit tests inside. When the acceptance test goes green, the feature is complete by definition — no argument about whether the implementation is finished.

The trap: acceptance tests are slow. Keep them at the feature level, one per requirement, and let the unit tests carry the volume. A suite of 200 acceptance tests is a suite nobody runs.

## Ambiguity, and how to find it

Three techniques that surface hidden requirements before they become bugs.

**Ask for the exception.** "What happens when the customer has no email?" The happy path is usually clear; the exceptions are where the client's mental model is revealed.

**Ask for the number.** "How many invoices at once? How long may it take?" Answers become performance criteria and batch-size decisions.

**Ask what must not happen.** "Would it ever be wrong to send?" Double-sends, wrong amounts, sending a draft — these become the negative tests, and clients care about them more than the positive ones.

Each answer is a test. The interview is the cheapest form of test design there is.

## Definition of done, written down

A feature is done when:

- every acceptance criterion has a test, and the tests pass
- the negative cases (invalid input, failure, duplicate) are covered
- the behaviour is observable — a log line, a metric, or a status a support person can check
- the client has seen it work, in their environment or a replica
- the runbook says what to do when it fails

The last two are what separate "works on my machine" from "deployed". A test suite that proves the code works but not that anyone can operate it is half the job.

## Demonstrating against acceptance criteria

At the end of a milestone, walk the client through the table, not the code. For each row: here is the test, here is it running, here is the evidence in the logs. That conversation converts a green build into trust, and it takes twenty minutes.

The alternative — "it's done, we tested it" — produces the same argument again three weeks later, when someone finds the case that was never in the table.

## When the client changes their mind

They will. The table makes it cheap: change a row, change a test, see it fail, change the code. The cost is visible, and the change is recorded.

What to avoid: a requirement change made verbally, implemented, and never added to the table. That is how the tests and the product drift apart, and how the next person inherits a system that behaves in ways no document admits.

:::practice "Turn a sentence into tests"
1. Take a one-sentence requirement from a real project.
2. Fill a five-row table: when, to whom, format, failure, edge case.
3. Write three given/when/then acceptance tests, one of them a negative case.
4. Implement one of them, from red to green.
5. Add observability: one log line or metric a support person could check.
6. Write the definition-of-done checklist for that feature.
:::

:::resources
WATCH | From the client's sentence to a passing test — lecture (search: software testing) | https://www.youtube.com/results?search_query=software+testing+client%27s+sentence+passing+test | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every client sentence becomes a table of decisions, and each row is a test.
- Acceptance tests exercise the real interface and fail before the feature exists.
- "Done" includes observability and a runbook, not just green tests.
:::
