# Tables for questions, not for transactions

> An operational schema is designed so that writes are correct. An analytical schema is designed so that questions are cheap. They are different schemas, and using the first for the second is why the dashboard takes forty seconds.

## Two workloads

**OLTP**: many small transactions, point lookups, strict constraints, normalised, row-oriented.

**OLAP**: few large scans, aggregations over millions of rows, wide tables, columnar storage, denormalised.

A query like "revenue by country by month for two years" scans a lot and touches few columns. On a row store it reads every column of every row; on a column store it reads three columns and skips the rest. That difference is often 50×, and it is why warehouses are separate systems rather than a bigger transactional database.

## Star schema

The shape that works: one **fact** table of events with numbers, surrounded by **dimension** tables with attributes.

```sql
CREATE TABLE fact_orders (
  order_id bigint,
  date_key int REFERENCES dim_date(date_key),
  customer_key int REFERENCES dim_customer(customer_key),
  product_key int REFERENCES dim_product(product_key),
  quantity int,
  revenue_cents bigint
);

CREATE TABLE dim_product (
  product_key int PRIMARY KEY,
  product_id text,          -- the operational id
  name text,
  category text,
  brand text,
  valid_from date,
  valid_to date             -- slowly changing dimension
);
```

Why the star works: one join to each dimension, predictable performance, and the dimensions carry the attributes that make questions possible ("revenue by category") without a join chain.

**Grain** is the first decision: what does one fact row represent? One order line, not one order — because an order-level fact cannot answer product questions. State the grain explicitly in the table comment, and never mix grains in one table.

**Surrogate keys** insulate the warehouse from operational key changes and allow history.

## Slowly changing dimensions

A product's category changes. Historical reports should show the category at the time of sale, so the dimension needs history.

**Type 1**: overwrite. Loses history, simple.

**Type 2**: new row with `valid_from`/`valid_to`. Preserves history; joins must be on the date range.

```sql
SELECT f.revenue_cents, d.category
FROM fact_orders f
JOIN dim_product d
  ON d.product_key = f.product_key
 AND f.date_key BETWEEN d.valid_from AND d.valid_to;
```

**Type 3**: a `previous_category` column. Limited, rarely worth it.

Type 2 is the standard for anything where "as of then" matters, which is most financial and product reporting.

## Wide tables and one big table

The alternative to a star: one denormalised table with every attribute, partitioned by date.

```sql
CREATE TABLE orders_wide (
  order_date date,
  country text,
  category text,
  channel text,
  revenue_cents bigint
) PARTITION BY RANGE (order_date);
```

Cheaper to query, no joins, and columnar compression makes the repetition nearly free. The cost: a change to an attribute requires rebuilding history, and the table is only as flexible as the attributes you anticipated.

For a fixed set of dashboard questions, the wide table wins on speed and simplicity. For exploratory analysis, the star is more flexible. Many teams have both, with the wide table as a materialised derivative.

## Getting data in

The pipeline matters as much as the schema.

**Full reload**: truncate and reload. Simple, and only viable for small dimensions.

**Incremental by timestamp**: `WHERE updated_at > last_run`. Requires a reliable `updated_at` and catches deletes only with a soft-delete flag.

**Change data capture**: read the database's log and stream every change. Handles deletes and is the most reliable, at the cost of infrastructure.

**Idempotent loads**: re-running a load must not double-count. Merge on the key, or partition-overwrite the affected day.

```sql
-- idempotent daily load
DELETE FROM fact_orders WHERE order_date = $1;
INSERT INTO fact_orders SELECT ... WHERE order_date = $1;
```

That pattern — delete the partition, insert it — is the simplest correct incremental load, and it is what most teams should start with.

## Data quality checks

A warehouse that is wrong is worse than one that is missing, because people make decisions from it.

Five checks to run on every load:

**Row count within a range** of the previous period. A 90% drop is a pipeline failure, not a business collapse.

**No nulls in required keys.**

**Referential integrity**: every fact key exists in its dimension.

**Freshness**: the latest partition is today's.

**Reconciliation**: the sum of revenue in the warehouse equals the sum in the source, for a sample day.

Fail the load, alert, and keep the previous partition. A dashboard showing yesterday's data with a banner is far better than one showing zeros confidently.

## Partitioning and cost

Warehouses charge for bytes scanned. Partitioning by date and clustering by the common filter reduces the scan and the bill.

```sql
-- BigQuery
CREATE TABLE analytics.orders
PARTITION BY DATE(order_date)
CLUSTER BY country, category AS SELECT ...;
```

Rules: partition on the column every query filters; cluster on the next most selective; always filter on the partition column (a query without it scans everything); avoid `SELECT *` on wide tables.

The cost of one careless query can exceed a month of careful ones, and the fix is almost always a partition filter.

## Modelling for the question

Before building a table, write the five questions it must answer. Then check that the schema answers them with one or two joins and no window functions over the whole table.

Questions that do not fit are usually a missing dimension or a wrong grain. Finding that on a whiteboard costs an hour; finding it after three months of dashboards costs a rebuild.

:::practice "Build a small warehouse"
1. Take a transactional schema and write five analytical questions.
2. Design a star: one fact with a stated grain, three dimensions.
3. Implement a Type 2 dimension for a product whose category changes.
4. Load one month idempotently by partition overwrite.
5. Write the five data-quality checks and run them.
6. Compare the runtime of one question against the star and against a wide table.
:::

:::resources
WATCH | Tables for questions, not for transactions — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+tables+questions+transactions | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- The fact grain is stated in one sentence, and every fact row matches it.
- Loads are idempotent: re-running does not double-count.
- Quality checks fail the load rather than publishing wrong numbers.
:::
