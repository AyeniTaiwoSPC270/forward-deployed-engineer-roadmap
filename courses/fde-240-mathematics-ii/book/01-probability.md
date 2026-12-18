# Probability, counting, and the sample space

> Probability is not a feeling about the future. It is a number assigned to a set of outcomes, under rules that can be checked.

Most engineers use probability as a vocabulary — "probably fine", "unlikely to happen" — until a model produces a number and they have no way to tell whether it is plausible. This chapter rebuilds the number from the beginning, because every later chapter depends on it.

## The sample space

A probability model has three parts:

1. **The sample space** Ω: the set of all outcomes that could occur, exactly one of which will.
2. **The events**: subsets of Ω we care about.
3. **The probability measure** P: a function from events to numbers in [0, 1], with P(Ω) = 1 and additivity for disjoint events.

The sample space must be chosen so that outcomes are mutually exclusive and collectively exhaustive. Get that wrong and every number afterwards is wrong, no matter how careful the arithmetic.

Rolling one fair die: Ω = {1, 2, 3, 4, 5, 6}, each outcome probability 1/6. The event "odd" is {1, 3, 5}, probability 3/6.

Two dice: Ω has 36 ordered pairs, not 21 unordered sums. The distinction matters: the sum 7 has six representations, while the sum 12 has one. Treating sums as equally likely is the most common error in introductory probability, and it is a modelling error, not an arithmetic one.

## Three rules that generate the rest

- **Complement.** P(not A) = 1 − P(A). Use it whenever "at least one" appears.
- **Addition.** P(A ∪ B) = P(A) + P(B) − P(A ∩ B). Subtract the overlap once.
- **Multiplication** for independent events: P(A ∩ B) = P(A)P(B). Independence is a claim about the model, not a default.

Everything else — conditional probability, Bayes, expectation — follows from these.

:::box note "At least one"

P(at least one) = 1 − P(none) is almost always the easier computation. A service with 99.9% availability per request fails at least once in 1,000 requests with probability 1 − 0.999¹⁰⁰⁰ ≈ 0.632. The complement turns a sum over 1,000 cases into one multiplication.

:::

## Counting

When outcomes are equally likely, probability is counting:

- **Ordered, with replacement**: n^k.
- **Ordered, without replacement**: n! / (n − k)!.
- **Unordered, without replacement**: C(n, k) = n! / (k!(n − k)!).

A team of 12 needs a 3-person on-call rotation where order does not matter: C(12, 3) = 220. If the three roles differ (primary, secondary, escalation), it is 12 × 11 × 10 = 1,320, because order now matters.

The binomial coefficient appears whenever you count "how many ways can k of n things happen", which is the backbone of the distributions in Chapter 4.

## Independence, and why it is dangerous

Two events are independent when P(A ∩ B) = P(A)P(B). This is a strong claim. It fails whenever the events share a cause.

- **True independence**: two independent coin flips.
- **False independence**: "the primary database and the replica are both up" — they share a network, a rack, or a deployment. Their failures are correlated, which is why redundancy without failure-domain separation does not reduce risk the way the multiplication suggests.
- **Conditional independence**: given the state of the network, the two databases fail independently. That is a different and often more useful claim.

In practice, the question is not "are these independent?" but "what do they share?". Correlated failure is the single most expensive modelling mistake in reliability engineering.

## A worked example: the birthday problem

With 23 people, the probability that two share a birthday is about 0.507. The complement is easier: P(no match) = (365/365)(364/365)…(343/365) ≈ 0.493.

The lesson is not the number; it is the shape. "At least one collision" grows faster than intuition because the number of *pairs* grows quadratically. The same shape appears in hash collisions, duplicate records, and idempotency keys — anywhere the question is "does any pair coincide?".

:::practice
Compute, by hand, the probability that a 6-character lowercase alphanumeric id (36 symbols) collides somewhere in a set of 10,000 ids, using the complement and the approximation P(no collision) ≈ exp(−n(n−1)/(2·36⁶)). Then check it in Python. Is the answer acceptable for a primary key?
:::

## What probability is not

It is not a property of a single event. A fair coin does not "remember" that it landed heads four times; the next flip is still 1/2 under the model. The confusion is so common it has a name — the gambler's fallacy — and its cousin, the hot hand, appears wherever people watch streaks.

It is also not a statement about your confidence unless you define the model that way. "There is a 30% chance the project ships on time" is a judgment, not a frequency, and it cannot be checked by repetition. That is fine, as long as you know which kind of probability you are using.

:::resources
WATCH | Probability, counting, and the sample space — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+probability+counting+sample+space | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can write the sample space for a problem before computing anything.
- I use the complement for "at least one".
- I subtract the overlap in P(A ∪ B).
- I ask what two "independent" failures share.
- I can compute C(n, k) and know when order matters.
:::

:::pullquote

The hardest part of probability is not the arithmetic. It is agreeing on what could happen.
