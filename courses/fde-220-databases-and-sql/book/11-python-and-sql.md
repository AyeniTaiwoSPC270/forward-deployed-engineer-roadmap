# Chapter 11 — Python, pooling, and the N+1

:::figure
One Python function calling another in a loop, each call opening its own door to the same room.
:::

The database is correct and the query is fast, and the endpoint is still slow. This chapter is about the gap between a good query and a good data-access layer: how Python talks to the database, what the driver does for you, and the one mistake that turns a 5 ms query into 500 round trips.

## sqlite3, properly

```python
import sqlite3

conn = sqlite3.connect("app.db")
conn.row_factory = sqlite3.Row          # rows behave like dicts, not tuples
conn.execute("pragma foreign_keys = on") # per connection, remember chapter 2
conn.execute("pragma journal_mode = wal")

with conn:                               # transaction: commit or rollback
    conn.execute(
        "insert into tickets (customer_id, title) values (?, ?)",
        (customer_id, title),
    )
```

That `with conn:` is a transaction context, not a file close — the connection stays open. Read it as "commit on success, rollback on exception". If you never use it, sqlite3's default isolation (implicit `BEGIN` before DML, autocommit otherwise) will surprise you in a way that produces half-written fixtures.

`sqlite3.Row` gives `row["title"]` and `dict(row)`. Without it you get bare tuples, and a query whose column order changes silently changes the meaning of `row[2]` in six call sites.

## Parameter binding is not optional

```python
# wrong: injection, and it breaks on any title with an apostrophe
cur = conn.execute(f"select * from tickets where title = '{title}'")

# right
cur = conn.execute("select * from tickets where title = ?", (title,))
```

The driver sends the SQL and the values separately, so a value can never be parsed as SQL. This is not only a security measure — it is also the only way `O'Brien` works.

One thing binding cannot do is parameterise an **identifier** (a table or column name). If you genuinely need a dynamic column for sorting, choose from an allow-list:

```python
SORTABLE = {"created_at", "priority", "title"}
column = sort if sort in SORTABLE else "created_at"
sql = f"select * from tickets order by {column} desc"
```

The `f-string` is safe here because the value came from a set you wrote, not from the client.

## The N+1, and how it is born

```python
tickets = conn.execute("select * from tickets where status = 'open'").fetchall()
for t in tickets:
    t["customer"] = conn.execute(
        "select name from customers where id = ?", (t["customer_id"],)
    ).fetchone()
```

One query for the tickets, then one per ticket. With 20 tickets that is 21 queries and nobody notices. With 2,000 open tickets it is 2,001 queries, each with network latency, and the endpoint takes 40 seconds. This is **N+1**, and it is the most common performance defect in application code — in ORMs it is the default behaviour of lazy loading.

The fix is always the same idea: fetch the set you need in one query.

```python
tickets = conn.execute(
    "select t.*, c.name as customer_name"
    " from tickets t join customers c on c.id = t.customer_id"
    " where t.status = 'open'"
).fetchall()
```

Or, when the relationship is one-to-many and a join would fan out (chapter 4): fetch parents, fetch children with `where ticket_id in (...)`, then group in Python.

```python
ids = [t["id"] for t in tickets]
placeholders = ",".join("?" * len(ids))
comments = conn.execute(
    f"select * from comments where ticket_id in ({placeholders})", ids
).fetchall()
by_ticket = {}
for c in comments:
    by_ticket.setdefault(c["ticket_id"], []).append(c)
```

Two queries regardless of N. Note the `placeholders` string is built from `?` characters, not from data, so this is still fully parameterised. SQLite's default limit is 999 bound parameters per statement; batched `in` lists need chunking above that, and Postgres has the same class of limit (65,535).

## Pooling, and why a pool is not a cache

Opening a connection costs a TCP handshake, authentication, and (in Postgres) a backend process — tens of milliseconds. A **pool** keeps a fixed number of connections open and hands them out one request at a time.

```python
# sqlalchemy example; the shape is the same in every driver
engine = create_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=5,
    pool_pre_ping=True,     # discard dead connections after a network blip
    pool_recycle=1800,      # avoid server-side idle timeouts
)
```

Two rules:

1. **Create the engine once per process**, at startup, and dispose it at shutdown. Creating one per request leaks a pool per request (FDE-215, chapter 5, had exactly this bug).
2. **Size the pool to the database, not to your ambition.** `pool_size × replicas` must stay under the server's `max_connections`. Ten replicas with a pool of 20 is 200 connections; the default Postgres limit is 100, and the failure mode is "the app worked in staging and cannot connect in production".

A pool does not make queries faster. It makes connection *setup* disappear from the request path, which is a different and smaller win.

## Repository boundary

Keep SQL in one layer, not scattered through handlers:

```python
class TicketRepo:
    def __init__(self, conn):
        self.conn = conn

    def open_for_customer(self, customer_id: int) -> list[dict]:
        rows = self.conn.execute(
            "select id, title, priority from tickets"
            " where customer_id = ? and status = 'open'"
            " order by priority, created_at desc",
            (customer_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def add(self, customer_id: int, title: str) -> int:
        with self.conn:
            cur = self.conn.execute(
                "insert into tickets (customer_id, title) values (?, ?)",
                (customer_id, title),
            )
        return cur.lastrowid
```

Why it is worth the class: the query is testable without HTTP, the transaction boundary is in one place, and when the N+1 appears you have one file to look in instead of twelve handlers.

:::box warn "Never build SQL with `%` or `format`"
```python
conn.execute("select * from t where name like '%%%s%%'" % name)   # injection
conn.execute("select * from t where name like ?", (f"%{name}%",)) # correct
```
The wildcard belongs in the *value*, not in the SQL string. This is also the only way `%` in a user's search term does not become a wildcard.
:::

:::practice "Count the queries"
Take any code you have written that loops over database rows and makes a call inside the loop. Add a counter around the execute call and print it. Then rewrite with a join or a batched `in`, and print the count again. Two numbers, one line of output — that is the entire performance review, and it takes ten minutes.
:::

:::resources
WATCH | Chapter 11 — Python, pooling, and the N+1 — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+11+python+pooling+n+1 | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] Every query you write binds its values with `?` or `%s`, never an f-string.
- [ ] You know binding cannot parameterise a table or column name, and you use an allow-list.
- [ ] You can spot an N+1 by reading a loop that contains an `execute`.
- [ ] You batch `in` lists and know about the 999-parameter limit.
- [ ] Your engine or connection pool is created once, sized against `max_connections`.
- [ ] Your SQL lives in a repository, not in request handlers.
:::
