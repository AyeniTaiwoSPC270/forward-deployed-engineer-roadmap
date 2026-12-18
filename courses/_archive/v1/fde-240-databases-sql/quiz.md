# FDE-240 · Quizzes & Exam

**Rules:** 20 min each, closed book (no docs for `Q1`/`Q2`). `E1` is closed book, on paper, 60 min. Key in `quiz-key.md`.

## `Q1` · Joins and aggregates · 10 pts · W47

10 questions · 1 pt each.

1. What is the difference between `INNER JOIN` and `LEFT JOIN`?
2. This returns fewer rows than expected. Why?
   ```sql
   SELECT c.name, t.id FROM customers c LEFT JOIN tickets t ON t.customer_id = c.id
   WHERE t.status = 'open';
   ```
3. What is the difference between `WHERE` and `HAVING`?
4. `COUNT(*)` vs `COUNT(column)` — when do they differ?
5. Why does `WHERE amount != 100` exclude rows with `amount IS NULL`?
6. What does a `FULL OUTER JOIN` give you that the other joins don't?
7. Write the clause order of a `SELECT` statement as the database executes it (not as written).
8. What does `GROUP BY` do to rows that are not aggregated?
9. Why is `SELECT *` a problem in production queries?
10. What is a self-join for, and give one example from the ticket domain.

## `Q2` · Indexes, plans, transactions · 10 pts · W49

8 questions (1.25 each).

1. What does an index cost you, besides disk space?
2. Why does `WHERE lower(name) = 'sam'` ignore a plain index on `name`, and what fixes it?
3. What does a sequential scan in a plan tell you, and when is it the right choice?
4. What is the difference between a covering index and a normal one?
5. Name the four things that make a query slow in practice.
6. What does a transaction give you that separate statements do not?
7. `READ COMMITTED` vs `SERIALIZABLE` — what changes for a concurrent writer?
8. Two transactions each update a row the other has locked. What happens, and how do you avoid it?

## `E1` · Exam · 20 pts · W49 Sun

60 min, closed book, on paper. A schema is printed at the top of the paper.

1. **(14)** Write 8 queries by hand: a join with an aggregate, a `LEFT JOIN` finding missing rows, a CTE, a window function for running totals, a `GROUP BY ... HAVING`, a subquery, a `NULL`-safe filter, and an upsert or `INSERT ... ON CONFLICT`.
2. **(6)** Given a schema and its 3 slowest queries: say what is wrong with each and what you would change. Naming the index or the modelling problem is required — "optimise it" scores zero.
