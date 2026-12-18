# Lab 3 — Joins without the multiplication

**5 hours · 17 hidden tests · pass 70**

## Goal

Write `queries.sql`: six queries across customers, tickets, comments and attachments. One ticket here has three comments and two attachments, so every naive `count(*)` across both joins returns six and fails.

The lab tests whether you can join to-many tables and still count the right thing.

## Required interface

```
submission/queries.sql
```

Seven `-- name: key` markers, one `select` each — same harness as Lab 2. Keys:

| Key | Returns |
|---|---|
| `q1_ticket_customer` | `id`, `title`, `customer_name` for every ticket, by `id` |
| `q2_no_tickets` | `name` of every customer with no tickets, by `name` |
| `q3_message_counts` | `id`, `comments`, `attachments` for every ticket, by `id` |
| `q4_no_comments` | `id` of every ticket with no comments, by `id` |
| `q5_employee_manager` | `employee`, `manager` for every employee, by `employee` |
| `q6_customer_open` | `customer_name`, `ticket_id` for every customer and their open tickets, by `customer_name`, then `ticket_id` |
| `q7_join_vs_where` | same columns as q6, but only customers with at least one open ticket |

## The schema

```sql
customers(id, name)
tickets(id, customer_id, title, status)
comments(id, ticket_id, body)
attachments(id, ticket_id, name)
employees(id, name, manager_id)   -- manager_id may be null
```

Counts are integers, `0` where there are none — not `null`.

## Acceptance criteria

1. q1 is an inner join; every ticket appears once.
2. q2 uses an anti-join and returns one customer.
3. q3 returns the true counts per ticket, not the product of the two joins. Every ticket appears, including those with no comments and no attachments.
4. q4 and q2 use `not exists` or an equivalent that is correct with NULLs.
5. q5 is a self join and the top of the tree appears with a null manager.
6. q6 keeps a customer with no open tickets; q7 does not. The two differ by where the condition lives.
7. No `select *`, and every statement runs.

## Marking

q1 1 · q2 2 · q3 4 · q4 1 · q5 1 · q6 1 · q7 1.

## Hint ladder

1. q2: `left join ... where t.id is null` or `not exists`. Both work; `not in` does not if the column is nullable.
2. q3: aggregate each child table in its own subquery, then left join the results — or use two scalar subqueries. Two joins then `count(distinct ...)` also works.
3. `coalesce(c.n, 0)` turns a missing group into a zero.
4. q5: alias the table twice, `left join employees m on m.id = e.manager_id`.
5. q6: the condition belongs in `on`, not `where`. Put `status = 'open'` in `where` and Delta disappears.
6. q7 is q6 with the condition moved, or an inner join. Both are acceptable; the rows must differ from q6.

## Professional detail

Fan-out is the bug that makes a client's dashboard "sometimes double" and nobody can reproduce it, because the test data has one comment per ticket. The fix in q3 — aggregate before you join — is also the fix that keeps the query fast, because the planner can use an index for the grouped subquery instead of sorting a product. Say that sentence in an interview and it will land.
