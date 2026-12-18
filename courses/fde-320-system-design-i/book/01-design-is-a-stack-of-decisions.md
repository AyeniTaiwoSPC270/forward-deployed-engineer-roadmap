# Design is a stack of decisions

> Architecture is not a diagram. It is a set of decisions, each with a reason, a cost, and a date — and the diagram is only the picture someone drew of them afterwards.

## The five decisions

Every system, from a to-do app to a payment network, answers five questions. The answers are the architecture:

1. **What is the unit of work?** A request, a job, an event, a transaction. It determines where consistency starts and ends.
2. **What is the source of truth?** For each fact, which store is authoritative, and who may write it.
3. **What consistency does the reader need?** Strong, read-your-writes, eventual, or "whatever we last saw".
4. **What happens when a component is slow or dead?** Timeout, retry, degrade, queue, or fail.
5. **How does it grow?** Which dimension increases — users, data, requests, tenants — and what breaks first.

Teams that skip these questions still answer them, by accident, in code. The answers are then inconsistent across modules and nobody can explain them.

## Requirements before shapes

A design starts with constraints, not boxes:

- **Functional**: what the system must do, in user terms. A list of five to ten core flows.
- **Non-functional**: latency, availability, durability, consistency, security, cost, team size.
- **Scale**: current numbers, and the number in two years that changes a decision.
- **Constraints**: existing systems, vendor contracts, regulations, the team's skills, the deadline.

A design that ignores the team's skills is a design that will be rewritten. A design that ignores the deadline is a design that will be half-built.

## Numbers make arguments decidable

Every claim in a design review should be a number or a named uncertainty:

- "This list endpoint will be called 40 times per second at peak" beats "high traffic".
- "The read path must be under 200 ms at p95" beats "fast".
- "We can lose one minute of events, not one hour" beats "eventually consistent".

Numbers can be wrong, and being wrong is useful: it produces a correction. Adjectives produce arguments.

## The unit of work

The unit of work is the boundary inside which things happen together or not at all:

- An HTTP request that writes three rows in one transaction.
- A job that processes one order.
- An event that describes one change.
- A batch that commits once at the end.

Choosing it wrong produces two classic failures: transactions that span too much (locks, latency, coupling) and transactions that span too little (partial state, reconciliation).

Rule: make the unit as small as correctness allows, and make each unit idempotent.

## Source of truth

For each entity, name the writer:

- The order service writes orders; the reporting warehouse reads a copy.
- The CRM writes customer contact details; the app reads and caches them.
- The client's ERP writes stock; your app never writes it.

Two writers to one field produce loops, conflicts, and a nightly argument about which number is right. One writer and many readers is boring and correct.

## Consistency is per operation

A system does not have "a consistency model". It has a model per operation:

| Operation | Needs |
|---|---|
| Show my own edit | read-your-writes |
| Show a balance before a withdrawal | strong, serialised |
| Show a feed | eventual, seconds |
| Show a count on a dashboard | eventual, minutes |
| Confirm a payment | strong, durable |

Write the table. It is the input to replica routing, caching, and transaction design.

## Failure is a first-class requirement

Ask, for every dependency: what does the user see when this is slow, wrong, or down?

Three answers are acceptable and one is not:

- **Degrade**: show cached data with its age.
- **Queue**: accept and confirm later.
- **Fail clearly**: a message and a retry.
- **Not acceptable**: an infinite spinner, or data that looks current but is not.

## Growth is a direction, not a number

"Will it scale?" is the wrong question. The right one is: **which dimension grows, and what breaks first?**

- Users × requests per user = QPS.
- Records × size = storage.
- Tenants × isolation = operational complexity.
- Features × teams = coordination cost.

Each has a different first failure and a different fix. Naming the dimension tells you which of the next twenty chapters matters most.

## The decision record

Every significant choice gets a short record:

```text
Title: Use Postgres as the queue for order events
Context: 40 events/s, one consumer, need transactional publish
Decision: table + relay, no broker
Alternatives: SQS (new dependency), Redis (durability questions)
Consequences: one system to operate; revisit above 500 events/s
Date: 2027-09-02
```

Nine lines. In two years, the nine lines save a week of archaeology.

## What good design looks like

- Few moving parts, each with a reason.
- One source of truth per fact.
- Explicit consistency per operation.
- Bounded failure: timeouts, queues, fallbacks.
- Numbers for the load and the limits.
- Decisions recorded, with dates and owners.
- A growth plan with a named next bottleneck.

None of that is clever. All of it is rare, which is why it is worth learning.

:::practice "Answer the five questions"
1. Take a system you know. Write the five decisions as they actually are.
2. Find one fact with two writers and name the correct owner.
3. Write the consistency table for five operations.
4. Name the growth dimension and the first thing that breaks.
5. Write one nine-line decision record.
:::

:::resources
WATCH | Design as a stack of decisions — requirements, truth, and growth (search: system design fundamentals requirements tradeoffs architecture decisions) | https://www.youtube.com/results?search_query=system+design+fundamentals+requirements+tradeoffs+architecture+decisions | write the five questions from memory
READ | the chapter once more after the video | — | name one accidental decision in your code
:::

:::checklist
- The five decisions are written down, not implied by the code.
- Requirements include numbers, constraints, and the team's real capacity.
- Each fact has one named writer.
- Consistency is defined per operation, not per system.
- Every significant choice has a short decision record with a date.
