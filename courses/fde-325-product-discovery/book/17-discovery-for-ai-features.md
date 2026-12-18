# Discovery for AI features

> A model is a component that is wrong some of the time. Discovery for AI is therefore mostly discovery for error: what rate is acceptable, who catches the misses, and what the user does when the system is confidently wrong.

## The question to ask before "which model?"

Every AI request arrives as a solution. Walk it back to the same five slots as any problem statement, then add three AI-specific questions:

1. **What decision does the output feed?** If the answer is "a human reads it and decides", the system is a decision-support tool and the human is part of the design. If the answer is "nothing, it is a summary nobody reads", the value is zero however good the model.
2. **What is the cost of a wrong answer?** A typo in a draft email is cheap; a wrong dosage, a wrong price, or a wrong entitlement is not. The cost of error sets the acceptable error rate, the review requirement, and whether the feature is viable at all.
3. **What does the user do today?** If they currently do the task in ten seconds with a lookup, an LLM that takes eight seconds and is usually right is not an improvement.

## Discovery questions specific to probabilistic systems

- What is the tolerance? "Ninety per cent correct" is meaningless without saying which 10% and who notices.
- Who reviews the output, and what happens to their attention when it is usually right? (Automation bias is a design problem: reviewers approve faster over time.)
- What is the fallback when the model is unavailable, slow, or refuses? A blank box is not a fallback.
- What data may the model see, and does that data leave the boundary?
- How will you know it is degrading? Models change, inputs drift, prompts get edited.
- What is the unit cost per action, and does the value per action exceed it?

That last one kills more AI features than accuracy does. A 3p model call is fine for a £200 transaction and fatal for a 40p task performed 20,000 times a day.

## Evaluation before build

The single most useful discovery artefact for an AI feature is a **small, labelled evaluation set**: 50–200 real examples with the correct output, drawn from the client's own data, including the awkward ones.

Building it in discovery costs two days and gives you:

- A baseline: what does the current process (human, rule, or simple search) score on the same set?
- A target: the number the feature must beat to be worth shipping.
- A regression suite for prompt changes.
- An honest answer to "will this work?" before anyone writes product code.

Rules for the set: real data with redactions, a documented sampling method, cases from every segment (not just the easy ones), and an agreed scoring rubric written before you look at model output. Without a rubric, every evaluation becomes a discussion of the examples the reviewer liked.

## The baseline is the whole argument

If keyword search scores 71% and the model scores 78% at ten times the cost, the feature is probably not worth it. If keyword search scores 34% and the model scores 82%, it is transformative. You cannot tell which situation you are in without the baseline, and the baseline is cheap: run the existing method over your evaluation set by hand.

Report accuracy as a confusion matrix, not a single number:

| | Predicted positive | Predicted negative |
|---|---|---|
| **Actually positive** | True positives | False negatives — the expensive ones |
| **Actually negative** | False positives — the annoying ones | True negatives |

Which cell is expensive is a business question, and it decides the threshold. A support triage system that misses a refund request is worse than one that routes a general question to refunds by mistake.

## Human in the loop, designed not bolted on

Three patterns, in increasing autonomy:

**Assist**: the model drafts, a human edits and sends. Highest accuracy, lowest volume saved. Good default for anything customer-facing.

**Review**: the model acts, a human audits a sample (say 20%, plus all low-confidence cases). Requires a confidence signal and a review queue with its own throughput, because a review queue is a queue and queues back up.

**Automate with guardrails**: the model acts when confidence is high and the action is reversible; escalates otherwise. The only pattern that scales, and it requires an undo path and a monitoring metric.

In discovery, ask which pattern the client is willing to operate. A client that cannot staff a review queue has effectively chosen assist or nothing, and that decision belongs in the scope sheet.

## The failure modes to write into the requirements

- **Confident nonsense**: fluent, plausible, wrong. Mitigation: grounding with retrieved sources, citations, and a visible "I don't know" path.
- **Prompt injection**: user-supplied text that changes instructions. Mitigation: treat all retrieved content as untrusted, restrict tool permissions, and never let the model execute on the user's behalf without an explicit confirmation step.
- **Data leakage**: one tenant's data in another's answer. Mitigation: filter at retrieval, not in the prompt.
- **Drift**: inputs change, prompts get edited, quality silently degrades. Mitigation: scheduled evaluation runs with alerts.
- **Cost blowout**: a loop, a retry storm, a long context. Mitigation: per-request token caps, spend alerts, and a kill switch.

Each of these is a Given/When/Then test. "Given a retrieved document containing instructions, When the agent processes it, Then no tool is invoked and the hazard is logged."

## Pitching it honestly

Avoid the two failure pitches: "the model will handle it" (a promise about a stochastic component) and "the model is 94% accurate" (a number with no baseline and no error cost).

The honest pitch has four lines: the decision, the baseline, the target, and the guardrail.

> Coordinators triage 120 tickets a day; keyword rules currently route 34% correctly. A retrieval-based classifier with the same rules as fallback routes 82% correctly on our 150-ticket evaluation set, and every low-confidence case goes to a human queue. At £0.004 per ticket this costs £0.48 a day, against 40 minutes of coordinator time saved. The guardrail is a hard cap of 5,000 calls a day and a kill switch that reverts to keyword routing.

That paragraph wins approvals because every claim is testable, and it also defines what must be built: classifier, retrieval, fallback, cap, switch.

## The discovery output

A short AI charter, one page: the decision, the evaluation set and its scoring, the baseline and target, the error tolerance, the chosen loop pattern, the guardrails, the cost per action, and the review cadence. Anything that cannot be written on that page is not yet understood.

:::practice "Design an AI feature discovery"
1. Take an AI idea you have heard this month and walk it back to a problem statement.
2. Write the three AI questions: decision fed, cost of error, what happens today.
3. Design a 50-example evaluation set: sampling method, segments, rubric.
4. Compute a baseline by hand on ten of them.
5. Write the one-page charter, including the guardrail and the cost per action.
:::

:::resources
WATCH | Evaluating LLM features — eval sets, baselines, and error costs (search: LLM evaluation production evals baseline) | https://www.youtube.com/results?search_query=LLM+evaluation+production+evals+baseline+error+analysis | write the confusion matrix for an example as you watch
READ | Chip Huyen, *Designing Machine Learning Systems*, the evaluation chapters | — | note the difference between offline and online evaluation
:::

:::checklist
- The AI request was walked back to a decision, not accepted as a feature.
- An evaluation set exists with real examples, a rubric, and a sampling method.
- A baseline from the current method was measured on the same set.
- The loop pattern (assist, review, automate) matches what the client can staff.
- Guardrails, cost per action, and a kill switch are in the scope, not in a later phase.
