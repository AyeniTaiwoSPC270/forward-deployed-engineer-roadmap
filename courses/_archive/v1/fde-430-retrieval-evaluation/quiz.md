# FDE-430 · Quiz & Exam

**Rules:** `Q1` 20 min closed book; `E1` 60 min. Key in `quiz-key.md`.

## `Q1` · Retrieval and metrics · 10 pts · W94

10 questions · 1 pt each.

1. What does recall@5 measure, and what does it deliberately ignore?
2. Why can a larger chunk improve answers and hurt retrieval at the same time?
3. When does BM25 beat a vector search, and vice versa? Give one case each.
4. What does reciprocal rank fusion do, and why is it better than averaging raw scores?
5. What does a cross-encoder reranker add over bi-encoder similarity, and what does it cost?
6. Why must the eval set be built before tuning?
7. What is a "good" recall@5 number, and why can you not answer that in general?
8. Name three failure categories in RAG, and what each looks like in the retrieved chunks.
9. Why is "the answer was wrong" not enough to diagnose a RAG failure?
10. What is the risk of evaluating with a different model than the one you ship?

## `E1` · Exam · 20 pts · W94 Fri

60 min. Eight failing queries, each with the retrieved chunks.

For each: categorise — retrieval miss, bad chunk boundary, stale document, ambiguous query, wrong answer despite good context, or refusal when it shouldn't — and state the fix.

**(20)** 1.5 per correct category, 1 per matching fix. "Add more context" as a fix for everything scores 0 on the fix half.
