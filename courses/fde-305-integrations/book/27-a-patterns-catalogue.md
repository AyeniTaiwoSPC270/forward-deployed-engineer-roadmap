# A patterns catalogue

> The patterns in this book combine. This chapter is the map: which problem each pattern solves, what it costs, and what usually goes wrong with it.

## Delivery patterns

**Webhook with acknowledgement.** The vendor posts, you verify, store, and acknowledge fast. Cost: a public endpoint and a verification secret. Fails when the handler does slow work in the request path.

**Polling with a cursor.** Fetch changes since a token. Cost: latency and quota. Fails when the cursor advances before the data commits, or when equal timestamps loop forever.

**Webhook plus poll.** Events for latency, polling for correctness. Cost: two code paths. Fails when the poll's apply is not idempotent.

**Outbox.** Write the message in the same transaction as the state change, relay it after. Cost: a table and a relay. Fails when the consumer is not idempotent.

**Inbox.** Store inbound events by unique id before processing. Cost: storage and a worker. Fails when the unique id is not stable across redeliveries.

**Batch file with a marker.** Write a file atomically, place a marker, read, validate, import. Cost: a contract and a validation layer. Fails when the reader finds a half-written file, or when the acknowledgement is missing.

## Resilience patterns

**Timeout per phase.** Bounded waiting at connect, headers, and total. Cost: tuning. Fails when there is only a total timeout and a dead host takes 60 seconds.

**Retry with jitter and budget.** Retry only transient failures, capped, spread. Cost: complexity in the client. Fails when three layers each retry, multiplying load.

**Circuit breaker.** Fail fast when a dependency is unhealthy. Cost: state to manage. Fails when no fallback exists, so it only fails faster.

**Bulkhead.** Separate pools and queues per dependency, class, or tenant. Cost: more configuration. Fails when a shared pool is left for "temporary" convenience.

**Load shedding.** Reject low-priority work when saturated. Cost: priority classification. Fails when everything is classified critical.

**Dead letter.** Park messages that cannot succeed, with a reason and a replay. Cost: an operational surface. Fails when nobody watches it.

## Identity patterns

**Authorization code with PKCE.** User delegated access from a native or browser client. Cost: redirect handling. Fails when state is unchecked or the token is stored in the wrong place.

**Client credentials.** Machine-to-machine. Cost: secret management. Fails when one broad credential is reused everywhere.

**Token exchange or act-as.** Service calls a downstream on a user's behalf. Cost: provider support. Fails when the user's identity is lost from the audit trail.

**Per-tenant credentials.** Each customer's tokens stored and refreshed separately. Cost: many credentials to manage. Fails when a revocation is not surfaced to the customer.

## Data patterns

**Canonical model with mappers.** Vendor types stop at the boundary. Cost: mapping code and tests. Fails when the mapper silently defaults a missing value.

**Field-level source of truth.** One system writes each field. Cost: a written table. Fails when nobody writes it, and two systems loop.

**Versioned records.** Compare and set with a version, return a conflict. Cost: a version column and a conflict UI. Fails when the version is not server-issued.

**Tombstones.** Soft delete so deletions propagate. Cost: retention rules. Fails when the purge window is shorter than the offline period.

**Reconciliation report.** Compare counts and totals on a schedule. Cost: a job and an owner. Fails when it compares totals only and hides compensating errors.

## Operations patterns

**Correlation id.** One id follows an action across every hop. Cost: discipline in logging. Fails when a queue message drops it.

**Synthetic check per dependency.** Your own probe, from outside your network. Cost: a small service. Fails when it tests a cached health endpoint rather than a real call.

**Runbook per alert.** Five checks, a fix, an escalation. Cost: writing and keeping it true. Fails when the alert changes and the runbook does not.

**Rehearsed drill.** Kill a dependency, pause the consumer, rotate a key. Cost: an hour a month. Fails when it is never run, and the first attempt is the incident.

**Version gate and kill switch.** Stop a client's traffic or disable a feature without a deploy. Cost: a config surface. Fails when it has never been tested.

## Anti-patterns to recognise

- **Retry without idempotency**: duplicate orders.
- **Acknowledge then process in memory**: silent loss.
- **Shared credential for all tenants**: one leak, total exposure.
- **Trusting presentation order**: out-of-order updates.
- **Totals-only reconciliation**: compensating errors hidden.
- **Alert on everything**: nobody reads any of them.
- **A queue as an event store**: unconsumable history, no replay.
- **"Temporary" manual step**: permanent, undocumented, and a single point of failure.

## Choosing, in one page

Ask three questions of any design:

1. What happens if this call succeeds and the response is lost?
2. What happens if this call is delivered twice?
3. What happens if this dependency is down for an hour?

If all three answers are defined, the pattern is probably right. If any is "it should not happen", the design is a hope.

:::practice "Apply the catalogue"
1. List the patterns your integration currently uses.
2. For each, write its cost and its known failure mode.
3. Ask the three questions of your main write path.
4. Find one anti-pattern in your system and fix it.
5. Add the patterns table to your architecture note.
:::

:::resources
WATCH | Integration patterns in one view — delivery, resilience, identity, data (search: enterprise integration patterns overview catalogue) | https://www.youtube.com/results?search_query=enterprise+integration+patterns+overview+catalogue | list four delivery patterns
READ | the anti-pattern list once more after the video | — | find one in your system
:::

:::checklist
- The patterns in use are listed, each with its cost and failure mode.
- The three failure questions are answered for every write path.
- One anti-pattern has been identified and fixed.
- The catalogue is part of the architecture note, not just a book chapter.
- New engineers can choose a pattern from the map instead of inventing one.
