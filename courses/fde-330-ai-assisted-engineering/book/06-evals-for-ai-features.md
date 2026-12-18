# 6 · Evals for AI features

> A demo shows that it can work. An eval tells you how often it does, on which inputs, and whether your change made it worse.

## Why ordinary tests are not enough

A function that sums a list has a specification you can enumerate. A feature that classifies a support ticket, extracts fields from an invoice, or answers a question from documents does not: the input space is open, the output is graded, and the same input can produce different output tomorrow because the provider updated the model.

So the testing problem changes shape. You are no longer asking "does it satisfy the contract?" but "what fraction of realistic cases does it get right, and is that fraction good enough to ship?" That is an eval: a fixed set of cases, a scoring rule, a baseline, and a threshold that blocks a release.

Without one, prompt changes are made by vibes. Someone tweaks the system prompt to fix one complaint, ships it, and silently breaks forty other cases. This is the most common failure in AI product work, and it is entirely preventable.

## Building the case set

Start from reality, not imagination. The best sources, in order:

1. **Production failures.** Every wrong answer a user reports becomes a case with its expected output. This set grows forever and is the most valuable asset the feature has.
2. **The help desk.** Real questions, real phrasing, real typos.
3. **Edge cases from the domain.** Empty input, a 40-page document, two languages in one sentence, a table where prose is expected, a prompt injection attempt.
4. **Synthetic cases**, generated to fill categories, clearly marked as synthetic and reviewed by a human before use.

A workable first set is 30–50 cases. Fewer cannot distinguish a real improvement from noise; more is expensive to label before you know what "good" means.

Label the categories, not just the answer. Typical categories for a document extraction feature: `clean`, `scanned`, `multi_page`, `foreign_language`, `missing_field`, `injection`. Category-level accuracy tells you *where* the feature fails, which is what you need to fix it. An overall 88% can hide 100% on clean documents and 40% on scans.

Hold out a slice. If you tune the prompt against all 50 cases, you have trained on the test set in the crudest possible way. Keep 20% untouched until you are deciding whether to ship.

## Scoring

Scoring is where evals go wrong. Three levels, in increasing difficulty:

**Exact match.** The output must equal the expected string. Fine for classification with a fixed label set, useless for free text.

**Structural assertions.** The output must parse as JSON, contain a required key, have a value from an allowed set, cite a document id that exists. This is the workhorse: cheap, deterministic, and it catches most real breakage.

**Graded quality.** A rubric with 1–5 levels, applied by a human or a model. Necessary for tone and usefulness, expensive, and noisy. Use it for the slice where it matters, not for everything.

A good eval mixes them. For a summariser: structural check (length, no invented names), fact check against the source (every number in the summary appears in the source), and a rubric on 20 hand-scored cases.

Never score with a substring match on free text. "Refund approved" contains "fund approved"; "not eligible" contains "eligible". Exact-match scoring on prose produces numbers that move for the wrong reasons.

## Model-graded rubrics

Using a model to grade is legitimate and common, with conditions:

- **Calibrate first.** Score 30 cases yourself, then compare the grader's scores. Report agreement. If agreement is below about 80% on the dimension you care about, the rubric is ambiguous or the grader is wrong; fix the rubric before trusting the number.
- **Give the rubric, not the question.** "Score 1 if the answer contains a clause id that appears in the source; 0 otherwise" beats "is this a good answer?".
- **Pin the grader model and version.** A grader update is a measurement change, and it will look like a product regression.
- **Keep a human-scored subset.** It is your anchor when the grader drifts.

A model-graded eval is a measurement instrument. Treat it like a scale: calibrate it, note its error, and do not compare readings taken on different instruments.

## The gate

An eval that does not block anything is a report. The gate is the rule that turns it into a test:

```
overall accuracy >= 0.90
every category >= 0.80
injection category = 1.00
p95 latency <= 2.5s
cost per 1,000 calls <= $4.00
```

Put it in CI. A prompt change opens a PR; CI runs the eval; the PR fails if the numbers drop. Now prompt engineering has the same safety net as code, and the conversation changes from "this feels better" to "this is better on scans and 3 points worse on missing fields; is that a trade we want?".

Two rules for the gate. First, record the baseline: the numbers for the current production prompt, model and version. Without it, "90%" is meaningless. Second, pin the model. Providers update models; an update you did not choose is a production change nobody reviewed, and it can move your numbers by ten points overnight.

## What evals cannot tell you

An eval measures what you thought to measure. It will not tell you that users find the feature annoying, that the latency is unacceptable on mobile, or that the output is correct but useless. Those need user research and product judgement.

It also will not catch a category you never imagined. This is why the case set must grow from production failures, and why a small set of real user sessions is worth more than a thousand synthetic examples.

And it will not stay valid. Inputs drift, documents change format, the domain adds a product line. An eval set is a living artefact with an owner and a review cadence, not a one-off script.

## A worked example

A feature extracts `invoice_number`, `date`, `total` and `currency` from PDFs. The team has 60 labelled cases across four categories.

Baseline: overall 0.78. Clean 0.95, scanned 0.62, multi-page 0.70, foreign 0.55. Structural failures: 9 cases return invalid JSON; 4 return the total as a string with a currency symbol.

First fix: schema validation with one repair retry. Result: overall 0.83, invalid JSON down to 2. Second fix: send the first page as an image for scanned documents. Overall 0.88, scanned 0.85. Cost per call rises 40%, latency p95 rises from 1.8s to 3.1s — which fails the latency gate. The team ships the schema fix, defers the image path, and opens a ticket to test a cheaper OCR pre-pass.

This is what an eval buys: a decision with numbers attached, including the trade-offs, instead of an argument.

:::resources
WATCH | Hamel Husain — Your AI product needs evals | https://www.youtube.com/results?search_query=hamel+husain+your+ai+product+needs+evals | 45 min; the canonical talk
WATCH | OpenAI — Evaluating AI systems | https://www.youtube.com/results?search_query=openai+evaluating+ai+systems+evals | 30 min; practical harness design
READ | Hamel Husain — "Creating a LLM-as-a-judge that works" | https://hamel.dev/blog/posts/llm-judge/ | calibration, with code
:::

:::practice "Thirty cases"
Pick any classification task you can label yourself (support ticket priority, expense category, language detection). Build 30 cases across four categories, write a script that scores exact match and per-category accuracy, and record a baseline with two different prompts. Gate at 0.85 overall and 0.75 per category. Which prompt passes, and what does the failure list tell you?
:::

:::checklist
- Cases come from production, with categories.
- A held-out slice exists and is untouched.
- Scoring is exact, structural, or a calibrated rubric — never substring.
- There is a baseline and a pinned model version.
- The gate blocks a merge.
- The eval set has an owner and a review date.
:::
