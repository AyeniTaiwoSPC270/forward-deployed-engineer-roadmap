# FDE-420 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-420/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include **a number**: accuracy, latency, or cost. This course has no marks for "it seemed to work well".

🧪 Graded with recorded fixtures — no live API key needed:

```bash
python -m pytest tests/ -v
```

---

## `A1` · Assignment — Baselines before models · 20 pts · set W85 · due W86 Sun

**Do this:** on the provided 1,200-ticket labelled set (6 categories):

1. **Rules baseline:** keyword/regex classifier. Report accuracy, per-class precision/recall.
2. **Classic ML baseline:** `scikit-learn` TF-IDF + logistic regression (or LinearSVC). Same metrics + confusion matrix.
3. **Error analysis:** 10 misclassifications, each with why it's hard (ambiguous label? short text? overlap between classes?).
4. **`CONCLUSION.md`:** which baseline you'd ship today and what accuracy the LLM must beat to be worth its cost.

**Submit:** `A1/rules.py`, `A1/ml.py`, `A1/RESULTS.md` (tables), `A1/CONCLUSION.md`, `A1/NOTES.md`.

**Rubric (20):** 7 both baselines correct and evaluated properly · 5 error analysis is specific · 5 conclusion sets a real bar · 3 notes.

**Rule:** no LLM calls in this assignment. The point is to know what you're improving on.

---

## `Q1` · Quiz — 10 pts · due W87

10 questions: task framing, tokens and context, temperature, structured output, cost per token, when not to use an LLM.

---

## `A2` · Assignment — Extraction service · 15 pts · set W87 · due W88 Sun

**Do this:** an LLM-powered extractor for free-text tickets returning **schema-validated JSON**:

```json
{ "product": "...", "issue_type": "bug|billing|how-to|outage|other",
  "severity": "low|medium|high|critical", "affected_feature": "...",
  "confidence": 0.0 }
```

Requirements:
1. JSON schema (Pydantic) enforced on the response; validation failure → one retry with the validation error appended, then a typed error.
2. Timeouts and a retry budget; no unbounded retries.
3. Per-call logging: prompt version, model, tokens in/out, latency, cost.
4. A `--dry-run` mode that uses fixtures.
5. 8 tests: valid response, invalid JSON, schema violation, timeout, rate limit, cost calculation, fallback, idempotent re-run.

**Submit:** the service, `A2/PROMPTS.md` (version, why it changed), `A2/COSTS.md` (per 1,000 tickets, measured), `A2/NOTES.md`.

**Rubric (15):** 6 schema enforcement and retry semantics · 4 cost and logging · 3 tests · 2 notes.

---

## `Q2` · Quiz — 10 pts · due W88

8 questions: hallucination, prompt injection, context window limits, caching, provider failure handling, latency budgets.

---

## `E1` · Exam — 15 pts · due W89 Fri

60 min: a prompt, an eval table, and 6 failing cases. Diagnose why each fails (instruction ambiguity, missing context, task too broad, output format), and rewrite the prompt or change the approach for the top 3.

**Rubric (15):** 7 diagnoses are correct · 5 fixes would plausibly work and are justified · 3 you resisted "make the prompt longer" as a fix.

---

## `P1` · Project — `ticket-ai` · 30 pts · set W85 · due W90 Sun

**Goal:** portfolio artefact **#15** — the AI feature inside OpsBoard.

**Scope:**
1. **Classify** incoming tickets (category + severity) — served through `opsboard-api`.
2. **Extract** structured fields from the description.
3. **Summarise** a ticket thread in ≤3 bullets, with a "generated" marker in the UI.
4. **Eval set:** 60 labelled cases; report accuracy + macro-F1 for classification, field-level accuracy for extraction, and a 10-case human read for summaries.
5. **Comparison:** LLM vs your best baseline from `A1`, with cost and latency.
6. **Fallback:** model unavailable → feature hidden with an honest message, app fully functional.
7. **Cost sheet:** per 1,000 tickets, monthly at the customer's volume.
8. **Prompt injection defence:** ticket bodies are untrusted; prove it with 3 adversarial test cases.

**Submit:** the feature, `P1/EVAL.md`, `P1/COSTS.md`, `P1/PROMPTS.md`, `P1/NOTES.md`.

**Rubric (30):** 8 works in product and is useful · 7 eval is real (labelled, sized, reported honestly) · 6 baseline comparison with cost/latency · 5 fallback and injection defence proven · 4 cost sheet · (0) notes counted within above.

---

## Passing note

"Does it work?" is answered by `EVAL.md`, not by a demo. If your eval set is 10 examples you wrote after seeing the outputs, it does not count — build it before you tune.
