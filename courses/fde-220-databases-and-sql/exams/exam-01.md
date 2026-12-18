# FDE-220 Examination

**2 hours · 100 marks · pass 70 · closed book**

Answer all four sections. Write SQL as you would ship it: named columns, explicit `order by`, no `select *`.

## Section A — Concepts (25 marks)

**A1 (3).** Explain the difference between `count(*)`, `count(column)` and `count(distinct column)`, and give one reporting question where the wrong choice silently understates a number.

**A2 (3).** A colleague writes:

```sql
select c.name, t.id
from customers c
left join tickets t on t.customer_id = c.id
where t.status = 'open';
```

Customers with no open tickets are missing. Explain why, and state the smallest change that restores them.

**A3 (3).** A ticket has 3 comments and 2 attachments. The query

```sql
select t.id, count(*) from tickets t
join comments c on c.ticket_id = t.id
join attachments a on a.ticket_id = t.id
group by t.id;
```

returns 6 for that ticket. Name the phenomenon and give two different fixes.

**A4 (3).** Why can an alias defined in `SELECT` be used in `ORDER BY` but not in `WHERE`? Answer in terms of the logical order of a query.

**A5 (3).** Given `create index ix on tickets(customer_id, status, opened_at)`, state which of these can use the index, and why:

```sql
-- (i)
select id from tickets where customer_id = 7;
-- (ii)
select id from tickets where status = 'open';
-- (iii)
select id from tickets where customer_id = 7 and status = 'open' and opened_at >= '2026-05-01';
```

**A6 (3).** The query `select * from tickets where date(opened_at) = '2026-05-01'` does not use the index on `opened_at`. Explain why, and rewrite it so that it does.

**A7 (4).** PostgreSQL's default isolation level is read committed. Explain what a lost update is, why read committed permits it, and give two different ways to prevent it.

**A8 (3).** A list endpoint issues one query for 50 tickets and then one query per ticket to fetch each customer. Name the defect, state the number of queries, and describe the fix.

## Section B — Trace (25 marks)

Use this data for every question in this section.

```sql
customers(id, name):      (1,'Acme'), (2,'Beta'), (3,'Gamma'), (4,'Delta')

tickets(id, customer_id, status, priority, opened_at, assignee_id):
  (1, 1, 'open',    3, '2026-05-01', 1)
  (2, 1, 'open',    2, '2026-05-02', null)
  (3, 2, 'closed',  1, '2026-05-03', 2)
  (4, 2, 'open',    2, '2026-05-04', null)
  (5, 3, 'waiting', 3, '2026-05-05', 1)
  (6, 3, 'open',    2, '2026-05-06', 1)

comments: 2 on ticket 1, 1 on ticket 3, 3 on ticket 5.
```

**B1 (6).** Give the exact rows, in order, with their column names:

```sql
select customer_id, count(*) as n
from tickets
where status = 'open'
group by customer_id
order by n desc, customer_id;
```

**B2 (6).** Give the exact rows, in order:

```sql
select c.name, count(t.id) as n
from customers c
left join tickets t on t.customer_id = c.id
group by c.id, c.name
order by c.name;
```

**B3 (6).** These two queries differ by one keyword. Give the rows of each and explain the difference in one sentence.

```sql
-- (a)
select c.name, t.id
from customers c
left join tickets t on t.customer_id = c.id and t.status = 'open'
order by c.name, t.id;

-- (b)
select c.name, t.id
from customers c
left join tickets t on t.customer_id = c.id
where t.status = 'open'
order by c.name, t.id;
```

**B4 (7).** With `create index ix on tickets(customer_id, status, opened_at)`, consider:

```sql
select id from tickets
where customer_id = 1 and status = 'open'
order by opened_at desc
limit 2;
```

(a) Will the planner use `ix`? (b) Will it need a sort? (c) Give the rows returned, in order.

## Section C — Diagnose (25 marks)

For each defect: name it, say what the user observes, and give the corrected version.

**C1 (6).**

```sql
select * from customers
where id not in (select assignee_id from tickets);
```

**C2 (6).**

```sql
select i.id, sum(p.amount_cents) as paid_cents
from invoices i
join payments p    on p.invoice_id = i.id
join invoice_lines l on l.invoice_id = i.id
group by i.id;
```

**C3 (7).**

```python
tickets = db.execute("select * from tickets where status = 'open'").fetchall()
for t in tickets:
    t["customer"] = db.execute(
        "select name from customers where id = ?", (t["customer_id"],)
    ).fetchone()
```

**C4 (6).** A schema:

```sql
create table invoices (
  id integer primary key,
  number text,
  customer_id integer,
  amount real,
  status text
);
```

Name three distinct defects and give the corrected DDL.

## Section D — Build (25 marks)

**D1 (9).** Write one query returning, for every customer: `name`, `total` (all tickets), `open_count`, and `latest_open` (the most recent `opened_at` among open tickets, or NULL). Customers with no tickets must appear. Order by `total` descending, then `name`.

**D2 (9).** For a 2,000,000-row `tickets` table, design indexes for these three queries. State the column order, justify it, and name one cost of each index.

```sql
-- q1
select id from tickets where customer_id = 7 and status = 'open' order by opened_at desc limit 20;
-- q2
select id from tickets where assignee_id = 3 and status = 'waiting';
-- q3
select count(*) from tickets where status = 'open';
```

**D3 (7).** This handler double-charges under load and holds a lock during a network call:

```python
def pay(invoice_id: int, amount_cents: int) -> None:
    inv = db.execute("select amount_cents, paid_cents from invoices where id = ?", (invoice_id,)).fetchone()
    if inv["paid_cents"] + amount_cents > inv["amount_cents"]:
        raise ValueError("overpayment")
    db.execute("update invoices set paid_cents = paid_cents + ? where id = ?", (amount_cents, invoice_id))
    db.commit()
    stripe.charge(invoice_id, amount_cents)
```

Name the two defects and rewrite the function so that the database cannot overpay and the network call is outside the transaction. State what else is now required for correctness.

**End of paper.** Total 100 marks.
