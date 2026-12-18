# Chapter 6 — Subqueries, CTEs, and set logic

:::figure
A query inside a rounded box inside another query; beside it, the same box lifted out and named `recent`.
:::

A subquery is a query used as a value, a table, or a test. A CTE (`with ... as (...)`) is a subquery with a name. The name is the point: it lets you build a query in layers you can read, test and explain, instead of one nested expression you can only hope about.

## Three places a subquery can sit

**As a scalar value** — must return exactly one row and one column:

```sql
select c.id, c.name,
       (select count(*) from tickets t where t.customer_id = c.id) as open_tickets
from customers c
order by open_tickets desc
limit 10;
```

This is the clearest way to add one or two counters, and the planner usually turns it into a join. It becomes a disaster when run per row against a huge table without an index on `tickets.customer_id` — which is chapter 8's subject.

**As a table** — in `FROM`, and it must be aliased:

```sql
select status, avg(n) as avg_per_customer
from (
  select customer_id, status, count(*) as n
  from tickets
  group by customer_id, status
) per_customer
group by status;
```

**As a test** — `in`, `exists`, `not exists`, `any`, `all`:

```sql
select c.* from customers c
where exists (select 1 from tickets t where t.customer_id = c.id);
```

`select 1` is the convention: the engine does not care what you select in an `EXISTS`, only whether a row is there.

## Set operators

```sql
select email from customers
union                -- distinct rows from both sides
select email from leads;

select email from customers
union all            -- every row from both sides, duplicates kept
select email from leads;

select id from tickets
intersect
select ticket_id from watchers;

select id from tickets
except                    -- oracle: minus
select ticket_id from watchers;
```

`UNION` sorts and de-duplicates; `UNION ALL` does not. For large sets, `UNION ALL` is dramatically cheaper, and if you know the sides are disjoint, using `UNION` is paying for a guarantee you already have. Column names come from the first branch; column *order* is positional, so a mismatch in the second branch is a silent data corruption rather than an error. Write the columns explicitly.

## CTEs: name the layers

```sql
with open_tickets as (
    select id, customer_id, opened_at
    from tickets
    where status = 'open'
),
per_customer as (
    select customer_id, count(*) as n, min(opened_at) as oldest
    from open_tickets
    group by customer_id
)
select c.name, p.n, p.oldest
from per_customer p
join customers c on c.id = p.customer_id
where p.n >= 3
order by p.n desc;
```

Three properties worth knowing:

1. **Readability.** Each CTE is one idea, and you can run any of them alone by copying it out and changing the final `select`. That is how you debug a query of this shape.
2. **Reuse.** A CTE referenced twice is written once. Behaviour differs: PostgreSQL 12+ inlines CTEs that are not recursive and have no side effects, unless you say `materialized`. SQLite may or may not materialise. Do not assume a CTE is a temporary table; if you need that guarantee, use one.
3. **Recursion.** `with recursive` is how SQL walks a tree — an org chart, a category hierarchy, a bill of materials.

```sql
with recursive chain as (
    select id, manager_id, 1 as depth
    from employees
    where id = 7
    union all
    select e.id, e.manager_id, c.depth + 1
    from employees e
    join chain c on e.id = c.manager_id
)
select * from chain order by depth;
```

The recursive branch joins the CTE to the table and must terminate. A cycle in the data turns this into an infinite loop; carry a visited path or a depth cap, and know that "the data has no cycles" is an assumption, not a constraint.

## Which shape should I use?

| Need | Shape |
|---|---|
| One counter per row | scalar subquery, or a pre-aggregated left join |
| Existence test | `exists` / `not exists` |
| Filter on an aggregate | `having` |
| Multi-step logic you must debug | CTEs |
| Combine two independent result sets | `union all` / `except` |
| Walk a hierarchy | `with recursive` |

And one anti-pattern: a `select` in the `select` list that returns more than one row. Postgres raises; SQLite takes the first row and says nothing. If the subquery can return two rows, it is a bug dressed as a scalar.

:::box warn "Correlated subquery, no index"
```sql
select c.id,
       (select count(*) from tickets t where t.customer_id = c.id) as n
from customers c;
```
For 50,000 customers this is 50,000 lookups. With an index on `tickets(customer_id)` each is a few microseconds; without one each is a full scan, and the query goes from 200 ms to four minutes. The query text is identical in both cases — which is why the next part of the book exists.
:::

:::practice "Rewrite it three ways"
Take this and write it as (a) a scalar subquery, (b) a pre-aggregated left join, (c) a CTE:

> For every customer, their name and the number of tickets they opened in May 2026, including customers with zero.

Run all three on a fixture with 5 customers and 12 tickets. They must return the same rows in the same order. Then decide which one you would put in code review, and say why in one sentence.
:::

:::resources
WATCH | Chapter 6 — Subqueries, CTEs, and set logic — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+6+subqueries+ctes+set+logic | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You know the three positions a subquery can occupy and what each must return.
- [ ] You can explain `union` versus `union all` in cost terms.
- [ ] You have debugged a CTE by running one branch alone.
- [ ] You know a recursive CTE must terminate and what happens if the data cycles.
- [ ] You have caught (or written) a scalar subquery that could return two rows.
:::
