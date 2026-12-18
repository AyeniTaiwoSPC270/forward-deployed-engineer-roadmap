# Applied ML & LLM Foundations

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 3 (72 hours) |
| **Weeks** | 85–90 · 3 Jul – 13 Aug 2028 |
| **Prerequisites** | FDE-410 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

Most "AI features" in customer work are one of four things: classify this text, extract these fields, summarise this thread, answer from these documents. You do not need to train a model to ship any of them — but you do need to know when a model is the wrong tool, what it costs, how it fails, and how to prove it works. That judgement is the course.

## Learning outcomes

1. Frame a customer problem as a task type (classification, extraction, generation, retrieval) and justify it.
2. Build a baseline without an LLM (rules, regex, `scikit-learn`) and compare honestly.
3. Call an LLM API correctly: system prompt, structured output, retries, timeouts, cost accounting.
4. Build structured extraction that returns validated JSON, not prose you have to parse.
5. Know the failure modes: hallucination, prompt injection, context limits, non-determinism, cost blowups.
6. Measure quality with a small labelled eval set instead of vibes.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **85** | Task framing, baselines, classic ML with scikit-learn | scikit-learn "Getting Started" · Google **Machine Learning Crash Course** (free) | — |
| **86** | LLM APIs: messages, tokens, temperature, structured output | OpenAI cookbook (free) · Anthropic prompt-engineering docs · Hugging Face **LLM Course** ch. 1–3 | `A1` |
| **87** | Prompting patterns, extraction, JSON schema, function calling | OpenAI cookbook "Structured outputs" · DeepLearning.AI short courses (free) | `Q1` |
| **88** | Failure modes, cost, latency, caching, safety | OWASP **LLM Top 10** (free) · provider pricing pages | `A2`, `Q2` |
| **89** | Evaluation: labelled sets, metrics, regression testing | Ragas docs (concepts) · "Evaluating LLMs" articles | `E1` |
| **90** | Build week — classification + extraction service | Your FDE-230 API | `P1` |

**Deload week:** week 86 (6 hours).

## Method

- **Baseline first, always.** A regex that gets 80% in an afternoon beats a model that gets 84% and costs $400/month. Write the comparison down.
- **Structured output or it didn't happen.** Ask for JSON matching a schema; validate it; retry on failure with the error.
- **Log every call** — prompt version, tokens, latency, cost. You will need this the first time a customer asks.
- **Ten labelled examples beat a hundred opinions.** Build the eval set before you tune the prompt.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W86 | W86 Sun | Baselines: rule-based + scikit-learn ticket classifier on a provided labelled set, with precision/recall and an honest writeup |
| `Q1` | Quiz | 10 | W87 | W87 Fri | 10 questions: task framing, tokens, temperature, structured output, cost |
| `A2` | Assignment | 15 | W88 | W88 Sun | LLM extraction service: schema-validated JSON from free-text tickets, retries, timeouts, per-call cost logging |
| `Q2` | Quiz | 10 | W88 | W88 Fri | 8 questions: hallucination, injection, context limits, caching |
| `E1` | Exam | 15 | W89 | W89 Fri | 60 min: given a failing prompt + eval results, diagnose and fix with a written rationale |
| `P1` | Project | 30 | W85 | W90 Sun | **`ticket-ai`** — an AI feature inside OpsBoard: classify + extract + summarise, with an eval set, a cost sheet and a fallback path when the model is unavailable |
| | | **100** | | | |

## Auto-graded tests

```bash
python -m pytest tests/ -v
```

Tests use recorded fixtures (no live API calls required): schema validation, retry-on-invalid behaviour, fallback on timeout, and eval-set scores above a fixed threshold.

## Passing criteria

- ≥70/100, **and**
- every LLM output is schema-validated before use, with a retry path, **and**
- `P1` includes a measured comparison against the non-LLM baseline, **and**
- a documented cost per 1,000 tickets.

## Portfolio artefact

**`ticket-ai`** — the AI feature. Three things make it credible where a demo would not: a baseline comparison, an eval set, and a cost number.

## Next

`FDE-430 Retrieval & Evaluation of AI Systems` — week 91.
