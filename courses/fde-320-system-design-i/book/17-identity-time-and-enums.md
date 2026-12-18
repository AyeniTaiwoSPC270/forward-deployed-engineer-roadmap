# Identity, time, and enums

> Three quiet decisions that outlive every framework: what an id is, what a timestamp means, and what a status may become.

## Identity

**Auto-increment integers** are simple and give away volume: a competitor can count your orders from a URL. They also complicate sharding and merging.

**UUID v4** is random, safe to expose, and 128 bits. Random order hurts index locality: inserts scatter across the B-tree.

**UUID v7 / ULID** is time-ordered with randomness: index-friendly, safe to expose, sortable. The default choice for new systems.

**Composite keys** (`tenant_id, id`) are useful when ids are only unique per tenant, and they make the tenant part of every lookup.

Rules:

- Ids are opaque strings at the API boundary, whatever the storage.
- Never expose sequential ids for anything a user should not enumerate.
- Never encode meaning in an id (no `user_2027_03_0001`); it becomes wrong.
- Use one id type per entity, everywhere, including events and logs.

## Natural versus surrogate keys

- A natural key is real data: an email, an ISBN, a tax number. It changes, and it is often personal.
- A surrogate key is generated: stable and meaningless.

Use a surrogate primary key, and a unique constraint on the natural key where one exists. Never use an email as a foreign key; people change emails, and the change cascades through history.

## Time

- Store UTC, always. Convert at the edges, for display.
- Store the time zone when local time matters: a booking at 09:00 is local, not UTC.
- Use a type with time zone (`timestamptz`), not a string.
- Distinguish **event time** (when it happened) from **ingest time** (when you learned).
- Store durations in milliseconds as integers.

The three classic bugs: a naive timestamp interpreted as UTC, a DST transition creating a duplicate or missing hour, and a client sending local time without a zone.

## Clocks

- Device and server clocks drift and can be changed by users.
- Do not order events by client time; use a server sequence.
- For causality across services, use a logical clock or the database's commit order.
- For "now" in business rules, use the server's clock, and store which clock decided.

A payment captured "yesterday" according to a phone in the wrong time zone is a reconciliation ticket.

## Enumerations

Statuses look simple and are not:

- `pending → paid → shipped → delivered` with `cancelled` and `refunded` as edges.
- Which transitions are legal, by whom, and under what conditions.

Rules:

- Define the states and the allowed transitions in one place, as data.
- Enforce transitions on the server, in a single function.
- Keep unknown values tolerated in read paths, so a new state does not crash an old client.
- Never delete a state that is in history; mark it deprecated.
- Log every transition with the actor and the reason.

## State machines in the database

```sql
create table order_events (
  id          uuid primary key,
  order_id    uuid not null,
  from_state  text,
  to_state    text not null,
  actor_id    uuid,
  reason      text,
  created_at  timestamptz not null default now()
);
```

The order row holds the current state; the events hold the history. The transition function validates, writes both in one transaction, and is the only writer.

This is the cheapest audit trail and the most useful one during a support call.

## Soft deletes and their cost

- `deleted_at` keeps history and makes undelete possible.
- Every query must filter it; forgetting is a data leak.
- Unique constraints must account for it (partial indexes).
- Personal data must actually be deleted on request, not only flagged.

Use soft delete for business records, hard delete for personal data after the retention period, and a job that enforces both.

## Money, IDs, and units

The unit belongs in the name:

- `amount_minor` plus `currency`, never `amount`.
- `weight_grams`, `duration_ms`, `size_bytes`.
- Store the exponent per currency, and test a zero-decimal one.

Ambiguous units cause integration bugs that are found months later by finance.

## The migration of an id scheme

Changing an id type is one of the hardest migrations:

1. Add the new column, nullable.
2. Dual-write both.
3. Backfill in batches.
4. Switch reads, with a fallback.
5. Switch writes.
6. Drop the old column after a release.

Plan weeks, not hours, and keep the old value for reconciliation. This is why the id decision is worth an hour at the start.

## The review questions

- What is the id type, and is it safe to expose?
- Is every timestamp UTC with a zone where local time matters?
- Are event time and ingest time distinguished?
- Are status transitions defined as data and enforced in one place?
- Are units in every numeric field's name?

:::practice "Audit three decisions"
1. List the id types in your system and their exposure.
2. Find one timestamp that stores local time without a zone.
3. Write your status machine as a list of allowed transitions.
4. Add a transition log with actor and reason.
5. Rename one ambiguous numeric column to include its unit.
:::

:::resources
WATCH | Identity and time in data modelling — UUIDs, UTC, and state machines (search: uuid v7 database id design timestamptz state machine) | https://www.youtube.com/results?search_query=uuid+v7+database+id+design+timestamptz+state+machine | list three time bugs
READ | your schema's id and timestamp columns | — | find one ambiguity
:::

:::checklist
- Ids are opaque, time-ordered where it matters, and safe to expose.
- Timestamps are UTC with an explicit zone where local time matters.
- Every status is a state machine, defined as data and enforced centrally.
- Transitions are logged with actor and reason.
- Every numeric field names its unit.
