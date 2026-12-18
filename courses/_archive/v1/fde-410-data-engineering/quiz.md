# FDE-410 · Quiz & Exam

**Rules:** `Q1` 20 min closed book; `E1` 60 min, docs allowed. Key in `quiz-key.md`.

## `Q1` · Pipelines and models · 10 pts · W82 Fri

10 questions · 1 pt each.

1. What does idempotent mean for a load, and how do you make an `INSERT` idempotent?
2. Full refresh vs incremental — one line each, with when each is correct.
3. What is a watermark, and what breaks if it goes backwards?
4. Why does grain matter in a fact table, and what goes wrong if one table has two grains?
5. Fact vs dimension — one line each, and which one holds the measures.
6. Name four data tests worth writing, and what each catches.
7. Why is `try: ... except: continue` inside a row loop a data-quality disaster?
8. What is a late-arriving fact, and how does it affect a daily aggregate?
9. Why should transformations be testable separately from extraction?
10. You re-run yesterday's job and the row count doubles. Name the two most likely causes.

## `E1` · Exam · 15 pts · W83 Fri

60 min. A broken pipeline plus its logs.

1. **(6)** Find the double-load bug: a retry with no dedupe key against a non-idempotent insert. Explain the mechanism and the fix.
2. **(6)** Find the silent data loss: a parse wrapped in `except: continue`, dropping ~4% of rows. Explain how you'd detect it in production, not just fix it.
3. **(3)** State the one metric you'd add to make this class of failure visible before a customer notices.
