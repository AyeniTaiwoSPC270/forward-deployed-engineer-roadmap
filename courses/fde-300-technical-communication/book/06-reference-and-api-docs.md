# Reference and API documentation

> A reference is done when an integrator can make a call fail on purpose, correctly, from the document alone. Happy paths are the easy half.

## What reference documentation is for

The reader of a reference is not learning. They are looking something up, under time pressure, while their own code is failing. They will read one item, not the page. Every decision should optimise for a reader arriving at a specific anchor from a search result or an error message.

That gives the reference three jobs: **findability** (can they land on the right item), **completeness** (does the item answer the question including the unhappy path), and **consistency** (does every item have the same shape, so the third lookup is faster than the first).

## The anatomy of an endpoint entry

Every endpoint, without exception, in the same order:

1. **One-line purpose**: what it does, and what it changes.
2. **Method and path**: `POST /v1/orders/{id}/cancel`.
3. **Authentication and scopes**: which token, which permission.
4. **Path and query parameters**: name, type, required, constraints, default.
5. **Request body**: schema, required fields, an example that is valid and minimal.
6. **Success response**: status, body, and what is guaranteed.
7. **Error responses**: every code the endpoint can return, with the condition that causes it and what the caller should do.
8. **Side effects**: idempotency, rate limits, what it writes, what it emits.
9. **Example**: a request the reader can paste, and the exact response.

Item 7 is where most references fail. If the document only lists `200 OK`, an integrator who receives a `409` has to open a support ticket, and the document has failed at the exact moment it was needed.

## Errors deserve the most work

Write errors as a table with three columns: code, meaning, action.

| Code | Meaning | What the caller should do |
|---|---|---|
| 400 `invalid_field` | A required field is missing or malformed; `details` names it | Fix the request; do not retry |
| 401 `token_expired` | Access token older than 60 minutes | Refresh the token, retry once |
| 409 `already_cancelled` | The order was cancelled earlier | Treat as success; do not retry |
| 429 `rate_limited` | Over 100 requests/minute for this token | Back off per `Retry-After`, then retry |
| 503 `provider_unavailable` | The downstream provider is down | Retry with exponential backoff up to 5 minutes |

Two properties make an error table useful: the **action** column tells the integrator what to build, and the table distinguishes retryable from non-retryable. Without that, integrators retry everything, which turns a minor provider outage into an outage of their own.

## Request and response examples

Rules that make examples useful rather than decorative:

- **Valid and minimal.** The smallest request that succeeds, so the reader can see what is required as opposed to what is optional.
- **Real values, obviously fake.** `"order_id": "ord_8f3a91"`, not `"order_id": "string"`. Placeholder types hide format requirements.
- **The response that goes with it.** An example request with no matching response is half an example.
- **One example per error you can trigger.** Show a `409` body so the integrator can write the branch before they hit it.

## Reference versus guide

They are different documents and should not be merged:

| Reference | Guide |
|---|---|
| Looked up | Read once |
| Complete, exhaustive | Selective, narrative |
| One item per anchor | One task per page |
| Terse | Explanatory |
| Answers "what does this do" | Answers "how do I do this" |

The guide's job is the first successful integration: authenticate, make one call, see one result, understand the error you hit. The reference's job is the two hundredth integration, at 6 p.m. on a Friday, when the response is unexpected. Both are necessary; a single page doing both is unreadable as either.

## Configuration reference

Every setting gets: name, type, default, required or not, what happens if it is wrong, and whether it can be changed at runtime.

The most valuable line is usually the failure mode: "if `CACHE_TTL` is above 300, stale prices are served and customers are charged the old amount". That sentence has prevented more incidents than any amount of type documentation.

## Generated references, and the gap they leave

Tooling can extract signatures from code, and should: generated signatures never drift. But generation covers items 1, 7, and 8 poorly, because the tool does not know why the endpoint exists, which error the caller should handle, or what breaks at the boundary.

The professional arrangement: generate the mechanical parts, hand-write the purpose, the errors, and the side effects, and keep the hand-written text in the source next to the code so the generation can include it. Then the reference is accurate because it is built, and useful because a human wrote the parts a machine cannot.

## Versioning and change

Document what changes and when. A reference without versioning teaches integrators to fear your releases. Minimum: a changelog with dates, the deprecation policy in one paragraph ("endpoints are supported for 12 months after deprecation; we announce 90 days ahead"), and stable anchors so links from client code and support tickets keep working.

## Documentation for an integration you did not design

Forward deployed work often means documenting a third party's API for the client's own developers. The reference then has a different job: it must state what you verified, how, and what you are assuming.

Add a **"what we tested"** section: "verified on 3 March 2027 against v2.1 of the provider API; the `batch` endpoint is undocumented but works and is used in our integration; treat it as unsupported". That single paragraph prevents a future maintainer from trusting a claim you never made.

## The five-minute integration test

Give the reference to a developer who has not used the API, with a real task ("create an order, then cancel it, then try to cancel it twice"). Time to first successful call, and whether they handled the duplicate correctly, is the quality score. If they needed to ask a question, the answer belongs in the document.

:::practice "Document one endpoint properly"
1. Choose one endpoint from a service you have built or used.
2. Write all nine sections, in order, including every error the endpoint can return.
3. Trigger at least two errors for real, and paste the actual response bodies.
4. Add a "what we tested / what we assume" paragraph.
5. Hand it to someone and ask them to make one call succeed and one fail on purpose, using only the document.
:::

:::resources
WATCH | API reference documentation that integrators actually use (search: API documentation best practices reference guide) | https://www.youtube.com/results?search_query=API+documentation+best+practices+error+codes+reference | list the error codes you are missing
READ | the chapter once more after the video | — | find one endpoint you documented without its failure modes
:::

:::checklist
- Every endpoint has the nine sections, in the same order.
- All error codes are listed with an action for the caller.
- Examples are valid, minimal, and paired with their responses.
- Reference and guide are separate documents.
- A developer completed a real task from the document alone, including a deliberate failure.
