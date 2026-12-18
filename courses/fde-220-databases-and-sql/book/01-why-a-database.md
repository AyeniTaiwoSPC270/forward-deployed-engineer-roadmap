# Chapter 1 — A database is not a file

:::figure
A filing cabinet, four drawers open, one label reading **invoices 2026**. Above it, the same records on a screen.
:::

The first time a client asks you to "just store it in a JSON file", they are not being stupid. For one user, one process, and one machine, a file is genuinely simpler, and it will work for months. The failure is not the file. The failure is that five properties you were getting for free stop being free the moment a second writer appears, and nobody notices until the invoice numbers collide.

This book is about those five properties, and about the language that lets you ask questions of data without writing loops.

## What a file cannot promise

Consider the obvious implementation of "save the ticket": read the whole file, change one record, write the whole file back.

```python
import json, pathlib

path = pathlib.Path("tickets.json")
tickets = json.loads(path.read_text())
tickets.append({"id": len(tickets) + 1, "title": "Printer on fire"})
path.write_text(json.dumps(tickets))
```

Run it once and it is correct. Now answer these:

- **Two requests at once.** Both read the same list, both append, one write wins. A ticket vanishes and nobody gets an error.
- **Power loss mid-write.** The file is truncated at 4,000 bytes. Every ticket is gone, not just the new one.
- **Who is ticket 7?** `len(tickets) + 1` is not an identity, it is a guess. Delete ticket 3, add two tickets, and you have reused 7 for a different record — after some other table has already stored `ticket_id 7` as a foreign key.
- **"All tickets opened last week by ops, newest first."** You write a Python loop, and it is correct, and it is O(n) over the whole file, and it is different in every service that needs it.
- **A partial record.** Nothing stops `{"id": 9, "title": null, "priority": "high"}` from being written. The bug surfaces three weeks later in a report.

A database buys each of those back, and it buys them at the storage engine, not in your application code.

:::box define "ACID, in one line each"
**Atomicity** — a transaction either happens completely or not at all; there is no "half the invoice".
**Consistency** — constraints hold at the end of every transaction; a foreign key does not dangle.
**Isolation** — concurrent transactions do not see each other's half-finished work.
**Durability** — once committed, the data survives a crash, not just a clean shutdown.
:::

You will spend the rest of this course learning what each of those words actually costs, because they are not free either: isolation is a dial with four settings, and durability is a trade you make against write speed.

## A relation is a set, not a list

The relational model is older than SQL and simpler than it. A table is a **set of rows** with the same columns. Two consequences follow, and both are load-bearing:

1. **Rows have no order.** `SELECT * FROM tickets` returns rows in whatever order the storage engine finds convenient. If you need an order, you must ask for it with `ORDER BY`, and the answer must be a total order or the "order" is a coin flip within ties.
2. **Rows are distinct by their key, not by position.** Row 3 in yesterday's result is not row 3 today. Anything that identifies a record must be a value you stored, which is why the next chapter starts with keys.

SQL then adds things a pure relation does not have — duplicates (unless you say `DISTINCT`), `NULL`, and ordering — and each addition is a place where beginners get hurt. `NULL` is not "empty string" or "zero"; it is *unknown*, and it propagates through comparisons in a way that quietly deletes rows from your result.

```sql
SELECT count(*) FROM tickets WHERE assignee = 'ada';   -- 12
SELECT count(*) FROM tickets WHERE assignee <> 'ada';  -- 3, and 40 rows have no assignee
```

The two counts do not add up to the table size, and no error was raised. Chapter 3 is largely about that row.

## Declarative, not procedural

You write:

```sql
SELECT customer_id, count(*) AS open_tickets
FROM tickets
WHERE status = 'open'
GROUP BY customer_id
ORDER BY open_tickets DESC
LIMIT 5;
```

and you do not say how to find the rows, how to group them, or whether to sort in memory. The **planner** decides, using statistics about your data and the indexes you have built. This is the single biggest difference from a Python loop: the same query can be 5 ms or 5 seconds depending on a decision you did not make and can only influence.

That is why chapter 8 exists. An index is not a magic speed button; it is a change to the set of plans available to the planner.

:::practice "Run it, don't read it"
Open a terminal and create a scratch database. SQLite is in the Python standard library, so there is nothing to install:

```bash
python -c "import sqlite3; c=sqlite3.connect('scratch.db'); c.execute('create table t(a int, b text)'); c.commit()"
python -c "import sqlite3; print(sqlite3.connect('scratch.db').execute('select * from t').fetchall())"
```

You now have a database file. Deleting it is a valid way to start over, and you will do that often this term.
:::

## What this course runs on

All practice is **SQLite 3**, because it is bundled with Python, needs no server, and runs on the 4 GB laptop this programme assumes. Where PostgreSQL behaves differently — and it will, on types, on `RETURNING`, on isolation names — the book says so explicitly. Chapter 12 is a table of those differences.

The rule for the whole course: **write SQL you would ship on PostgreSQL, and run it on SQLite.** Do not learn SQLite's quirks as if they were SQL's.

:::box warn "\"It's just a cache\" — no"
Three things are routinely mistaken for a database and then quietly used as one:

**A cache** (Redis, a dict) has no durability guarantee and evicts what it likes. Fine for sessions, fatal for invoices.
**A queue** (SQS, Kafka) is ordered and replayable but not queryable; you cannot ask it for "all unpaid invoices over 30 days" without reading everything.
**A search index** (Elasticsearch) is a copy optimised for text relevance. It is eventually consistent with the truth and must never be the only copy.

If you find yourself adding a second store, the question is always: *which one is the source of truth, and what happens when they disagree?*
:::

## The shape of the term

Two chapters on the model, five on the query language, two on storage and concurrency, two on designing and shipping a schema, and one reference you will keep open. Seven labs: a schema, three query sets, a window-function set, an index exercise, and a transaction exercise. Each lab is a real artefact you can show a client.

By the end you should be able to look at a slow endpoint and say, with evidence, whether the problem is the query, the index, the transaction, or the schema — and that sentence is most of what a database review is.

:::resources
WATCH | Chapter 1 — A database is not a file — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+1+database+file | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You can name the four ACID properties and one cost of each.
- [ ] You can explain why `len(tickets) + 1` is not an id.
- [ ] You know why `WHERE assignee <> 'ada'` can be "wrong" without an error.
- [ ] You have created and queried a SQLite file from a terminal.
- [ ] You can state which of cache, queue and search index may hold the only copy of a record — and why the answer is none of them.
:::
