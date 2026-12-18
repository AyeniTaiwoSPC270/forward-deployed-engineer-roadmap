# Normal forms, and when to break them

> Normalisation is not a religion. It is a set of rules that prevent the same fact being stored twice, and every rule you break should be a deliberate trade with a named cost.

## The problem normalisation solves

Store the customer's address on every order. Now:

- changing an address requires updating thousands of rows
- a missed row means two different addresses for one customer
- deleting the last order deletes the address
- an order cannot exist before an address is known

These are **update, insertion and deletion anomalies**, and they all come from one fact (the customer's address) being stored in a place that depends on something else (the order).

## First normal form: atomic values

Every column holds a single value, not a list or a delimited string.

```sql
-- violates 1NF
CREATE TABLE orders (id int, tags text);  -- 'urgent,vip,wholesale'

-- 1NF
CREATE TABLE order_tags (
  order_id int REFERENCES orders(id),
  tag text NOT NULL,
  PRIMARY KEY (order_id, tag)
);
```

Why it matters: a comma-separated list cannot be indexed properly, cannot be constrained to valid tags, and requires string parsing in every query. `WHERE tags LIKE '%urgent%'` also matches `not-urgent`.

The pragmatic exception: a small, fixed, unordered set that is never queried by element — a JSONB blob of settings, for example. Store it as a document and accept that you cannot join on it.

## Second normal form: no partial dependency

A non-key column must depend on the whole primary key, not part of a composite key.

```sql
-- violates 2NF: customer_name depends only on customer_id
CREATE TABLE order_lines (
  order_id int,
  line_no int,
  product_id int,
  product_name text,        -- depends on product_id
  PRIMARY KEY (order_id, line_no)
);
```

`product_name` belongs in `products`. Here the anomaly is concrete: rename a product and you must update every historical line, or the history disagrees with the catalogue.

Sometimes you *want* the historical value — the price at the time of sale. That is not a violation; it is a different fact. `order_lines.unit_price` is the price paid, `products.price` is the price now. Name them so the distinction is obvious.

## Third normal form: no transitive dependency

A non-key column must not depend on another non-key column.

```sql
-- violates 3NF: city depends on postcode, not on the customer
CREATE TABLE customers (
  id int PRIMARY KEY,
  postcode text,
  city text
);
```

If postcodes can span cities, this is wrong. If they cannot, it is a denormalisation with a real cost: an update to the mapping touches many rows. A `postcodes` table fixes it.

Most real schemas are in 3NF and should be. The exceptions are deliberate.

## BCNF and the subtler forms

Boyce–Codd normal form handles the case where a non-key column determines part of a candidate key. Fourth and fifth normal forms handle multi-valued dependencies — three-way relationships that need their own table rather than being squeezed into two.

In practice: 3NF covers the overwhelming majority of business schemas, and BCNF matters when you have overlapping candidate keys (a table with both `email` and `username` unique, for example). If you can state every fact once, in one place, you are almost certainly fine.

## When to denormalise

Four legitimate reasons, each with a maintenance cost you must accept explicitly.

**Read performance.** A join across five tables for a product list is slow at scale. Store a `product_summary` materialised view or a denormalised read table, refreshed on write or on a schedule. The cost: it can lag, and the refresh can fail.

**Historical accuracy.** Store the price, the address, the tax rate at the time of the event. This is not duplication; it is recording what happened.

**Analytics.** A star schema duplicates dimension attributes into a wide fact table because columnar stores compress and scan it efficiently, and joins across billions of rows are expensive. That is a different workload with different rules.

**Reporting snapshots.** A monthly table that records the state at month end, so last year's report does not change when a customer updates their address.

```sql
-- deliberate denormalisation, with the cost named
CREATE TABLE order_facts (
  order_id bigint,
  customer_country text,   -- snapshot at order time
  product_category text,   -- snapshot at order time
  total_cents bigint,
  created_at timestamptz
);
```

The test for a denormalisation: can you name what goes stale, how it is refreshed, and what happens when the refresh fails? If not, it is not a design decision, it is an accident.

## Normalised writes, denormalised reads

The pattern that resolves most of the tension:

- the **write model** is normalised, with constraints and single sources of truth
- the **read model** is derived, denormalised, and rebuildable

In a single database, that is a materialised view or a summary table. Across services, it is an event stream feeding a read store. In both cases, the rule is the same: the derived data must be rebuildable from the source, and the rebuild must be tested.

If the read model cannot be rebuilt, the denormalisation has become the source of truth, and you have lost the constraint benefits without admitting it.

## Constraints are the real normalisation

A schema in 3NF with no constraints still permits duplicate customers, orphaned orders and negative totals. The constraints do the work:

```sql
CREATE TABLE order_lines (
  order_id bigint NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
  line_no int NOT NULL,
  product_id bigint NOT NULL REFERENCES products(id),
  quantity int NOT NULL CHECK (quantity > 0),
  unit_price_cents bigint NOT NULL CHECK (unit_price_cents >= 0),
  PRIMARY KEY (order_id, line_no),
  UNIQUE (order_id, product_id)
);
```

Six constraints, and several classes of bug that can no longer exist. That is worth more than any amount of application-level validation, because it holds for every writer, every script, and every future service.

## A practical procedure

1. List the facts: customer, address, order, line, product, price.
2. For each fact, name the one table that owns it.
3. Give each table a primary key that identifies the fact.
4. Add foreign keys for every relationship.
5. Add checks for the invariants you know.
6. Denormalise only where a measurement demands it, and write down the refresh rule.

Twenty minutes with a whiteboard, and most schema arguments disappear.

:::practice "Normalise then denormalise"
1. Take a flat CSV-like table with repeated customer and product data.
2. List the anomalies: what breaks on update, insert, delete?
3. Decompose into 3NF with keys and foreign keys.
4. Add constraints for three invariants.
5. Add one deliberate denormalisation for a read path, with a refresh rule.
6. Write the query that would detect drift between the source and the copy.
:::

:::resources
WATCH | Normal forms, and when to break them — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+normal+forms+break+them | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every fact has exactly one owning table, and I can name it.
- I denormalise only with a stated refresh rule and a drift check.
- Constraints enforce invariants for every writer, not just the application.
:::
