# Conditioning and Bayes

> "Given that" is where most real questions live. Bayes is just the arithmetic of updating a belief with evidence.

Conditional probability is the probability of A when you already know B happened:

P(A | B) = P(A ∩ B) / P(B), for P(B) > 0.

The denominator renormalises the sample space: given B, the only outcomes that matter are those in B, and they must sum to one.

## The multiplication rule and the tree

Rearranged, P(A ∩ B) = P(A | B) P(B). Chain it:

P(A ∩ B ∩ C) = P(A) P(B | A) P(C | A ∩ B).

This is how you reason about sequences. A deploy succeeds with probability 0.98; given success, the smoke test passes with 0.99; given both, the client's acceptance check passes with 0.95. All three: 0.98 × 0.99 × 0.95 ≈ 0.922. The chain makes the weakest link visible.

A probability tree is the same computation drawn: branches multiply along a path, and leaves with the same outcome add.

## Total probability

If B₁…Bₙ partition the sample space (exactly one occurs), then

P(A) = Σ P(A | Bᵢ) P(Bᵢ).

This is how you compute an overall rate from subpopulation rates — and how you avoid the base-rate fallacy.

## Bayes

P(B | A) = P(A | B) P(B) / P(A),

with the denominator expanded by total probability. In words:

posterior = likelihood × prior / evidence.

The prior is what you believed before the evidence; the likelihood is how well the evidence fits each hypothesis; the posterior is the updated belief. The evidence term is a normaliser, and computing it is often the whole difficulty.

## The medical test, done properly

A disease affects 1 in 1,000 people. A test is 99% sensitive (positive if you have it) and 99% specific (negative if you do not). You test positive. What is the probability you have the disease?

Most people say 99%. Compute:

- Prior: P(D) = 0.001, P(no D) = 0.999.
- Likelihood: P(+ | D) = 0.99, P(+ | no D) = 0.01.
- Evidence: P(+) = 0.99 × 0.001 + 0.01 × 0.999 = 0.00099 + 0.00999 = 0.01098.
- Posterior: 0.00099 / 0.01098 ≈ 0.0902.

About 9%. The false positives from the healthy majority (9.99 per 1,000) swamp the true positives (0.99 per 1,000). This is not a paradox; it is what a rare condition does to a test with a 1% false-positive rate.

:::box warn "The base-rate fallacy in engineering"

The same arithmetic governs alerts. An alert with 99% sensitivity for a real outage, fired against a system that is healthy 99.9% of the time with a 1% false-positive rate, will be wrong most of the time it fires. If your on-call rotation ignores alerts, compute the base rate before blaming the people.

:::

## Odds form

Bayes is often easier in odds:

posterior odds = prior odds × likelihood ratio.

Prior odds 1:999; likelihood ratio 0.99/0.01 = 99; posterior odds 99:999 ≈ 1:10.09, i.e. probability ≈ 0.0902. The odds form makes the update visible: a strong test multiplies the odds by 99, but starting from 1:999 still leaves you at about 1:10.

## Conditional independence, again

Two events can be dependent unconditionally but independent given a third. A cough and a fever are correlated in the population, but independent given "has flu". This is the structure that makes naive Bayes work, and the reason "naive" is in the name: it assumes features are independent given the class, which is usually false and often still useful.

The practical warning: conditional independence is a modelling assumption. Check it when the stakes are high, and never assume it because the formula is convenient.

## Updating repeatedly

Bayes composes: today's posterior is tomorrow's prior. If two independent tests both come back positive:

Prior odds 1:999 × 99 × 99 ≈ 9,801:999 ≈ 9.8:1, probability ≈ 0.907.

Two tests, not one, because the evidence accumulates multiplicatively in the odds. This is also why a weak signal repeated many times can become strong — and why a biased signal repeated many times becomes confidently wrong.

:::practice
An alert fires when latency exceeds a threshold. 2% of healthy hours exceed it; 80% of unhealthy hours do. The system is unhealthy 1% of the time. Compute P(unhealthy | alert) by hand, then decide whether this alert is worth waking someone for. What would you change: sensitivity, specificity, or the prior?
:::

:::resources
WATCH | Conditioning and Bayes — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+conditioning+bayes | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I write the conditioning event explicitly before computing.
- I use a tree for sequences and total probability for mixtures.
- I compute the evidence term rather than guessing it.
- I check base rates before believing a positive test or an alert.
- I know that conditional independence is an assumption, not a fact.
:::
