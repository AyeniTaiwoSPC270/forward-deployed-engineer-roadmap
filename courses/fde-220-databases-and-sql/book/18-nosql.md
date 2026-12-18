# The other databases, and when they win

> "NoSQL" is not one thing. It is four or five different data models with different guarantees, and the useful skill is matching the model to the access pattern instead of to the fashion.

## Four families, four shapes

**Key-value** (Redis, DynamoDB, etcd): a map from key to blob. O(1) lookup, no query language, no joins. The model is the access pattern.

**Document** (MongoDB, CouchDB, Firestore): nested JSON documents, queried by field. Good when the unit of read is the whole document and the schema varies.

**Wide-column** (Cassandra, ScyllaDB, Bigtable): rows with a partition key and clustering columns, optimised for writes and range scans within a partition. The model is a pre-computed query.

**Graph** (Neo4j, Neptune): nodes and edges, traversed by relationship. Good for multi-hop questions.

**Search** (Elasticsearch, OpenSearch): inverted index, relevance scoring, aggregations. Not a system of record, but excellent at text.

Each gives up something relational: joins, transactions, ad-hoc queries, or constraints. The trade is only worth it when the thing given up is something you do not need.

## The relational default

Start with Postgres unless you can name the reason not to. It handles JSONB, full-text search, arrays, geospatial data, queues, and time series adequately for most applications. One database with one backup strategy and one consistency model is worth a lot of operational simplicity.

The reasons to add another:

- **Sub-millisecond lookups at very high QPS** → key-value in memory.
- **Text relevance** → search engine.
- **Write throughput beyond one primary**, with a known query pattern → wide-column.
- **Multi-hop relationships as the primary question** → graph.
- **Massive analytical scans** → columnar warehouse.

Each of those is a real reason. "It is web scale" is not.

## Access-pattern-first modelling

In a relational database you model the entities, then write queries. In a wide-column store you model the queries, then write the tables.

Cassandra example: "show the last 50 events for a tenant".

```sql
CREATE TABLE events_by_tenant (
  tenant_id uuid,
  created_at timestamp,
  event_id uuid,
  payload text,
  PRIMARY KEY ((tenant_id), created_at, event_id)
) WITH CLUSTERING ORDER BY (created_at DESC);
```

The partition key `tenant_id` determines which node holds the data; the clustering columns determine the on-disk order within a partition. The query is fast because the data is stored in exactly the shape the query needs.

If you later need "events by user", you need a second table written in the same operation. Denormalisation is not an optimisation here; it is the model.

The consequences: no ad-hoc queries, no joins, and every new access pattern is a schema change plus a backfill. That is fine if the patterns are known, and painful if they are not — which is the argument for relational while the product is still finding its shape.

## Consistency and availability

Distributed stores are governed by the CAP trade-off, and practical systems let you choose per operation.

**Strong consistency**: a read sees the latest write. Costs latency and availability during partitions.

**Eventual consistency**: reads converge. Fast, available, and the application must handle staleness.

**Tunable quorums** (Cassandra, DynamoDB): write to W replicas, read from R of N; strong if R + W > N. Choose per query: `ONE` for a feed, `QUORUM` for a balance.

The application-level consequence is the same as read replicas: the user who writes and immediately reads needs a strong read or a session-aware routing. Deciding this per endpoint is the design work.

## Transactions across services

A document store with multi-document transactions exists now, but the operational reality of a distributed system is still: no transaction spans a network boundary cheaply.

Patterns that work:

**Single-document atomicity**: design so each operation touches one document. An order with its lines embedded is one write.

**Idempotency keys**: every write carries a key; a retry is a no-op. Essential for any at-least-once delivery.

**Outbox pattern**: write the event to a table in the same transaction as the state change, then a relay publishes it. Gives you exactly-once semantics from an at-least-once pipeline.

**Sagas**: a sequence of local transactions with compensating actions. Correct, and more code than a transaction.

**Event sourcing**: the log is the source of truth, state is derived. Powerful and expensive; adopt it for one bounded context, not the whole company.

## When a second database is worth it

The costs of polyglot persistence: two backup strategies, two upgrade paths, two failure modes, two skill sets, and the consistency question between them.

The test: is the second store solving a problem the first genuinely cannot? A search index for relevance passes. A Redis cache for hot reads passes. A document store because the team prefers JSON does not.

If you add one, define the direction of truth. The relational database owns the record, the search index is derived and rebuildable, the cache is derived and disposable. Write down how each is rebuilt, and test the rebuild.

## Operational realities

**Backups**: does the store support point-in-time recovery? Test a restore, not just a backup.

**Upgrades**: managed services handle them, with a maintenance window and a version you eventually must leave.

**Query visibility**: can you see slow queries? Some stores give you very little.

**Cost model**: per-request pricing punishes a bad access pattern that a fixed-cost database would absorb. A scan that costs nothing on your laptop can cost thousands at scale.

**Lock-in**: a proprietary API is a real cost. Weigh it against the operational savings honestly.

## A decision record

For any new store, write four lines:

- The access pattern that the current database handles badly, with numbers.
- The store chosen and the model that fits.
- What is given up: joins, transactions, ad-hoc queries, familiarity.
- The rebuild path if the store is lost or replaced.

That record is what makes the choice reviewable in a year, when the person who made it has moved on.

:::practice "Model the same problem three ways"
1. Take an event log with tenant, time, and payload. Write the relational schema and three queries.
2. Model it in a wide-column store keyed by tenant and time; name the queries it cannot serve.
3. Model it in a document store; decide what is embedded and what is referenced.
4. Add a search index for payload text; define the rebuild.
5. Measure the write throughput of each under a simple load.
6. Write the four-line decision record for your case.
:::

:::resources
WATCH | The other databases, and when they win — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+other+databases+they+win | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I start relational and add a store only for a named access pattern.
- Every derived store has a written rebuild path, tested at least once.
- I choose consistency per operation, not per company.
:::
