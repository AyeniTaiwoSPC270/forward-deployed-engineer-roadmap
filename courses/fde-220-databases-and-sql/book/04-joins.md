# Chapter 4 — Joins, and what they multiply

:::figure
Two columns of names on cards, being paired off; one card on the left left standing alone, one on the right matching three.
:::

A join is a multiplication with a filter, and the multiplication comes first. If you remember only that, you will avoid the classic disaster: a query that returns the right rows *and* three times too many of them, so the total on the invoice is wrong by a factor nobody notices until finance does.

## The four joins, honestly

```sql
-- inner: only rows that match on both sides
select t.id, c.name
from tickets t
join customers c on c.id = t.customer_id;

-- left: every ticket, matched customer or not
select t.id, c.name
from tickets t
left join customers c on c.id = t.customer_id;

-- right: the same, mirrored (rarely used; rewrite as left)
select t.id, c.name
from customers c
right join tickets t on t.customer_id = c.id;

-- full: everything from both sides, matched where possible
select t.id, c.name
from tickets t
full join customers c on c.id = t.customer_id;
```

SQLite did not support `RIGHT`/`FULL JOIN` until 3.39, and MySQL has no `FULL JOIN` at all. This is a good reason to prefer a consistent habit: **left join, always, with the optional table on the right of the word.** Then a reader always knows which side is allowed to be missing.

The `on` clause is the matching rule. The `where` clause is a filter applied *after* the join. Putting a condition on the right-hand table in `WHERE` silently turns your left join into an inner join:

```sql
-- left join, then filter: drops unmatched tickets
select t.id, c.name
from tickets t
left join customers c on c.id = t.customer_id
where c.region = 'eu';

-- left join with the condition in the ON clause: keeps unmatched tickets
select t.id, c.name
from tickets t
left join customers c on c.id = t.customer_id and c.region = 'eu';
```

Read those twice. It is the most common join bug in production code, and the two queries differ by one keyword and a factor of the row count.

## Fan-out: the multiplication you did not ask for

Two tables, one ticket, many comments:

```sql
select t.id, count(*) as comment_count
from tickets t
join comments c on c.ticket_id = t.id
group by t.id;
```

Correct. Now add a second one-to-many table:

```sql
select t.id, count(*) as n
from tickets t
join comments c on c.ticket_id = t.id
join attachments a on a.ticket_id = t.id   -- BOOM
group by t.id;
```

With 3 comments and 2 attachments, each ticket contributes 6 rows, so `n` is 6 — not 3 comments, not 2 attachments, and not 5. This is **fan-out**, and it is invisible in small fixtures.

Three fixes, in order of preference:

```sql
-- 1. count distinct keys (simple, slower, correct)
select t.id, count(distinct c.id) as comments, count(distinct a.id) as attachments
from tickets t
left join comments c on c.ticket_id = t.id
left join attachments a on a.ticket_id = t.id
group by t.id;

-- 2. aggregate before joining (fast, and the shape you should reach for)
select t.id, coalesce(c.n, 0) as comments, coalesce(a.n, 0) as attachments
from tickets t
left join (select ticket_id, count(*) as n from comments group by ticket_id) c
       on c.ticket_id = t.id
left join (select ticket_id, count(*) as n from attachments group by ticket_id) a
       on a.ticket_id = t.id;

-- 3. separate scalar subqueries (clearest for two or three counters)
select t.id,
       (select count(*) from comments c where c.ticket_id = t.id)    as comments,
       (select count(*) from attachments a where a.ticket_id = t.id) as attachments
from tickets t;
```

The `sum()` version of fan-out is worse than the count version, because it silently inflates money:

```sql
-- invoice total is multiplied by the number of line items
select i.id, sum(p.amount_cents) as paid
from invoices i
join payments p on p.invoice_id = i.id
join invoice_lines l on l.invoice_id = i.id
group by i.id;
```

If a client ever tells you "the totals are sometimes exactly double", this is the query.

## Self joins

A table can join to itself, and it needs aliases to do it:

```sql
-- employees and their managers
select e.name as employee, m.name as manager
from employees e
left join employees m on m.id = e.manager_id;

-- pairs of tickets opened on the same day by different customers
select a.id, b.id
from tickets a
join tickets b on date(a.opened_at) = date(b.opened_at) and a.id < b.id;
```

The `a.id < b.id` is doing real work: without it you get each pair twice and every row paired with itself. When a self join returns roughly double what you expected, look for the missing inequality.

## Anti-joins: rows without a match

"Customers who have never opened a ticket." Three ways, one clear winner:

```sql
-- 1. NOT EXISTS — correct with NULLs, usually well optimised
select c.* from customers c
where not exists (select 1 from tickets t where t.customer_id = c.id);

-- 2. LEFT JOIN ... IS NULL — also correct, more typing
select c.* from customers c
left join tickets t on t.customer_id = c.id
where t.id is null;

-- 3. NOT IN — broken if the subquery can return NULL
select c.* from customers c
where c.id not in (select customer_id from tickets);
```

Option 3 is not "slower"; it is *wrong* when `tickets.customer_id` is nullable, because `NOT IN` with a NULL in the list is never true. Use `NOT EXISTS`.

:::practice "Find the fan-out"
Create a scratch database with one ticket, 3 comments and 2 attachments, then run the broken query above and the three fixes. Confirm the broken one returns 6 for both counters and nothing about the output tells you it is wrong. Write one sentence on how you would have caught it in code review.
:::

## Join order is the planner's problem, not yours

You may write `from a join b` and the engine may read `b` first. That is fine — the planner has statistics you do not. What you control is **what is available to it**: an index on the join column (chapter 8), a `WHERE` clause it can push down, and a query whose shape it can reason about.

Two habits that help it: filter early (a `WHERE` on a large table before the join, not after), and prefer `EXISTS`/`IN` with a subquery to a join followed by `DISTINCT` when you only need existence.

:::resources
WATCH | Chapter 4 — Joins, and what they multiply — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+4+joins+they+multiply | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You can state the difference between a condition in `ON` and one in `WHERE` for a left join.
- [ ] You can explain fan-out and name the two-table case that doubles a money total.
- [ ] You use `NOT EXISTS` rather than `NOT IN` for anti-joins.
- [ ] Every self join you write has the inequality that prevents duplicates.
- [ ] You count with `count(distinct ...)` or pre-aggregation, never `count(*)` across two one-to-many joins.
:::
