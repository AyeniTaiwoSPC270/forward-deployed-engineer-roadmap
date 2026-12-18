# Sandboxes and test doubles

> A vendor sandbox is a copy of the API with different data, different limits, and occasional bugs of its own. Knowing what it does and does not prove is part of doing the integration well.

## What a sandbox is for

- Learning the API without touching real money or real customers.
- Running end-to-end tests before release.
- Certifying an integration, where the vendor requires it.
- Demonstrating the flow to the client.

What it does not prove: production latency, production rate limits, production data shapes, and production failure modes. It is necessary and never sufficient.

## Sandbox realities

- **Different data**: fixtures that are almost empty, or shaped differently from real accounts.
- **Different limits**: a generous sandbox hides a production quota.
- **Trigger-based events**: some vendors only send webhooks for their own test events, not yours.
- **No isolation between testers**: a shared sandbox may have another team's data.
- **Reset behaviour**: some sandboxes wipe data nightly; some never do.
- **Feature gaps**: newer endpoints may be missing, or behave differently.

Read the vendor's sandbox documentation and write down the gaps. "Works in sandbox" is not a release criterion; "works in sandbox and matches production on the ten behaviours we care about" is.

## Test doubles by layer

- **Stub**: returns a fixed response. Good for mapper tests.
- **Fake**: a small working implementation with programmable failures. Good for integration tests.
- **Spy**: records calls for assertions. Good for "did we call once with the right key".
- **Proxy/recorder**: sits in front of the real API and records traffic for replay. Good for fixtures.

Choose by what you need to prove. Most teams need one fake with programmable failures and one recorder for fixtures.

## Recording real traffic

A recorder in staging (never production, or with data stripped) gives you the most realistic fixtures:

- Record method, path, headers (minus secrets), request body, response, and timing.
- Scrub personal data to synthetic values with the same shape.
- Replay in tests, with the ability to override the response for failures.
- Version the recordings with the vendor's API version.

This is how you keep contract tests realistic without calling the vendor on every build.

## Time and clocks

Vendor APIs often depend on time: token expiry, signature windows, scheduled jobs. Tests need control:

- Inject a clock rather than calling `Date.now()` directly.
- Test a token expiring mid-flow.
- Test a signature timestamp outside the window.
- Test a scheduled job at the boundary of a day, a month, and a leap day.

Time is one of the most common sources of flaky integration tests, and injecting a clock removes it entirely.

## Identifiers and determinism

Random ids make tests non-deterministic:

- Inject id generation, or seed it.
- Use ids in fixed ranges for fixtures, so a test can assert on a specific record.
- Never assert on a generated id's value; assert on the record it refers to.

## Money and rounding

Money needs its own care:

- Use integer minor units everywhere in tests.
- Test a currency with zero decimals (JPY) and one with three (KWD).
- Test rounding at the boundary: 0.005, negative amounts, refunds.
- Test a mismatch between the amount and the currency, and reject it.

The bugs here are found by finance, months later, and they are the most expensive to explain.

## Sandbox certification

Some vendors require certification before production access: a checklist of flows, evidence of idempotency, and a review. Prepare:

- A scripted demo of the ten core flows.
- Evidence of signature verification and idempotency.
- The error-handling matrix.
- A support contact and an escalation path.

Certification is also a useful forcing function: it makes you test the things you would rather skip.

## Local development without the vendor

Developers should not need a live vendor account to work:

- Run the fake locally with a default profile.
- Seed a small dataset that covers the interesting cases.
- Provide a script to switch to the real sandbox for one flow.
- Document the environment variables and the fake's behaviour.

A developer blocked on a vendor account for two days is a process failure, not a vendor failure.

## What to write down

For each integration, a short testing note:

- Which sandbox, with its known gaps.
- Which real behaviours are verified, and how.
- Where the fakes live, and what they can simulate.
- The certification status and evidence.
- The date of the last end-to-end run against the vendor.

That note is what a new engineer reads before touching the boundary.

:::practice "Build a local fake"
1. Record three real responses and scrub them into fixtures.
2. Write a fake with a default profile and a failure profile.
3. Inject a clock and test a token expiring mid-flow.
4. Add money tests for JPY, KWD, and a zero amount.
5. Write the testing note for your integration.
:::

:::resources
WATCH | Sandboxes and test doubles — fakes, fixtures, and what they prove (search: api sandbox testing fakes fixtures contract testing) | https://www.youtube.com/results?search_query=api+sandbox+testing+fakes+fixtures+contract+testing | list three sandbox gaps
READ | your vendor's sandbox documentation | — | note one gap you hit
:::

:::checklist
- The sandbox's gaps are known and written down.
- A programmable fake covers the failure classes, and runs locally.
- Fixtures come from recorded, scrubbed traffic.
- Clocks and ids are injected, so tests are deterministic.
- Money tests cover zero-decimal currencies and rounding.
