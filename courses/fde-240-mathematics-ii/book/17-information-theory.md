# Information: surprise, entropy, and divergence

> "How much does this tell me?" has a precise answer. Information theory quantifies surprise, which makes it the right tool for evaluating models, designing metrics and understanding why some data is worth more than other data.

## Surprise, and why the logarithm

An event with probability p carries `−log₂ p` bits of surprise. A certain event carries zero; a coin flip carries one bit; an event with probability 1/1000 carries about ten bits.

Why the logarithm: independent events should add. Two coin flips have four outcomes and twice the information of one, and `log(1/(p₁p₂)) = log(1/p₁) + log(1/p₂)`. The logarithm is the only function that turns multiplication of probabilities into addition of information.

```python
import math
def surprise(p):
    return -math.log2(p)
```

That is the whole foundation. Everything else is an average or a comparison of these quantities.

## Entropy

Entropy is expected surprise:

```
H(X) = −Σ p(x) log₂ p(x)
```

A fair coin has 1 bit. A fair die has log₂6 ≈ 2.58 bits. A biased coin with p = 0.99 has about 0.08 bits, because you almost always know the answer.

Entropy is maximised when all outcomes are equally likely, and zero when one outcome is certain. It measures uncertainty, not importance: a random bit is uncertain and worthless; a predictable bit is certain and may be critical.

In engineering, entropy appears in compression (a file cannot compress below its entropy), in password strength (bits of entropy, not "complexity rules"), and in decision trees (choose the split that reduces entropy most).

## Cross-entropy and KL divergence

Two distributions over the same outcomes: the truth p, and your model q.

```
H(p, q) = −Σ p(x) log₂ q(x)       cross-entropy
D(p‖q)  = Σ p(x) log₂ (p(x)/q(x))  KL divergence
H(p, q) = H(p) + D(p‖q)
```

**Cross-entropy** is the average number of bits needed to encode events from p using a code designed for q. It is the standard loss for classification, and lower is better. It penalises confident wrong answers severely, which is why a model that says 0.99 for the wrong class gets a huge loss.

**KL divergence** is the extra bits caused by using q instead of p. It is always ≥ 0, equals 0 only when p = q, and is **not symmetric**: D(p‖q) ≠ D(q‖p). That asymmetry is a feature: D(p‖q) penalises q assigning near-zero probability to events p considers possible, which is why it is used to keep a model from being overconfident.

```python
def kl(p, q, eps=1e-12):
    return sum(pi * math.log2(pi / max(qi, eps)) for pi, qi in zip(p, q) if pi > 0)
```

The `eps` matters: log(0) is negative infinity, and a model that assigns zero probability to a real event has infinite loss. This is why implementations clip probabilities and why "the model was 100% sure and wrong" is not a metaphor.

## What this buys you in practice

**Evaluating classifiers.** Accuracy hides confidence. Cross-entropy tells you whether the model is right for the right reasons. A model with 90% accuracy and confident errors is worse in production than one with 88% and calibrated uncertainty.

**Calibration.** A model is calibrated if, among predictions it gives 70% confidence, about 70% are correct. Expected calibration error bins predictions and compares confidence with accuracy. Temperature scaling — dividing logits by a constant — often fixes it, and it is the cheapest improvement available to a model that is accurate but overconfident.

**Feature selection.** Mutual information between a feature and the target measures how much the feature tells you, including non-linear relationships that correlation misses. It is a better first pass than correlation for categorical and mixed data.

**Anomaly detection.** The surprise of an observation under a learned distribution is an anomaly score. A log line that the model assigns probability 10⁻⁹ is worth looking at, and this is how many log-anomaly systems work.

**Compression and storage.** Entropy gives a lower bound on how small data can get. If your logs compress to 10% and you are storing them raw, the entropy estimate tells you the size of the opportunity.

## Bits in passwords, and in keys

A password drawn uniformly from 10,000 words has log₂(10,000) ≈ 13.3 bits per word; four words is 53 bits. A random 12-character string from 94 characters is 78 bits but hard to remember.

The relevant number is not the rule set; it is the entropy of the generation process. "Must contain a symbol" reduces entropy when it forces a predictable pattern (capital first letter, `!` at the end), which is why password rules often make passwords weaker while making them harder to remember.

For a key or token, use a cryptographically secure generator and count bits, not characters. A 128-bit token from `secrets.token_urlsafe(16)` is 128 bits of entropy; a 16-character "random-looking" string from a weak generator may be far less.

## The limits

Information theory assumes you know the distribution. In practice you estimate it from data, and estimates of entropy from small samples are biased downward: with more categories than samples, entropy looks lower than it is.

KL divergence is undefined when q assigns zero where p is non-zero, and unstable when q is tiny. Always clip, and prefer smoothed estimates.

And information is not value. A bit that changes a decision is worth more than a thousand bits that confirm what you already believed. Entropy measures uncertainty, not usefulness; the two coincide often enough to be useful and diverge often enough to be careful.

## A short worked example

A support classifier assigns probabilities to four categories. The true label is "billing".

```
p = [0, 0, 1, 0]                  (one-hot truth)
q_good = [0.05, 0.05, 0.85, 0.05]
q_bad  = [0.001, 0.001, 0.997, 0.001]
```

Cross-entropy for q_good is `−log₂0.85 ≈ 0.23` bits. For q_bad it is `−log₂0.997 ≈ 0.004` bits. The overconfident correct answer has *lower* loss — cross-entropy rewards confidence when you are right. The asymmetry shows up when it is wrong: q_bad on a mislabelled example costs `−log₂0.001 ≈ 10` bits, which is why the loss punishes confident mistakes so hard.

This is the mechanism behind a model that looks excellent on average and fails catastrophically on the rare class. Average loss is dominated by the common case; the tail is where the damage is. Always look at per-class loss, not just the total.

:::practice "Measure information"
1. Compute the entropy of a fair coin, a fair die, and a coin with p = 0.9. Explain the ordering.
2. Take a text file. Estimate its entropy from character frequencies and compare with its compressed size.
3. Compute cross-entropy and KL divergence for a good and a bad predicted distribution over five classes.
4. Show that KL is not symmetric with a two-outcome example, and explain which direction penalises overconfidence.
5. Compute mutual information between a categorical feature and a binary target in a dataset you have.
6. Estimate the entropy of a password scheme you use, and compare it with a four-word passphrase.
:::

:::resources
WATCH | Information: surprise, entropy, and divergence — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+information+surprise+entropy+divergence | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I know entropy is expected surprise, and that it bounds compression.
- I use cross-entropy for classification loss and understand why it punishes confident errors.
- I clip probabilities before taking a logarithm, and I check per-class loss, not just the mean.
:::
