-- FDE-220 Lab 1 — reference schema.
-- Runs against an empty SQLite database. No pragmas, no inserts.

create table customers (
    id         integer primary key,
    name       text not null,
    email      text not null unique,
    created_at text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

create table users (
    id    integer primary key,
    name  text not null,
    email text not null unique
);

create table tickets (
    id          integer primary key,
    customer_id integer not null references customers(id) on delete restrict,
    title       text    not null check (length(title) between 3 and 200),
    status      text    not null default 'open'
                        check (status in ('open', 'waiting', 'closed')),
    priority    integer not null default 2 check (priority between 1 and 3),
    created_at  text    not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at  text    not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    deleted_at  text
);

create table ticket_events (
    id         integer primary key,
    ticket_id  integer not null references tickets(id) on delete cascade,
    kind       text    not null check (kind in ('created', 'status', 'comment', 'assigned')),
    payload    text,
    actor_id   integer references users(id) on delete set null,
    created_at text    not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

create index ix_tickets_customer_status on tickets(customer_id, status);
create index ix_events_ticket_created  on ticket_events(ticket_id, created_at desc);
