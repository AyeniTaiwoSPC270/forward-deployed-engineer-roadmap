# Chapter 10 — Schema design that survives change

:::figure
Two floor plans of the same building: one with a wall that can be removed, one with the wall poured in concrete and a service running through it.
:::

A schema outlives the code that created it. The service will be rewritten, the framework replaced, the team changed; the `invoices` table will still have the same rows in five years, and someone will still be reading a column you added in a hurry. Design for the reader you will never meet.

## Normalise until it hurts, then stop

The first three normal forms, in working language:

1. **1NF** — one value per cell. No `tags = "a,b,c"` columns, no repeating `phone1, phone2, phone3`.
2. **2NF** — every non-key column depends on the whole key. Matters for composite keys: a `customer_name` in an `order_lines` table depends on the order, not the line.
3. **3NF** — no column depends on another non-key column. `city` and `postcode` in a `customers` table are fine; `city` derived from `postcode` is a future inconsistency.

The failure 1NF prevents is the one you will actually meet: a comma-separated list that someone filters with `like '%urgent%'`, which matches `not-urgent`, and which cannot be indexed. If you need a list, it is a child table. If you need it for search, it is a separate index, not the source of truth.

Denormalise deliberately, when a measured query needs it, and write down what keeps the copy in sync. "We duplicated `customer_name` onto invoices because invoices are immutable" is a design. "We duplicated it because joins were slow on 300 rows" is a mistake you will maintain forever.

## Cardinality is the design

Before writing DDL, answer for each pair of entities: one-to-one, one-to-many, or many-to-many?

- **One-to-many** — the foreign key goes on the *many* side. A customer has many tickets, so `tickets.customer_id`.
- **Many-to-many** — a join table with a composite primary key, and usually its own attributes: `ticket_watchers(ticket_id, user_id, added_at)` with `primary key (ticket_id, user_id)`.
- **One-to-one** — a unique foreign key, or the same table. Ask why it is separate; often the answer is "large optional blob" or "different access pattern", and both are legitimate.

Getting cardinality wrong is expensive because it is structural: a `customer_id` on the wrong side means a migration, a backfill, and a compatibility window.

## The columns every table should consider

```sql
create table tickets (
  id           integer primary key,
  -- business columns...
  created_at   text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
  updated_at   text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
  deleted_at   text
);
```

- **`created_at`** — non-negotiable. You will need "when did this start" for every incident review.
- **`updated_at`** — maintained by the application or a trigger. Useful for cache invalidation and for spotting rows that changed unexpectedly.
- **`deleted_at`** — soft delete, only if the product needs undo or audit. Otherwise delete, and keep an audit table. A soft delete that every query forgets to filter is a data leak.
- **`version`** — for optimistic concurrency (chapter 9).

Timestamps in UTC, stored as `timestamptz` in Postgres. Local time is a display concern, and storing it is how you get a report that is wrong twice a year.

:::box warn "Enums: check, lookup table, or native type"
Three options, three trade-offs.

**`check (status in (...))`** — cheap, but changing the list means an `ALTER TABLE` and a deploy.
**Lookup table** (`statuses(id, label)`) — flexible, joins everywhere, and easy for someone to insert a status your code does not handle.
**Native `enum`** (Postgres) — type-safe, but adding a value is a migration and removing one is painful.

Default to a check constraint for small, stable sets; a lookup table when the client's ops team needs to edit the list; a native enum almost never.
:::

## JSON columns: a tool with a blast radius

`jsonb` in Postgres is genuinely useful for data whose shape you do not control — a webhook payload, a per-integration config blob. It is a bad home for data you query, filter or constrain.

The test: **if you would put it in a `WHERE` clause, it is a column.** A JSON field you filter on needs an expression index, cannot have a foreign key, and cannot be validated by the database. Keep the payload for audit and pull the fields you actually use into columns.

## Migrations: expand, then contract

A migration that renames a column breaks every running instance the moment it deploys. The safe pattern for a live system is three deploys:

1. **Expand** — add the new column, nullable, and write to both from the application.
2. **Backfill** — copy old rows in batches, then add the constraint.
3. **Contract** — stop writing the old column, then drop it in a later deploy.

This costs three deploys and zero downtime. The alternative — one migration, one deploy, one outage — is the story behind most "we rolled back and the data was inconsistent" incidents.

Rules that keep migrations boring:

- One logical change per migration file, named with a timestamp.
- Forward-only, with a written rollback plan. A `down` script nobody tested is a wish.
- Never `drop` in the same migration that stops using a column.
- Backfill in batches (`where id between ...`), not one `update` over two million rows holding locks.
- Test the migration against a copy of production data, not an empty database. Empty databases accept anything.

## A schema worth stealing

```sql
create table customers (
  id         integer primary key,
  name       text not null,
  email      text not null unique,
  created_at text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

create table tickets (
  id          integer primary key,
  customer_id integer not null references customers(id) on delete restrict,
  title       text not null check (length(title) between 3 and 200),
  status      text not null default 'open'
              check (status in ('open', 'waiting', 'closed')),
  priority    integer not null default 2 check (priority between 1 and 3),
  created_at  text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
  updated_at  text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
  deleted_at  text
);

create table ticket_events (
  id          integer primary key,
  ticket_id   integer not null references tickets(id) on delete cascade,
  kind        text not null check (kind in ('created', 'status', 'comment', 'assigned')),
  payload     text,
  actor_id    integer references users(id) on delete set null,
  created_at  text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

create index ix_tickets_customer_status on tickets(customer_id, status);
create index ix_events_ticket_created on ticket_events(ticket_id, created_at desc);
```

Note the shape: an events table rather than a mutable history column. The current status is a column for fast reads, and the history is append-only. When the client asks "who changed this and when", the answer exists and is not reconstructed from logs.

:::practice "Design before you build"
Take a feature you have built or want to build. Write the entity list, the cardinality between each pair, then the DDL with constraints. Then answer, in writing: what happens on delete, what must be unique, what is the natural key, and which column will someone want in eighteen months that you are not adding now. The last question is the one that separates a schema from a guess.
:::

:::resources
WATCH | Chapter 10 — Schema design that survives change — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+10+schema+design+survives+change | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] Every table is in 1NF — no comma-separated lists, no `phone1..3`.
- [ ] You can state the cardinality of every relationship you designed.
- [ ] Each table has `created_at`, and a deliberate decision about soft delete.
- [ ] You know which of your JSON columns are queried, and you have promoted those fields.
- [ ] You have written a migration as expand → backfill → contract at least once.
- [ ] You have a real rollback plan that is not "restore the backup".
:::
