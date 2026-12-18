# FDE-430 · Answer Key

## `Q1` (10 × 1)

1. The fraction of queries where at least one correct document appears in the top 5. It ignores ranking within the five and ignores precision.
2. Bigger chunks carry more context (better generation) but their embeddings average more topics, so they match more queries weakly (worse retrieval).
3. BM25: exact identifiers, rare terms, error codes, names. Vectors: paraphrase, synonyms, conceptual matches. Say both with a reason.
4. It ranks documents by their position in several ranked lists (`1/(k+rank)`), avoiding score-scale problems.
5. Direct query–document interaction, so relevance is far more accurate. It costs a model call per candidate, so it runs on a shortlist only.
6. Otherwise the questions are chosen to match what the system already does — you measure your own tuning instead of the user's need.
7. There is no universal number; it depends on the corpus and the question mix. On your own support docs, 0.80+ is a reasonable ship threshold — as long as it is measured the same way every time.
8. Any three: retrieval miss (no relevant chunk), bad chunk (relevant content split or truncated), stale doc (chunk is right but outdated), hallucination (good chunks, invented answer), refusal (good chunks, no answer).
9. Because the answer quality depends on retrieval, context assembly, and generation — the chunks tell you which of the three failed.
10. The judge model's biases become your metric; you can optimise for the evaluator rather than the user, and the numbers are not comparable across models.

---

## `E1` (20)

Each case: category 1.5, fix 1.0.

| Category | Fix |
|---|---|
| Retrieval miss | hybrid search, rerank, query rewrite, metadata filter |
| Bad chunk boundary | change chunker/overlap, add header context to the chunk |
| Stale document | re-index, add a freshness field, filter by date |
| Ambiguous query | clarify with the user, or rewrite the query against the corpus |
| Wrong answer despite good context | fix the generation prompt, force citations |
| Refusal when it shouldn't | lower threshold with calibration on labelled cases |

**Total 20.** Below 14 → rebuild the eval set and re-run `A1` measurements.
