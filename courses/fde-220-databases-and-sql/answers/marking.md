# FDE-220 Marking Guide

**100 marks · pass 70 · two hours · closed book**

## Before you start

Mark one question at a time across all scripts. This paper has many "state the exact rows" answers, and marking them together keeps the tie-break penalties consistent.

Two principles:

- **A right answer with no reasoning gets the answer marks, not the reasoning marks.** Section B asks for rows; section C asks for causes.
- **A right cause with wrong code gets most of the marks.** A candidate who names the lost update but writes a `select ... for update` in the wrong place still understood the defect.

## Section A (25)

| Q | Full | Half | Nothing |
|---|---|---|---|
| A1 | all three counts, plus a real overstated metric | two counts correct | "count(col) is faster" |
| A2 | `WHERE` after join; condition into `ON` | says "left join acts like inner", no fix | "left join is broken" |
| A3 | names fan-out + two fixes | one fix | "count is wrong, use distinct" without mechanism |
| A4 | full logical order; alias created at `SELECT` | order right, reason vague | "SQL is weird" |
| A5 | (i) yes (ii) no (iii) yes, with prefix reasoning | gets two of three | "indexes always help" |
| A6 | function defeats index; half-open range | names the function, no rewrite | "add an index on date(opened_at)" |
| A7 | lost update + read committed + two fixes | one fix | "use a transaction" alone |
| A8 | N+1, 51, join or batched `in` | names it, no number | "use a join" without naming N+1 |

A2: the phrase "left join with a WHERE on the right table is an inner join" is the answer. Award 3 only if the fix is shown.

A7: `serializable` is an acceptable second fix, but only if the candidate says the application must retry the serialization failure. Without the retry, half marks.

A8: accept 50 + 1 or 51. Do not accept 50.

## Section B (25)

Mark cell by cell, but award the ordering marks separately from the row marks. A candidate with the right rows in the wrong order keeps the row marks and loses the ordering marks.

- **B1**: rows (1,2), (2,1), (3,1). `GROUP BY customer_id` over five open tickets. A candidate who counts all six tickets has filtered in `HAVING`; −4.
- **B2**: Acme 2, Beta 2, Delta 0, Gamma 2. Delta must be present with **0**, not 1 and not absent. Absent means the candidate used an inner join: −4. Present with 1 means `count(*)`: −2.
- **B3**: (a) five rows including `Delta NULL`; (b) four rows. A candidate who produces identical results for both has not understood `ON` vs `WHERE`, and loses 4 of the 6.
- **B4**: (a) yes, (b) no, (c) `2` then `1`. The common error is saying "yes, and it sorts" — `opened_at` is already the third key, so descending a range is free. −2 for that.

## Section C (25)

| Q | Defect | Symptom | Fix |
|---|---|---|---|
| C1 | `NOT IN` with NULL | empty list | `NOT EXISTS` |
| C2 | fan-out double counting | totals 2×/3× | pre-aggregate one side |
| C3 | N+1 | latency grows with rows | join or batched `in` |
| C4 | nullable/ununique number, no FK, float money, unconstrained status | bad data accepted | DDL with constraints |

C1: the explanation must mention that `x <> NULL` is unknown. "It doesn't work with nulls" without the mechanism is 2 of 6.

C2: a candidate who "fixes" it with `sum(distinct p.amount_cents)` is wrong — two genuine payments of the same amount collapse. Give 2 of 6 and explain why.

C3: accept a Django/SQLAlchemy `select_related`/`joinedload` answer if the candidate names the mechanism.

C4: four defects, any three scored. Award 0 for a rewrite that keeps `amount real`.

## Section D (25)

### D1 (9)

| Element | Marks |
|---|---|
| `customers` on the left of a left join | 2 |
| `count(t.id)` for total | 2 |
| `count(case when status = 'open' ...)` | 2 |
| `max(case when status = 'open' ...)` | 1 |
| group by id **and** name | 1 |
| order by total desc, name | 1 |

`count(*)` instead of `count(t.id)` costs 2: it reports 1 ticket for a customer with none. `sum(case ...)` instead of `count` is also correct; award full.

### D2 (9)

| Element | Marks |
|---|---|
| q1 `(customer_id, status, opened_at)` | 3 |
| q2 `(assignee_id, status)` | 3 |
| q3 no plain index, with selectivity reasoning | 3 |

q3: a candidate who writes `create index on tickets(status)` and justifies it by "filters are faster" gets 0 for that third. A candidate who proposes the partial index `where status = 'open'` gets 3 if they mention that it only helps when open is a minority.

Accept a different but defensible column order for q2 (`(status, assignee_id)`) with the same justification.

### D3 (7)

| Element | Marks |
|---|---|
| names lost update / non-atomic check | 2 |
| names the inconsistent state if the charge fails | 2 |
| conditional `update ... where paid + ? <= amount` or equivalent lock | 2 |
| idempotency key or outbox named as still required | 1 |

A candidate who writes `select ... for update` correctly gets the 2 for the fix. A candidate who keeps `stripe.charge` inside the transaction loses the second element and should be told why: a network timeout then leaves the transaction's outcome unknown.

## Bands

| Score | Band | Action |
|---|---|---|
| 85–100 | Distinction | Ready for FDE-225 |
| 70–84 | Merit | Re-read chapters 3–4 and 8; the gaps are usually `ON`/`WHERE` and selectivity |
| 55–69 | Refer | Redo labs 3, 4 and 6, then resit after 48 hours |
| 0–54 | Fail | Re-read the book with the labs open; do not resit immediately |

A Refer on Section C alone means the candidate can write queries but cannot review them, which is the gap that costs a client money. Prescribe a code review of any open-source schema before resitting.

## Feedback worth writing

Two sentences per section: the marks lost most often, and the one thing that was better than expected. "You handled every join correctly except the `ON` versus `WHERE` case" is useful. "Revise joins" is not.
