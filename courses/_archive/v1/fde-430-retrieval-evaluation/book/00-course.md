# Retrieval & Evaluation of AI Systems

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 2.5 (60 hours) |
| **Weeks** | 91–95 · 14 Aug – 17 Sep 2028 |
| **Prerequisites** | FDE-420 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

"Chat with our documents" is the most requested and most disappointing AI feature in enterprise software. It disappoints because retrieval is hard and evaluation is skipped. This course is the difference between a demo that impresses for ten minutes and a feature a customer keeps — chunking, embeddings, hybrid search, reranking, and a measured answer for "how do you know it's right?"

## Learning outcomes

1. Build a retrieval pipeline: ingest → chunk → embed → store → retrieve → generate with citations.
2. Choose chunk sizes and overlap with a reason, and measure the effect.
3. Compare retrieval strategies (keyword, vector, hybrid, reranked) on a real query set.
4. Build a labelled evaluation set and compute retrieval + answer quality metrics.
5. Diagnose failures by category: retrieval miss, bad chunk, stale doc, hallucination, refusal.
6. Ship retrieval with guardrails: citations, "I don't know", access control per document.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **91** | Embeddings, vector search, chunking | Hugging Face LLM Course ch. 5–6 · sentence-transformers docs · pgvector README | — |
| **92** | Retrieval quality: hybrid, BM25, reranking, metadata filters | LangChain retrieval docs · "BM25 vs vectors" articles | `A1` |
| **93** | Grounded generation: citations, refusals, context assembly | OpenAI cookbook RAG examples · Anthropic "contextual retrieval" post | `A2` |
| **94** | Evaluation: retrieval metrics, answer metrics, regression suites | Ragas docs (metrics) · "Evaluating RAG" guides | `Q1`, `E1` |
| **95** | Build week — the support knowledge assistant | Your `ticket-pipeline` from FDE-410 | `P1` |

## Method

- **Build the eval set before the pipeline.** 40 real questions with known good sources. Without it you are tuning blind.
- **Retrieval failures look like generation failures.** Always inspect the retrieved chunks before blaming the model.
- **Citations are a product feature, not a nicety.** A customer will not trust an answer they cannot check.
- **Measure the boring number:** percentage of questions where the correct document was in the top 5.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W92 | W92 Sun | Retrieval comparison: same corpus, 4 strategies (keyword / vector / hybrid / reranked), recall@5 and latency table, written conclusion |
| `A2` | Assignment | 20 | W93 | W93 Sun | Grounded answering: citations, refusal on insufficient context, per-document access control, injection-resistant prompt |
| `Q1` | Quiz | 10 | W94 | W94 Fri | 10 questions: chunking tradeoffs, embedding similarity, reranking, metric definitions |
| `E1` | Exam | 20 | W94 | W94 Fri | 60 min: given 8 failing queries with retrieved chunks, categorise each failure and state the fix |
| `P1` | Project | 30 | W91 | W95 Sun | **`support-copilot-retrieval`** — knowledge assistant over support docs with eval harness, metrics report, citations and refusal behaviour |
| | | **100** | | | |

## Passing criteria

- ≥70/100, **and**
- recall@5 ≥ 0.80 on your own eval set (measured, reported, reproducible), **and**
- the system refuses rather than guesses when retrieval is empty or weak — proven by at least 3 eval cases, **and**
- every answer carries source citations that resolve to a real document.

## Portfolio artefact

**`support-copilot-retrieval`** — the retrieval + evaluation core of the capstone. With an eval table in the README, this is the single most convincing AI artefact in the portfolio, because it shows you can be trusted with a customer's documents.

## Next

`FDE-440 Customer Discovery & Solution Design` — week 96.
