# Chapter 3 — SELECT, and the order it really runs in

:::figure
A query written on a whiteboard, then the same words re-ordered into seven numbered steps underneath, each with an arrow to the next.
:::

You write a query top to bottom. The database does not read it that way. It evaluates `FROM` first and `LIMIT` last, and almost every "why is this query wrong" question is answered by reciting the real order once.

## The logical order

```
1. FROM / JOIN     build the working set of rows
2. WHERE           drop rows
3. GROUP BY        collapse rows into groups
4. HAVING          drop groups
5. SELECT          compute output columns and aliases
6. DISTINCT        drop duplicate output rows
7. ORDER BY        sort the survivors
8. LIMIT / OFFSET  cut the sorted list
```

Two immediate consequences:

- **An alias defined in `SELECT` cannot be used in `WHERE`.** At step 2 the alias does not exist yet. It *can* be used in `ORDER BY` (step 7), because by then it does.
- **`WHERE` cannot filter on an aggregate.** `WHERE count(*) > 3` is a syntax error in every engine; the count does not exist until step 3. That is what `HAVING` is for.

```sql
select customer_id, count(*) as open_tickets        -- 5
from tickets                                        -- 1
where status = 'open'                               -- 2
group by customer_id                                -- 3
having count(*) > 3                                 -- 4
order by open_tickets desc                          -- 7
limit 10;                                           -- 8
```

## NULL is "unknown", and it spreads

`NULL` is not a value; it is the absence of one. So `assignee = 'ada'` is neither true nor false when the assignee is unknown — it is unknown, and `WHERE` keeps only rows where the condition is **true**.

```sql
-- rows with no assignee disappear from both queries
select count(*) from tickets where assignee = 'ada';
select count(*) from tickets where assignee <> 'ada';

-- this is the one that includes them
select count(*) from tickets where assignee is null;
```

The three-valued logic tables:

| `a = b` | true | false | null |
|---|---|---|---|
| **true** | true | false | null |
| **false** | false | false | null |
| **null** | null | null | null |

`NOT (unknown)` is still unknown. `NULL = NULL` is unknown, not true — which is why `is null` exists as a separate operator.

:::box warn "The `NOT IN` trap"
```sql
-- returns zero rows if any single assignee_id is NULL
select * from customers
where id not in (select assignee_id from tickets);
```
`x NOT IN (1, 2, NULL)` expands to `x <> 1 AND x <> 2 AND x <> NULL`, and the last term is unknown, so the whole thing is never true. Use `NOT EXISTS` instead; it has no such hole and the planner likes it at least as much.
:::

## Making a predicate that is true

`WHERE` is a boolean expression, and you should write it as one:

```sql
select id, title
from tickets
where status = 'open'
  and (assignee_id is null or assignee_id = 7)
  and opened_at >= '2026-05-01T00:00:00Z'
order by opened_at desc, id desc;
```

Note the `order by opened_at desc, id desc`. The second column is not decoration: two tickets opened in the same second have no defined order otherwise, and page 2 of a paginated list can then repeat or skip a row. **Every `ORDER BY` that feeds a `LIMIT` must be a total order.** If you cannot name a tie-breaker, use the primary key.

`LIMIT 10` with no `ORDER BY` is not "the first ten", it is "ten rows, probably the first ones the engine found, possibly different tomorrow". It is legal and it is meaningless.

## The tools you will actually use

```sql
-- pattern matching: % is any run, _ is one character
where title ilike '%printer%'          -- postgres
where lower(title) like '%printer%'    -- portable

-- membership and ranges
where status in ('open', 'waiting')
where priority between 1 and 3         -- inclusive both ends

-- conditional values
select id,
       case when status = 'open' then 'active' else 'closed' end as bucket
from tickets;

-- null-safe fallback
select coalesce(assignee_id, 0) as assignee from tickets;
```

`ILIKE` is PostgreSQL-only; SQLite's `LIKE` is case-insensitive for ASCII by default, which is a difference that will bite you when you move the query. Chapter 12 lists the dialect gaps.

:::practice "Predict, then run"
Against a tickets table with 40 rows, 12 open, 25 with no assignee, predict each count and then check:

```sql
select count(*) from tickets;
select count(*) from tickets where assignee_id is null;
select count(*) from tickets where assignee_id is not null;
select count(*) from tickets where not (assignee_id = 7);
select count(*) from tickets where assignee_id is null or assignee_id = 7;
```

The fourth and fifth do not agree, and the reason is one word long. If you can explain the gap without looking, you have understood this chapter.
:::

## Projection: say what you need

`SELECT *` is a debugging tool, not a shipping habit. It costs transfer, it breaks when a column is added, and it makes `DISTINCT` behave in ways you did not intend. Name the columns. If you are writing an API, name them in the same order every time so the output is stable.

And if you need fewer rows than the table has — that is a `WHERE`. If you need fewer columns than the row has — that is the `SELECT` list. Neither is a place to be lazy at 3 a.m.

:::resources
WATCH | Chapter 3 — SELECT, and the order it really runs in — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+3+select+order+runs | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- [ ] You can recite the logical order of a query without notes.
- [ ] You know why an alias fails in `WHERE` but works in `ORDER BY`.
- [ ] You can explain why `NOT IN` with a nullable subquery returns nothing.
- [ ] Every `LIMIT` you write has a total `ORDER BY` above it.
- [ ] You have replaced a `SELECT *` with a named column list in code you own.
:::
