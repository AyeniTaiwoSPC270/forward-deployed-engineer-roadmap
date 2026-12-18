# FDE-420 · Quizzes & Exam

**Rules:** 20 min each, closed book. `E1` 60 min. Key in `quiz-key.md`.

## `Q1` · LLM fundamentals · 10 pts · W87

10 questions · 1 pt each.

1. What is a token, and why does cost scale with tokens rather than words?
2. What does temperature change, and when should it be 0?
3. Why is a long context window not a free replacement for retrieval?
4. Name three task types where an LLM is the wrong tool.
5. What does "structured output" require beyond asking politely for JSON?
6. Why does the same prompt give different answers across runs even at temperature 0?
7. What is a system prompt for, and what must never be put in one?
8. Name two ways to cut cost per call without changing the model.
9. Why must untrusted input never be able to change your instructions? Give an example.
10. A baseline regex classifier gets 78% accuracy and the LLM gets 84% at $400/month. What do you need to know before deciding?

## `Q2` · Failure modes · 10 pts · W88

8 questions (1.25 each).

1. Define hallucination in a way that distinguishes it from "a wrong answer".
2. What is prompt injection, and why is filtering the input not sufficient?
3. What is the practical limit on context, and what happens to a document that exceeds it?
4. When is caching an LLM response safe, and when is it dangerous?
5. Your feature must work when the provider is down. Name two designs.
6. Why is a p95 latency budget more useful than an average?
7. What is the risk of sending customer data to a third-party API, and what do you check before you do?
8. Why can a cheaper model be the wrong choice even when quality looks similar on your five test cases?

## `E1` · Exam · 15 pts · W89 Fri

60 min. A prompt, an eval table and six failing cases.

1. **(7)** Diagnose why each case fails: instruction ambiguity, missing context, task too broad, output format, label definition, or genuinely ambiguous input.
2. **(5)** Fix the top three: rewrite the prompt or change the approach, with a reason.
3. **(3)** Say which failure no prompt change can fix, and what you'd do instead.
