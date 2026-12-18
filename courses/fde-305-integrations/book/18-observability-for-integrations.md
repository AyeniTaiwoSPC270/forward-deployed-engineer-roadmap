# Observability for integrations

> An integration is a chain of systems, and its failures are the failures between them. Observability means knowing which link broke, for whom, and since when.

## The four questions

Every integration must be able to answer:

1. Is the integration healthy right now, for each direction?
2. When it fails, which step failed, and with what error?
3. Which tenant, key, or endpoint is affected?
4. What did the user see, and when?

If a dashboard cannot answer those in under a minute, the on-call engineer is guessing.

## What to instrument

**Requests and calls**

- Count, latency (p50/p95/p99), and status class per endpoint and per vendor.
- Attempts versus final outcomes, to expose retries.
- Timeouts separately from other errors.

**Queues and outboxes**

- Depth, age of oldest item, claims per second.
- Failures by error class, dead letters, replay counts.
- Consumer lag, per queue and per partition.

**Webhooks**

- Received, accepted, rejected (and why), processing failures.
- Lag from receipt to processed.
- Signature failures, which often mean a rotated secret.

**Business outcomes**

- Orders synced, invoices created, records reconciled.
- Unreconciled count and the material difference rate (Chapter 17).

Business metrics are the ones that tell you the integration is doing its job. A green dashboard with zero orders synced is not healthy.

## Correlation across the chain

One user action becomes five calls and a database write. To follow it:

- Generate a request id at the edge, propagate it through every hop.
- Log it in every service, with the vendor's own request id where available.
- Include the id in error responses and support views.
- Keep the id in the outbox row and in the queue message, so asynchronous work is traceable.

Without a correlation id, "the order did not arrive" costs an hour. With one, it costs a minute.

## Logging: structured, scrubbed, bounded

- JSON logs with stable field names: `event`, `integration`, `operation`, `status`, `duration_ms`, `request_id`, `tenant_id`.
- Never log payloads containing personal data, tokens, or card data.
- Redact by field name at the logger, not case by case.
- Sample high-volume success logs; keep all errors.
- Include the vendor's request id, so their support can find the call.

A log line that cannot be filtered is a log line that will not be used.

## Tracing

Distributed traces are the fastest way to see a slow link:

- Instrument outgoing HTTP calls with spans.
- Include queue publish and consume as spans, linked by the message id.
- Record the vendor's server timing headers where provided.
- Look for the span that dominates the duration before optimising anything.

For a small integration, a good correlation id and timing logs may be enough. Add tracing when there are more than three hops.

## Dashboards for a boundary

One page per integration, containing:

- Throughput and error rate, by direction.
- Latency percentiles, with the timeout marked.
- Queue depth and oldest age.
- Webhook receipt and lag.
- Breaker states.
- Unreconciled count and material difference rate.
- Last successful sync per entity, with a time.

A single page that a non-author can read is worth more than five detailed ones nobody opens.

## Health checks that mean something

A `/health` endpoint that returns 200 because the process is alive is not useful. Health should reflect dependencies:

- Can we reach the vendor? (a cheap call, cached)
- Is the queue consumable?
- Is the database writable?

But be careful: a health check that fails on a third-party outage will restart all your instances during that outage. Separate liveness from readiness, and treat third-party degradation as a product state, not a reason to kill pods.

## The user-visible side

Observability is not only for engineers:

- An admin view of integration status per tenant: connected, last sync, errors.
- A user-facing message when a sync is delayed, with the age of the data.
- A support tool that shows one order's journey across systems.

The last one removes the "can you check what happened to order 4412?" ticket, which is otherwise the most expensive kind.

## Retention and cost

- Retain errors for 30–90 days, metrics for a year at reduced resolution, traces for 7 days.
- Sample aggressively on high volume; never sample errors below a floor.
- Review the billing: log volume is a common surprise after a bulk import.

:::practice "Instrument one flow"
1. Add a correlation id at the edge and propagate it to the outbox and queue.
2. Log the five fields for each call, with redaction.
3. Build a one-page dashboard for your integration.
4. Add a support view showing one record's journey.
5. Trigger a failure and find it in under a minute using only the dashboard.
:::

:::resources
WATCH | Observability for integrations — correlation, queues, and business metrics (search: distributed tracing correlation id integration monitoring) | https://www.youtube.com/results?search_query=distributed+tracing+correlation+id+integration+monitoring | list the four questions
READ | OpenTelemetry documentation, "Concepts" | — | map one flow to spans
:::

:::checklist
- The four observability questions are answerable in under a minute.
- Calls, queues, webhooks, and business outcomes are instrumented.
- A correlation id follows one action across every hop.
- Logs are structured, scrubbed, and bounded in volume.
- There is one readable dashboard and a per-record support view.
