# API contracts

> An API is a promise made to code you cannot see and people you will never meet. The contract is what makes the promise checkable.

## What a contract contains

- The resources and operations, with methods and paths.
- The request and response shapes, with types and constraints.
- The error model: codes, bodies, and retryability.
- Pagination, filtering, and sorting.
- Idempotency and concurrency semantics.
- Authentication and authorisation requirements.
- Rate limits and quotas.
- Versioning and deprecation policy.

If it is not written, it is not a contract; it is a current implementation that callers have guessed at.

## Resources and verbs

- Use nouns for resources: `/orders`, `/orders/{id}/lines`.
- Use HTTP methods for intent: `GET` read, `POST` create, `PUT` replace, `PATCH` partial update, `DELETE` remove.
- Make `GET` safe and idempotent, always.
- Make the collection shape consistent: `{ "data": [...], "next": "..." }`.

Consistency matters more than style. A caller should be able to guess the shape of an endpoint they have not read.

## The error model

One shape, everywhere:

```json
{
  "error": {
    "code": "payment_declined",
    "message": "The card was declined by the issuer.",
    "details": [{ "field": "card", "issue": "declined" }],
    "request_id": "req_8f21",
    "retryable": false
  }
}
```

Rules:

- A stable machine-readable `code`, documented and never renamed.
- A human `message` that a support person can read to a customer.
- Field-level `details` for validation.
- `request_id` for support.
- `retryable` as advice, though the client should still classify by status.
- Use status codes honestly: 400 invalid, 401 unauthenticated, 403 forbidden, 404 missing, 409 conflict, 422 semantic, 429 limited, 5xx server.

An API that returns 200 with `{"success": false}` makes every client write the same fragile parsing.

## Idempotency in the contract

- Writes accept an `Idempotency-Key`, with the storage and expiry window documented.
- Repeat with the same key returns the original result.
- Repeat with a different body returns `409`.
- `PUT` and `DELETE` are idempotent by definition; make them so.

Document the window (24 hours, 7 days) because the client needs it to decide when a retry is safe.

## Pagination

Three shapes:

- **Offset**: `?limit=50&offset=100`. Simple, slow at depth, unstable when rows change.
- **Cursor**: `?limit=50&after=eyJ...`. Stable, fast, opaque, the default choice.
- **Keyset**: `?after_id=...&after_time=...`. Cursor by another name, with visible columns.

Document whether the cursor is stable under inserts, and what happens at the end (`next: null`). Never return an unbounded collection.

## Filtering, sorting, and field selection

- Allow only documented filters, validated against an allowlist.
- Document default sort and the tiebreaker, so results are deterministic.
- Support `fields=` when payloads are large, with a documented minimum set.
- Reject unknown parameters rather than ignoring them, so a typo fails loudly.

## Concurrency

- Include a version or ETag on mutable resources.
- Support conditional writes (`If-Match`) and return `409` on mismatch.
- Document the conflict body, so clients can show a meaningful message.

Optimistic concurrency is the default; pessimistic locks leak into API design as timeouts and deadlocks.

## Timeouts, retries, and client behaviour

The contract should say what the server promises and what the client should do:

- Server timeouts per operation.
- Which errors are retryable, and the recommended backoff.
- Whether partial success is possible (batch endpoints), and how it is reported.
- The maximum request size and the maximum page size.

A client that has to guess will guess wrong, at scale.

## Versioning

- Choose one mechanism: URL, header, or additive-only.
- Document the deprecation policy and the sunset headers.
- Never break within a version.
- Publish a changelog with dates.

(Chapter 6 goes deeper on drift and deprecation.)

## Documentation as a test

The best contract is executable:

- An OpenAPI or GraphQL schema, checked in CI.
- Generated client types, so a shape change is a compile error.
- Example requests and responses in the docs, tested against the server.
- A contract test suite that runs against staging.

Documentation that is not tested drifts within a month.

## The contract review questions

- Can a caller retry every write safely?
- Is every list bounded?
- Is every error actionable?
- Is every field's nullability explicit?
- Is there a version of this endpoint that will still work in two years?
- Can a new engineer predict the response shape from the docs alone?

:::practice "Write one contract"
1. Write the OpenAPI fragment for one resource with list, get, create, and update.
2. Define the error body and three error codes.
3. Choose cursor pagination and document the cursor semantics.
4. Add an idempotency key and an ETag to the write.
5. Write the ten questions and check your contract against them.
:::

:::resources
WATCH | API contracts — resources, errors, pagination, and versioning (search: rest api design best practices error handling pagination) | https://www.youtube.com/results?search_query=rest+api+design+best+practices+error+handling+pagination | list the contract sections
READ | the chapter's error shape after the video | — | apply it to one endpoint
:::

:::checklist
- Every endpoint is documented with shapes, errors, and limits.
- The error model is one shape, with stable codes and a request id.
- Every list is bounded, with documented cursor semantics.
- Writes are idempotent, with versions for conflicts.
- The schema is checked in CI and the docs are tested.
