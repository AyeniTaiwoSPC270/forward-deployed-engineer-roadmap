# Search, feeds, and derived data

> Some data is not stored; it is produced. Search indexes, feeds, and aggregates are derived views, and the design question is how they stay true.

## Derived data is a cache with a schema

An index, a feed, or a rollup is a copy shaped for reading. Treat it like a cache:

- It can be rebuilt from the source.
- It can be stale, with a known window.
- It needs a writer that keeps it up to date.
- It needs a metric for how far behind it is.

Saying "it is derived" out loud prevents the mistake of treating the index as the source of truth during an incident.

## Search

A search engine (OpenSearch, Elasticsearch, Typesense, Postgres full-text) gives relevance, facets, and fuzzy matching that SQL does not.

The pipeline:

1. A write commits in the database.
2. An outbox event carries the change.
3. A consumer indexes the document.
4. The index is queried for search.

Design points:

- **Idempotent indexing** by document id and version.
- **A lag metric**: time from commit to searchable.
- **A reindex path**: rebuild the whole index in the background, then swap an alias.
- **A fallback**: if search is down, fall back to a simple database query with a banner.

Never make search the source of truth, and never write to it before the database commits.

## Relevance and its limits

- Relevance tuning is product work, not a technical default.
- Boost by recency, popularity, and exact match, with a documented rule.
- Test with a set of real queries and expected top results.
- A search that returns nothing is worse than a list; always have a fallback ordering.

## Feeds

A feed is a precomputed list: "posts from people you follow, newest first".

Two approaches:

- **Fan-out on write**: when a post is created, write it into every follower's feed. Fast reads, expensive writes for a celebrity.
- **Fan-out on read**: query at read time across the follows. Cheap writes, expensive reads.

The hybrid is normal: fan-out on write for most users, fan-out on read for accounts above a follower threshold.

Design points:

- A cursor per feed position, not an offset.
- A cap on the feed length (a few hundred items), with older items fetched on demand.
- Backfill on follow, bounded.
- Deletion propagated (a tombstone in the feed).

## Aggregates and rollups

- Daily rollups computed by a scheduled job, stored as rows.
- Late-arriving data: recompute the affected day, or accept a correction window.
- A definition of each metric, written down, with its inclusions and exclusions.
- A reconciliation that compares the rollup with the base data.

An aggregate whose definition is not written becomes two different numbers in two reports, and a meeting about which is right.

## The derived-data catalogue

For each derived store, record:

| Store | Source | Writer | Lag | Rebuild time |
|---|---|---|---|---|
| search index | products | outbox consumer | <10 s | 40 min |
| feed | posts, follows | hybrid | <60 s | n/a (on demand) |
| daily totals | orders | nightly job | 6 h | 5 min |

That table answers "why is the number different?" in seconds.

## Rebuilds

- A rebuild must not require downtime: build into a new index, then swap an alias.
- A rebuild must be idempotent and resumable.
- Time the rebuild, so the plan is realistic.
- A rebuild is the recovery path for a corrupted derived store; test it.

## Consistency with the source

- Derived data is eventually consistent, with a stated window.
- The read path either tolerates staleness or reads the source.
- After a write, the user's own change should appear: index synchronously for their own view, or show it optimistically.

A user who edits a product and cannot find it in search for five minutes files a bug.

## Cost

- Search clusters are memory-hungry; size by index size, not by traffic.
- Feed storage grows with followers; cap retention.
- Rollups are small and cheap; recompute them freely.

Include derived stores in the cost page; they are often the second largest line after the database.

## The review questions

- Which data is derived, and what is the source?
- What is the lag, and who is told about it?
- What happens when the derived store is down?
- How long does a rebuild take, and has it been tested?
- Who owns the definition of each aggregate?

:::practice "Build a derived view"
1. Choose one search or feed feature and write the pipeline.
2. Add an outbox event and an idempotent indexer.
3. Add a lag metric and an alert.
4. Build a full reindex into a new index and swap the alias.
5. Fill the derived-data catalogue.
:::

:::resources
WATCH | Search and feeds — derived data, lag, and rebuilds (search: search index pipeline fan out feed architecture derived data) | https://www.youtube.com/results?search_query=search+index+pipeline+fan+out+feed+architecture+derived+data | explain fan-out on write
READ | your search engine's alias documentation | — | plan a rebuild
:::

:::checklist
- Every derived store is named, with its source, writer, lag, and rebuild time.
- Indexing is idempotent and driven by an outbox.
- A lag metric exists, and a fallback when search is down.
- Rebuilds are tested, with an alias swap and no downtime.
- Each aggregate has a written definition and an owner.
