# Search inside the database

> Before adding a search engine, check what the database already does. Postgres full-text search is good enough for most product search, and it comes with transactions, backups and no second system.

## Why LIKE is not search

```sql
WHERE title ILIKE '%invoice%'
```

Three problems: it cannot use a normal index, so it scans; it matches substrings, so "invoicing" matches but "invoices due" does not rank better; and it has no notion of relevance, stemming, or multiple words.

For a table under 100,000 rows, `ILIKE` with a trigram index is often fine. Above that, or when ranking matters, use full-text search.

## Documents and queries

Postgres full-text search converts text into a `tsvector` (stemmed words with positions) and a query into a `tsquery`, then matches them.

```sql
SELECT to_tsvector('english', 'The invoices were sent to the customer');
-- 'custom':7 'invoic':2 'send':4

SELECT to_tsquery('english', 'invoice & sent');
```

The stemmer reduces "invoices", "invoiced", "invoicing" to the same lexeme, which is why it finds more than `LIKE` and ranks better.

```sql
SELECT id, title,
       ts_rank(search, websearch_to_tsquery('english', $1)) AS rank
FROM documents
WHERE search @@ websearch_to_tsquery('english', $1)
ORDER BY rank DESC
LIMIT 20;
```

`websearch_to_tsquery` accepts user-style input — quoted phrases, `or`, `-exclusion` — without raising syntax errors on stray characters. Use it for user-facing search; `plainto_tsquery` for simple AND semantics; `to_tsquery` only for input you construct.

## Indexing

A GIN index on the `tsvector` column makes the match fast.

```sql
ALTER TABLE documents ADD COLUMN search tsvector
  GENERATED ALWAYS AS (to_tsvector('english', coalesce(title,'') || ' ' || coalesce(body,''))) STORED;

CREATE INDEX documents_search_idx ON documents USING gin (search);
```

The generated column keeps the vector in sync automatically, which removes the most common bug: forgetting to update it on write. On older versions, use a trigger.

The cost: GIN indexes are large and slow down writes. For a write-heavy table, consider a separate search table updated asynchronously.

## Ranking, and making it useful

`ts_rank` scores by term frequency and proximity. Three adjustments that improve results in practice.

**Weight the title higher** than the body:

```sql
setweight(to_tsvector('english', coalesce(title,'')), 'A') ||
setweight(to_tsvector('english', coalesce(body,'')), 'B')
```

**Boost recency**: multiply the rank by a decay based on age, so a newer document with the same relevance wins.

**Combine with exact match**: a title that equals the query should outrank a body mention. Add a bonus when `title ILIKE query`.

```sql
SELECT id, title,
       ts_rank(search, q) * (1 + 0.5 * (title ILIKE $1)::int) AS rank
FROM documents, websearch_to_tsquery('english', $1) q
WHERE search @@ q
ORDER BY rank DESC LIMIT 20;
```

Ranking is empirical: build a set of twenty queries with the results you expect, then tune until they come first. That set is the regression test for search quality.

## Fuzzy matching and typos

Full-text search does not handle typos. `pg_trgm` does, by indexing character trigrams.

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX documents_title_trgm ON documents USING gin (title gin_trgm_ops);

SELECT title, similarity(title, $1) AS sim
FROM documents
WHERE title % $1           -- similarity above the threshold
ORDER BY sim DESC LIMIT 10;
```

`%` uses the `pg_trgm.similarity_threshold` setting (default 0.3). Use trigrams for names and short fields; use full-text for prose. Combining them — full-text first, trigram fallback when there are no results — is a good default.

## When to move to a search engine

Elasticsearch or OpenSearch when you need:

- relevance tuning with custom analysers, synonyms, and language-specific stemming
- faceting and aggregations across millions of documents
- fuzzy matching at scale with acceptable latency
- highlighting, suggestions, and "did you mean"
- search across data from several databases

What you take on: a second system to run, a synchronisation pipeline, eventual consistency, and a rebuild path. The database is always the source of truth; the index must be rebuildable from it, and the rebuild must be tested.

The sync pattern: an outbox table written in the same transaction, a worker that drains it to the index, and a periodic full reindex for drift.

## Search quality as a measurement

Three numbers.

**Recall**: of the results a human would consider relevant, how many appear in the top 10? Measure on a labelled set of 50 queries.

**Precision**: of the top 10, how many are relevant?

**Zero-result rate**: the share of queries returning nothing. A high rate means the index is missing content or the analyser is wrong.

Track them when you change the analyser or the ranking. Search changes are invisible in tests unless you have the labelled set, and "it feels better" is not a measurement.

## A pragmatic order of operations

1. `ILIKE` with a trigram index, for a small table.
2. Generated `tsvector` column, GIN index, `websearch_to_tsquery`, `ts_rank`.
3. Weighted vectors and a recency boost.
4. A labelled query set to measure the changes.
5. A separate search engine, only when 1–4 are insufficient and you can name why.

Step 5 is a project; steps 1–4 are an afternoon, and they cover most product search.

:::practice "Search one table"
1. Add a generated `tsvector` column and a GIN index to a table of documents.
2. Run three queries with `websearch_to_tsquery` and compare results with `ILIKE`.
3. Weight the title above the body and observe the ranking change.
4. Add a recency boost and check it does not bury exact matches.
5. Add trigram matching for typos and compare with the full-text results.
6. Write a labelled set of ten queries and record recall@10 before and after tuning.
:::

:::resources
WATCH | Search inside the database — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+search+inside+database | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- User input goes through `websearch_to_tsquery`, never raw `to_tsquery`.
- The `tsvector` is generated or trigger-maintained, so it cannot drift.
- Search changes are measured against a labelled query set.
:::
