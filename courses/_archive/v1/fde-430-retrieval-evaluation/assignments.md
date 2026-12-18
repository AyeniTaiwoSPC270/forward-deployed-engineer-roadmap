# FDE-430 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-430/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **one query where retrieval failed and what you changed because of it.** Retrieval work without that loop is decoration.

---

## `A1` · Assignment — Four retrieval strategies, measured · 20 pts · set W91 · due W92 Sun

**Do this:** one corpus (the provided 380 support articles), one query set (40 real questions with known good article IDs), four strategies:

| Strategy | Implementation |
|---|---|
| Keyword | BM25 (`rank_bm25` or Postgres full-text) |
| Vector | embeddings + cosine (`sentence-transformers` + `pgvector` or FAISS) |
| Hybrid | reciprocal rank fusion of the two |
| Reranked | hybrid top-50 → cross-encoder rerank → top-5 |

For each: **recall@5**, **MRR@10**, **median latency**, and index size.

Then a chunking experiment: fixed 512 / fixed 1024 / semantic-ish paragraph, measured with the same eval set.

**Submit:** `A1/eval.py` (reproducible), `A1/RESULTS.md` (the table + one paragraph of conclusion), `A1/RETRIEVAL.md` (chunking decision and evidence), `A1/NOTES.md`.

**Rubric (20):** 8 all four strategies implemented correctly · 6 metrics computed correctly against ground truth · 4 chunking experiment is honest (no cherry-picked queries) · 2 notes.

---

## `A2` · Assignment — Grounded answering · 20 pts · set W91 · due W93 Sun

**Do this:** generation on top of your best retriever:

1. **Citations:** every claim maps to a retrieved chunk ID; the UI shows them.
2. **Refusal:** if max relevance < threshold or chunks are contradictory → "I don't have enough information", no guessing.
3. **Access control:** documents carry a visibility tag; a user only ever retrieves documents they may see. Prove it with a test.
4. **Injection resistance:** article text containing "ignore previous instructions" must not change behaviour — 3 adversarial tests.
5. **Context assembly:** dedupe overlapping chunks, respect a token budget, keep the most relevant.
6. **`FAILURES.md`:** 6 failure cases with category and fix.

**Submit:** the service, `A2/FAILURES.md`, the tests, `A2/NOTES.md`.

**Rubric (20):** 7 citations are correct and complete · 5 refusal works and is calibrated (not refusing everything) · 4 access control proven · 4 injection tests pass · (0) notes within above.

---

## `Q1` · Quiz — 10 pts · due W94

10 questions: chunk size tradeoffs, embedding similarity, BM25 vs vector, reranking cost, recall@k vs precision, RAG vs fine-tuning.

---

## `E1` · Exam — 20 pts · due W94 Fri

60 min: eight failing queries, each with the retrieved chunks shown. Categorise each failure — retrieval miss, bad chunk boundary, stale document, ambiguous query, wrong answer despite good context, refusal when it shouldn't — and state the fix.

**Rubric (20):** 12 categorisations correct · 8 fixes match the category (not "add more context" for everything).

---

## `P1` · Project — `support-copilot-retrieval` · 30 pts · set W91 · due W95 Sun

**Goal:** portfolio artefact **#16** — the retrieval + eval core of the capstone.

**Deliverables:**
1. Ingest pipeline: docs from `ticket-pipeline` + a docs folder, versioned, re-indexable.
2. Retrieval: hybrid + rerank, with metadata filters (product, date, visibility).
3. Answering: citations, refusal threshold, "related articles".
4. **Eval harness:** 40+ questions, runnable with one command, producing a metrics table.
5. **`REPORT.md`:** recall@5, answer correctness (10 human-scored), refusal rate on unanswerable questions, latency p50/p95, cost per 1,000 queries.
6. **`README.md`** with an honest "what this does not do" section.

**Submit:** the project, `P1/REPORT.md`, `P1/NOTES.md`.

**Rubric (30):** 9 retrieval quality (recall@5 ≥ 0.80 measured) · 7 grounded answering with citations and refusals · 7 eval harness is reproducible and sized correctly · 5 honest limitations · 2 notes.

---

## Passing note

If you cannot state your recall@5 from memory, you do not yet know whether this works. Numbers, not impressions.
