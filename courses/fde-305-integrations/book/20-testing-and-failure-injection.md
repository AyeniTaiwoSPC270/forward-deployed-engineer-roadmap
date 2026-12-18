# Testing and failure injection

> An integration that has only been tested against a happy vendor is untested. The failures are the product, so the tests must produce them on purpose.

## The layers

- **Unit**: mappers, signature verification, retry classification, version comparison. Fast, pure, many.
- **Contract**: recorded vendor payloads, checked for the fields you depend on. Catches drift (Chapter 6).
- **Integration**: your service plus a fake vendor that can fail on demand.
- **End-to-end**: real vendor sandbox, one path per release.
- **Chaos**: injected failures in staging, on a schedule.

The labs in this course are the unit layer with hidden tests: signature verification, retry policy, a visibility queue, a rate limiter and breaker. They are shaped that way because these are the pieces that are pure, testable, and where the expensive bugs live.

## Fakes that fail properly

A fake vendor must be able to produce the failures you fear:

```ts
type Behaviour =
  | { kind: 'ok' }
  | { kind: 'error'; status: number; body?: unknown }
  | { kind: 'timeout'; afterCommit: boolean }
  | { kind: 'slow'; ms: number }
  | { kind: 'malformed' }
  | { kind: 'duplicate' };
```

The two that matter most:

- **Timeout after commit**: the request succeeded, the response was lost. Without an idempotency key, the retry duplicates.
- **Malformed 200**: a body that parses as JSON but misses a required field. A naive client throws a `TypeError` and the error is untraceable.

Write the fake once, use it in every test, and extend it when a new failure appears in production.

## Recorded fixtures

Real payloads are better than invented ones:

- Record one of each event type, per vendor version.
- Strip personal data, or generate synthetic values with the same shape.
- Store with the date recorded, so an old fixture is visible.
- Run contract tests on every build; a shape change fails the build.

A fixture is a promise that the vendor's schema was once real, which is more than an invented object gives you.

## Testing the webhook path

- A valid signature is accepted.
- A bad signature is rejected before any side effect.
- A stale timestamp is rejected.
- A duplicate event has one effect.
- An event out of order does not overwrite newer data.
- A slow handler still acknowledges within the vendor timeout.
- A processing failure leaves the event retryable.

Each of these is a small test and each one has caused a real incident somewhere.

## Testing retries and queues

- Fail twice, succeed on the third: one effect.
- Fail permanently: no retry, error surfaced.
- `429` with `Retry-After`: waits, then retries.
- Consumer killed mid-processing: redelivery, one effect.
- Poison message: dead-lettered after N attempts.
- Two consumers: no duplicate processing of a claimed message.

Use a real queue in the integration tests where possible. A fake queue hides visibility-timeout behaviour, which is where the bugs are.

## Failure injection in staging

Once a month, break something deliberately in staging:

- Block the vendor's domain for ten minutes.
- Return 500 for one endpoint.
- Delay responses past the timeout.
- Corrupt a webhook signature.
- Fill the queue and stop the consumer.

Then answer: what did the user see, what did the dashboard show, what alerted, and how long to recover? Write it down. That record is what turns an incident from a surprise into a drill.

## Testing the data layer

- Reconciliation catches a deliberately deleted record.
- A full resync restores the counts.
- A mapper change is caught by a contract test.
- A migration runs on a production-shaped dataset.

Data bugs are the slowest to find and the most expensive, so they deserve their own tests.

## What not to test

- Do not test the vendor's own API behaviour; trust it or wrap it.
- Do not mock the database in integration tests; you will miss the transaction semantics.
- Do not assert on log strings; assert on state and responses.
- Do not test every combination of errors; test the classes and the dangerous cases.

## Coverage that matters

Line coverage is a weak signal. Better:

- Every error branch in the boundary module is exercised by a test.
- Every failure mode in the fake vendor has at least one test.
- Every documented behaviour in the contract has a test.
- Every alert has a test that triggers it in staging.

That last one is unusual and powerful: it proves the alert works before the incident.

:::practice "Build a failing fake"
1. Write a fake vendor with the six behaviours in this chapter.
2. Test the timeout-after-commit case with and without an idempotency key.
3. Test the webhook path with a bad signature and a duplicate.
4. Test the queue with a killed consumer and a poison message.
5. Inject one failure in staging and record the user-visible impact.
:::

:::resources
WATCH | Testing integrations — fakes, contract tests, and failure injection (search: integration testing webhooks contract tests failure injection) | https://www.youtube.com/results?search_query=integration+testing+webhooks+contract+tests+failure+injection | list the six fake behaviours
READ | your test suite, looking for a missing error branch | — | add one test
:::

:::checklist
- The fake vendor can fail in six defined ways, including timeout after commit.
- Contract tests run on recorded fixtures for every build.
- Webhook, retry, queue, and data paths each have failure tests.
- One failure is injected in staging every month, with a written record.
- Every alert is proven to fire in staging at least once.
