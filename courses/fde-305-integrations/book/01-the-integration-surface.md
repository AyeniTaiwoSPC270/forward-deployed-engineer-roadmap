# The integration surface

> Two systems that fail independently will fail at each other. The integration surface is everything that crosses between them, and it is the part of the product that nobody owns until it breaks.

## Four things cross a boundary

Every integration, from a payment provider to a client's ERP, moves four kinds of thing:

- **Identity**: who is calling, on whose behalf, with what rights.
- **Data**: records, fields, units, time zones, currencies, identifiers.
- **Intent**: an instruction to do something, which must happen once and only once.
- **Failure**: timeouts, errors, partial writes, and the question of what actually happened.

Most integrations are built as HTTP calls plus hope. The ones that survive production treat all four explicitly and write down the answer to each.

## The contract, written down

An integration contract is a short document that both sides can sign. It states:

1. The endpoints, their methods, payload shapes, and examples.
2. Authentication and authorisation, including scopes and token lifetimes.
3. The delivery guarantee: at most once, at least once, or something the vendor actually promises.
4. Idempotency: what key identifies a single logical request.
5. Error model: codes, retryability, and the shape of an error body.
6. Rate limits and quotas, with headers.
7. Versioning: how a change is announced and how long an old version lives.
8. Data ownership: who is the source of truth for each field.
9. Support: who to call, when, and with what information.
10. Decommissioning: how the integration is switched off without data loss.

If a vendor cannot answer item 3 or 4, that is a risk you must design around, not a detail to discover later.

## Who is the source of truth

The single most useful question in any integration: for this field, which system wins?

- A customer's email in the CRM and in your app: who is authoritative?
- Stock levels in the warehouse system and in the shop front: who wins?
- An invoice's status in accounting and in the delivery system: who wins?

Without an answer, you build a loop where two systems keep updating each other, and the value oscillates. With an answer, the design is simple: one system writes, the other reads and mirrors.

Write a field-level table. It is the input to conflict policy, sync direction, and reconciliation.

## Synchronous versus asynchronous

The choice shapes everything else.

**Synchronous** means the user waits for the answer. It is simple to reason about and simple to fail: a slow vendor becomes a slow app, and a vendor outage becomes your outage.

**Asynchronous** means you accept the request, queue it, and confirm later. It is resilient and harder: the user needs a status, the queue needs monitoring, and the result arrives out of band.

The rule for client work: use synchronous for reads the user is waiting for, and asynchronous for writes with side effects the user does not need to see immediately. A payment authorisation is synchronous; a data sync is asynchronous nearly always.

## Boundary discipline

An integration should be a module with a narrow interface, not HTTP calls scattered through the codebase:

```text
integrations/
  stripe/
    client.ts        // HTTP, auth, retries, timeouts
    map.ts           // external <-> canonical types
    webhooks.ts      // verification and routing
    errors.ts        // vendor error -> our error model
    index.ts         // the only import the rest of the app uses
```

The rest of the app calls `createCharge()` and never sees a vendor type. When the vendor changes, or the client switches providers, the blast radius is one folder.

This also makes testing possible: the interface is small, so a fake is small.

## The canonical model

Do not let a vendor's schema leak into your domain. Define your own types and map at the boundary:

- Money as integer minor units plus a currency code, never a float.
- Timestamps as UTC ISO 8601, with the source's zone recorded if it matters.
- Identifiers as opaque strings; never assume numeric or sequential.
- Enums as your values, mapped from theirs, with an `unknown` case that does not crash.
- Missing versus null distinguished, because "not provided" and "cleared" are different.

Chapter 5 works through this in detail; it is where most data corruption starts.

## Failure is the design

Assume every call can fail in four ways:

1. **It failed before doing anything** — retry is safe.
2. **It succeeded, and the response was lost** — retry creates a duplicate unless idempotent.
3. **It half-succeeded** — a multi-step operation left partial state.
4. **It failed and will keep failing** — a permanent error, like a validation problem.

Each needs a different response, and the integration must be able to tell them apart. That is why the error model, the idempotency key, and the reconciliation job are not optional extras.

## What the client actually buys

A client does not buy "an API integration". They buy:

- Orders appearing in their system within a minute.
- No duplicate invoices at month end.
- A clear answer when something is stuck.
- Confidence that a vendor outage does not stop the business.
- A way to switch vendors without a rewrite.

Each of those is a design decision on the surface, not an implementation detail.

:::practice "Map one integration"
1. Choose an integration you have built or used. Write the four things that cross.
2. Answer the source-of-truth question for five fields.
3. Classify each operation synchronous or asynchronous, and justify it.
4. Try to fill in the ten-item contract. Note what you cannot answer.
5. Draw the boundary: where does vendor code stop and your domain start?
:::

:::resources
WATCH | The integration surface — contracts, source of truth, and failure (search: api integration design patterns contract idempotency) | https://www.youtube.com/results?search_query=api+integration+design+patterns+contract+idempotency | write the ten contract items
READ | the chapter once more after the video | — | name the source of truth for five fields
:::

:::checklist
- The integration has a written contract covering all ten items.
- Each field has a named source of truth.
- Each operation is deliberately synchronous or asynchronous.
- Vendor code is isolated behind one module interface.
- The error model distinguishes retryable from permanent failures.
