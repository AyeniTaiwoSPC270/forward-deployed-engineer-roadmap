# 16 · Shipping an AI feature

> Everything in this book converges on one moment: a model is in the request path, a customer is waiting, and you are accountable for what it says.

## The difference between a demo and a feature

A demo has one happy path, a curated input set, and a person narrating. A feature has hostile inputs, a latency budget, a cost per user, an error path, a privacy obligation, and a support process for when it is wrong.

The gap between them is not model quality. It is engineering around the model, and it is where most AI features fail. This chapter is the checklist you run before the feature meets a customer.

## 1. The contract

Write down, in one page:

- **What the feature does**, in one sentence a customer would recognise.
- **What it does not do**, explicitly. ("It extracts totals; it does not validate them against the ledger.")
- **The input contract**: formats, size limits, languages, what is rejected and how.
- **The output contract**: schema, required fields, what "unknown" looks like.
- **The failure contract**: what the user sees when the model fails, times out, or is unavailable.

The failure contract is the one teams skip and customers remember. A spinner that spins forever is a worse experience than "we could not read this invoice; enter the total manually."

## 2. The eval gate

Before the feature ships, it has:

- A case set of at least 30 real cases, categorised.
- A recorded baseline with the exact model version.
- A scoring rule that is exact or structural, plus a calibrated rubric where needed.
- A threshold that fails CI.
- A held-out slice that was not used for prompt tuning.

If you cannot state the feature's accuracy on a fixed set, you do not know what you are shipping. "It seemed good in testing" is not a number.

## 3. Latency and cost

Measure both, at p50 and p95, on production-shaped input:

| Dimension | What to measure | Typical budget |
|---|---|---|
| Time to first token | Streaming starts | < 800 ms |
| Total latency | Full response | < 5 s, or async |
| Cost per call | Input + output tokens | Depends on volume |
| Cost per user per month | Calls × cost | Must be inside the price |
| Retry rate | Calls needing repair/repeat | < 5% |

An AI feature with a $0.40 cost per call and 50,000 calls a month is $20,000 a month. That number has to be in the pricing model before the feature ships, not after the first invoice. The same feature with a $0.004 model and a stricter schema might cost $200 — worse accuracy, better business.

Three levers, in order of effect: shorter context (fewer tokens), smaller model for easy cases (routing), caching (identical or near-identical requests). All three are engineering, and all three are measurable with the eval from step 2.

## 4. Failure and fallback

Design the failure path before the happy path:

- **Timeout**: return a partial result with a clear label, or a manual path.
- **Invalid output**: one repair attempt, then fail gracefully.
- **Low confidence**: ask the user to confirm rather than guessing.
- **Provider outage**: queue the request, or degrade to a deterministic fallback.
- **Rate limit**: back off with jitter, and cap queue depth.

Every one of these needs a test. A feature that has never been tested with a 500 from the provider is not shipped; it is hoped.

## 5. Data and privacy

- What is sent to the provider, field by field.
- Whether the provider retains or trains on it, and where that is configured.
- Whether the contract permits it, and where that is written.
- Retention of prompts and outputs on your side, and the delete path.
- Redaction before sending, and what it removes.
- Access control on the logs: they contain customer text.

If the feature sends customer content, this section is reviewed by someone who is not you. That review is cheap before launch and expensive after an incident.

## 6. Safety and abuse

- **Injection**: content the model reads can contain instructions; treat all retrieved text as untrusted (chapter 7).
- **Output handling**: model output is untrusted input to the next system. Escape it, validate it, never `eval` it.
- **Rate limits per user**, to bound cost and abuse.
- **Allowlists** for tools and external calls.
- **Refusal behaviour**: what the feature does with requests it should not serve, and whether that is tested.

## 7. Observability

You cannot debug what you did not record. Log, with redaction:

- The model and version.
- Token counts, latency, cost.
- The template/prompt version.
- A hash of the input, or the redacted input.
- The output, and whether it passed validation.
- The eval score, sampled, for a live quality signal.

Dashboards should answer: is accuracy drifting, is cost drifting, which category is failing, which prompt version is live. If the provider updates the model under you, this is how you find out before the customer does.

## 8. Rollout

- **Shadow**: run the feature on live traffic without showing the output; compare with the human baseline.
- **Internal**: employees first, with a feedback button.
- **Canary**: 5% of users, with automatic rollback on error rate or eval score.
- **Full**: after a week of clean canary.

Each stage has an exit criterion written in advance. "It seems fine" is not a criterion; "error rate below 1%, p95 under 4 s, eval score within 2 points of baseline for 48 hours" is.

## 9. Support and iteration

The feature will be wrong in ways you did not predict. Plan for it:

- A feedback control in the UI ("this is wrong" with an optional correction).
- A weekly review of failures, adding each to the eval set.
- A named owner, and a cadence for prompt and model updates.
- A changelog the support team can read.

The feedback loop is the feature's immune system. Without it, the eval set freezes at launch and the product drifts.

## 10. The launch review

One page, ten questions, answered honestly:

1. What does it do, and what does it not do?
2. What is the accuracy, on how many cases, with which model version?
3. What is the p95 latency and the cost per call?
4. What happens when the provider fails?
5. What data leaves our boundary, and who approved it?
6. What can an injected document make it do?
7. What is logged, and who can read it?
8. What is the rollback, and who can trigger it?
9. Who owns it after launch?
10. What would make us turn it off?

If any answer is "we'll figure it out", the feature is not ready. This is the same discipline as a security review or a migration plan, applied to a component that is probabilistic — which is precisely why it needs more discipline, not less.

## The through-line

Every chapter in this book has been one idea in different clothes: **the model produces candidates, and engineering is the process that turns a candidate into something you can stand behind.** Specification makes the candidate relevant. Context makes it fit. Verification makes it true. Review makes it maintainable. Evals make it measurable. Security makes it safe. Teams make it sustainable. And measuring yourself makes sure that the person accountable is still growing, not just approving.

By 2029 the tools will be better and the specific failures will change. The discipline will not. A feature is shipped when you can describe its behaviour, measure its accuracy, bound its cost, explain its failures, and name the person who owns it. That is what an FDE is paid for, and it is what this course is asking you to demonstrate.

:::resources
WATCH | OpenAI — Shipping production AI features | https://www.youtube.com/results?search_query=shipping+production+ai+features+llm | 30 min; the operational view
WATCH | Chip Huyen — Designing machine learning systems | https://www.youtube.com/results?search_query=chip+huyen+designing+machine+learning+systems+talk | 45 min; drift, monitoring, and the data flywheel
READ | Chip Huyen — "Building A Generative AI Platform" | https://huyenchip.com/2024/07/25/genai-platform.html | the architecture behind a shipped feature
:::

:::practice "Launch review"
Take a feature you have built in this programme. Answer the ten questions in writing, with numbers. Where you cannot answer, that is the next lab. Then have someone else read it and try to break the feature using only the document.
:::

:::checklist
- The contract names what it does not do.
- The eval has a baseline, a threshold and a held-out slice.
- Latency and cost are measured and fit the price.
- Every failure path has a test.
- Data sent to the provider is documented and approved.
- Injection, output handling and rate limits are covered.
- Shadow, canary and rollback are planned.
- There is an owner and a feedback loop.
:::
