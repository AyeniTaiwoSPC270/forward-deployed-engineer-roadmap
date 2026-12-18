# Lab 1 — A schema that refuses bad data

**4 hours · 37 hidden tests · pass 70**

## Goal

Write `schema.sql`: the DDL for a ticketing system that cannot store a ticket with no customer, a status nobody defined, a negative priority, or two customers with the same email. Every rule is enforced by the database, not by the application that happens to be calling it today.

This is the lab you will copy into real projects. Constraints are cheap; the bug they prevent is not.

## Required interface

```
submission/schema.sql
```

The file is executed once against an empty SQLite database with:

```python
conn.executescript(Path("submission/schema.sql").read_text())
```

It must run cleanly, top to bottom, with no output and no errors. It must not contain `pragma foreign_keys` (the harness sets that per connection before running it) and it must not insert data.

## Tables

### `customers`

| Column | Type | Rules |
|---|---|---|
| `id` | integer | primary key |
| `name` | text | not null |
| `email` | text | not null, unique |
| `created_at` | text | not null, default UTC ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ`) |

### `users`

| Column | Type | Rules |
|---|---|---|
| `id` | integer | primary key |
| `name` | text | not null |
| `email` | text | not null, unique |

### `tickets`

| Column | Type | Rules |
|---|---|---|
| `id` | integer | primary key |
| `customer_id` | integer | not null, references `customers(id)`, **on delete restrict** |
| `title` | text | not null, length 3–200 inclusive |
| `status` | text | not null, default `'open'`, one of `open`, `waiting`, `closed` |
| `priority` | integer | not null, default `2`, between 1 and 3 |
| `created_at` | text | not null, default as above |
| `updated_at` | text | not null, default as above |
| `deleted_at` | text | nullable |

### `ticket_events`

| Column | Type | Rules |
|---|---|---|
| `id` | integer | primary key |
| `ticket_id` | integer | not null, references `tickets(id)`, **on delete cascade** |
| `kind` | text | not null, one of `created`, `status`, `comment`, `assigned` |
| `payload` | text | nullable |
| `actor_id` | integer | references `users(id)`, **on delete set null** |
| `created_at` | text | not null, default as above |

## Indexes

Two, with these exact names:

```sql
create index ix_tickets_customer_status on tickets(customer_id, status);
create index ix_events_ticket_created  on ticket_events(ticket_id, created_at desc);
```

The first serves "open tickets for this customer". The second serves "latest events for this ticket". Column order is part of the answer, not a detail.

## Acceptance criteria

1. All four tables exist with exactly the columns above.
2. `not null` is enforced on every column marked not null.
3. A duplicate customer email and a duplicate user email are both refused.
4. `status`, `priority` and `title` length are enforced by `check` constraints.
5. Foreign keys are declared: a ticket for a missing customer is refused; deleting a referenced customer is refused; deleting a ticket deletes its events; deleting a user nulls `actor_id`.
6. Defaults apply when columns are omitted: `status = 'open'`, `priority = 2`, and timestamps match `YYYY-MM-DDTHH:MM:SSZ`.
7. Both indexes exist with the exact names and column order.

## Marking

Tables and columns 20 · not null and defaults 20 · unique and check 25 · foreign keys and delete behaviour 20 · indexes 15.

## Hint ladder

1. SQLite ignores foreign keys unless `pragma foreign_keys = on` — the harness does it, which is why your job is only to declare them correctly.
2. `check (length(title) between 3 and 200)` is one constraint; do not write three.
3. `check (status in ('open', 'waiting', 'closed'))` is valid SQLite and valid Postgres.
4. `on delete restrict` and `on delete no action` are not the same thing in a deferred world; use `restrict`.
5. Order matters: `customers` and `users` before `tickets`, `tickets` before `ticket_events`.
6. Index names are asserted exactly. Copy them from the spec rather than inventing shorter ones.

## Professional detail

Every one of these constraints is a bug report you never receive. The `on delete restrict` on a customer is a product decision (you may not delete a customer who has tickets) expressed where no service can forget it; the `cascade` on events is the opposite decision, and it is safe because an event has no meaning without its ticket. If you can defend both choices, you can defend a schema.
