# Types, time, and money

> Half the data bugs in production are type bugs: a float that should be an integer, a timestamp without a zone, a string that should be an enum. Choose the type deliberately and the bug cannot exist.

## Numbers

**Integer** for counts and identifiers. `bigint` for anything that might exceed 2.1 billion — an id sequence will.

**Numeric/decimal** for money. Never `float`. `0.1 + 0.2 = 0.30000000000000004` in binary floating point, and a cent lost per transaction becomes an audit finding.

```sql
amount_cents bigint NOT NULL CHECK (amount_cents >= 0)   -- or:
amount numeric(12,2) NOT NULL
```

Two conventions: integer minor units (cents) or `numeric` with a fixed scale. Both work; mixing them does not. Pick one per system and name the column so it is obvious (`amount_cents` vs `amount`).

**Float** for measurements where precision is inherently limited: latency, temperature, scores. Never for money, never for equality comparisons.

The classic bugs: integer division (`SELECT 5/2` is 2), implicit casts that truncate, and `SUM` over a float column giving a total that is off by a cent. Cast explicitly and use the right type.

## Text

**`text`** in Postgres, always. `varchar(n)` offers no performance benefit and adds a constraint that will be wrong eventually; a length limit belongs in a `CHECK` if it is a business rule.

**Collation** determines sort order and case sensitivity. A database created with a locale-sensitive collation sorts `a, B, c` differently from one with `C` collation. If you compare strings across systems, be explicit.

**Case-insensitive uniqueness**: a unique index on `lower(email)`.

```sql
CREATE UNIQUE INDEX users_email_lower ON users (lower(email));
```

Without it, `Alice@x.com` and `alice@x.com` both exist, and support spends an afternoon merging accounts.

**Enums**: a `CHECK` constraint or a lookup table beats a native enum type, because enums are painful to alter and impossible to remove a value from.

```sql
status text NOT NULL CHECK (status IN ('draft', 'sent', 'paid', 'void'))
```

## Timestamps

The rule that prevents most incidents: **store `timestamptz`** (timestamp with time zone), which stores UTC and renders in the session's zone. `timestamp` (without) stores a wall clock with no zone, and is right only for future local events (a meeting at 9 a.m. in a specific city) and wrong for almost everything else.

```sql
created_at timestamptz NOT NULL DEFAULT now()
```

Consequences:

- `now()` is the transaction start time; `clock_timestamp()` is the current instant. For an audit column, either is acceptable; be consistent.
- Comparing a `timestamp` to a `timestamptz` casts using the session zone, which is how a report becomes wrong in a different timezone.
- `date` has no timezone. "Today" depends on where you are; compute it explicitly with a zone.

Range queries must be half-open:

```sql
WHERE created_at >= '2027-03-01' AND created_at < '2027-04-01'
```

`BETWEEN` includes both ends, so a timestamp at exactly midnight on the 1st appears in two months. That is a double count in a financial report, and it is invisible until someone reconciles.

## Durations and intervals

Store a duration in a fixed unit — seconds or milliseconds as an integer — not as an interval, if you will compare or aggregate it. Intervals with months are ambiguous (a month is 28–31 days), which makes them unsuitable for arithmetic you need to be exact about.

```sql
timeout_ms int NOT NULL CHECK (timeout_ms > 0)
```

For scheduling, an interval is fine as long as you accept calendar semantics.

## Booleans, nulls, and three-valued logic

`NULL` means unknown, not false and not empty. Consequences:

- `NULL = NULL` is `NULL`, not true. Use `IS NULL`.
- `NOT IN (1, 2, NULL)` returns no rows for any value.
- `COUNT(column)` skips nulls; `COUNT(*)` does not.
- A `UNIQUE` constraint permits multiple nulls.
- `CHECK (x > 0)` passes when `x` is null, because the check is unknown, not false. Add `NOT NULL`.

The practical rule: make columns `NOT NULL` with a default unless "unknown" is genuinely meaningful, and when it is, handle it explicitly in every query.

## JSON and JSONB

`jsonb` stores parsed binary JSON, indexable and queryable; `json` stores text. Use `jsonb`.

```sql
CREATE TABLE events (
  id bigint PRIMARY KEY,
  payload jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX events_payload_gin ON events USING gin (payload);
```

Good uses: sparse attributes, third-party payloads you must store verbatim, settings that vary by tenant, audit snapshots.

Bad uses: fields you filter or join on constantly, anything with a schema you control, anything that should have a foreign key. A JSON column with ten required keys is a table that has not been normalised yet.

```sql
SELECT payload->>'type' AS type,
       (payload->'meta'->>'attempt')::int AS attempt
FROM events
WHERE payload @> '{"type": "signup"}';
```

The `@>` containment operator uses the GIN index; `->>` extraction does not. Index what you query.

## Arrays

Postgres arrays are useful for small, bounded lists — tags on an article — and painful for anything relational. `ANY(array)` queries are readable; joins over arrays are not.

The rule: if you would ever need to join on it, it is a table.

## Choosing a type, in one pass

- Money → `bigint` cents or `numeric(12,2)`.
- Counts and ids → `bigint`.
- Measurement → `double precision`, with a documented unit.
- Time → `timestamptz`; date-only → `date`.
- Duration → integer in a fixed unit.
- Free text → `text`, with a `CHECK` for length if it matters.
- Fixed choices → `text` with a `CHECK`.
- Variable attributes → `jsonb`, with a GIN index if queried.

Five minutes of thought per table, and the data is right for years.

:::practice "Audit the types"
1. Find a table using `float` for money; convert it to integer cents and reconcile a total.
2. Find a `timestamp` without a zone; decide whether it should change and write the migration.
3. Reproduce the `BETWEEN` double-count on a month boundary, then fix it.
4. Add a unique index on `lower(email)` and find the duplicates it reveals.
5. Store a payload in `jsonb`, index it, and compare a containment query with a filter on an extracted field.
6. Find a nullable column that should be `NOT NULL` and backfill it.
:::

:::resources
WATCH | Types, time, and money — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+types+time+money | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Money is integer minor units or `numeric`, never float.
- Timestamps are `timestamptz`, and ranges are half-open.
- Columns are `NOT NULL` unless unknown is a real state, and `CHECK` constraints do not rely on nulls failing.
:::
