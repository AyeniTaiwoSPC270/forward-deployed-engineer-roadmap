# Tests, errors, and decisions

> A statistical test does not tell you whether you are right. It tells you how surprising your data would be if nothing were happening, which is a narrower and more useful question.

## The logic in one page

A test starts with a **null hypothesis** H₀: no effect, no difference, the default. You compute a **test statistic** from your data. You ask how often a statistic at least that extreme would occur if H₀ were true. That frequency is the **p-value**.

If the p-value is below a threshold α, you **reject** H₀. Otherwise you **fail to reject** it. Note the asymmetry: you never accept H₀, you only fail to find evidence against it. "No significant difference" is not "no difference"; it may be "not enough data".

```python
from statistics import mean
import random, math

def two_proportion_z(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0
    return (p1 - p2) / se
```

The z-score tells you how many standard errors apart the two proportions are. |z| > 1.96 is roughly p < 0.05 for a two-sided test, which is where the magic number comes from.

## Two errors, and the trade between them

| | H₀ true | H₀ false |
|---|---|---|
| Reject H₀ | Type I error (α) | correct (power) |
| Fail to reject | correct | Type II error (β) |

**Type I**: a false alarm. You ship a change that does nothing, or worse, you page someone at 3 a.m. for noise. Controlled by α.

**Type II**: a missed effect. You abandon a feature that worked, or you conclude there is no problem when there is. Controlled by power = 1 − β.

The trade is real: for a fixed sample size, lowering α raises β. The only way to improve both is more data or less noise. That is why "just use a stricter threshold" is not a strategy, and why sample-size calculation comes before the experiment.

## Power, computed properly

For a two-proportion test, the sample size per arm is approximately

```
n ≈ (z_(1-α/2) + z_(1-β))² × [p1(1-p1) + p2(1-p2)] / (p1 - p2)²
```

With α = 0.05 and power 0.8, the z terms are about 1.96 and 0.84, and the sum squared is about 7.85.

```python
def n_per_arm(p1, p2, alpha=0.05, power=0.8):
    z_a, z_b = 1.96, 0.84
    return math.ceil((z_a + z_b) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2)
```

Detecting a move from 5% to 5.5% needs about 31,000 per arm. Detecting 5% to 6% needs about 7,500. The nonlinearity is brutal: small effects need enormous samples, and that is a fact about information, not about effort.

If the required n exceeds your traffic, you have three honest options: measure a bigger effect (change the product more), measure a proxy metric with less noise, or do not run the test — decide on judgement and say so.

## What p-values are not

Five misreadings, all common.

**Not the probability the null is true.** It is P(data this extreme | null), not P(null | data).

**Not the probability you are wrong.** The posterior depends on your prior and on the base rate.

**Not a measure of effect size.** A tiny, irrelevant difference becomes significant with enough data. Always report the effect and its interval.

**Not comparable across studies with different n.** p = 0.04 from 50 users and from 5 million users mean very different things.

**Not robust to peeking.** If you check repeatedly and stop when p < 0.05, α is no longer 0.05; it can exceed 0.2. Fix the sample size in advance, or use a sequential method designed for it.

## Effect size and intervals

The reporting that decision-makers can use:

```
Conversion: 5.0% → 5.4%, difference +0.4 pp
95% CI: [0.05, 0.75] pp, n = 40,000 per arm, p = 0.02
```

Four numbers and a sentence. The interval says how precisely you know the effect; the point estimate says how big it might be; the p-value says the result is unlikely to be pure noise. If the interval includes a loss, the honest conclusion is "probably positive, possibly not", and the decision depends on the cost of being wrong.

For a continuous metric, use the difference in means with a t-interval, or a bootstrap interval when the distribution is skewed — which latency always is.

## Multiple comparisons

Test twenty independent hypotheses at α = 0.05 and the chance of at least one false positive is 1 − 0.95²⁰ ≈ 64%. Dashboards with fifty metrics, segmentation by ten cohorts, and "we also checked mobile" all multiply the chances.

Three responses.

**Pre-register the primary metric and the segments.** One primary, a few secondary, everything else exploratory and labelled as such.

**Correct the threshold.** Bonferroni divides α by the number of tests (conservative); Benjamini–Hochberg controls the false discovery rate (usually more useful).

**Replicate.** A finding that survives an independent run is worth more than any correction.

The professional habit: state how many comparisons you made, and which were pre-planned. That sentence alone prevents most of the embarrassment.

## Tests you will actually run

**Two proportions** for conversion, activation, error rate.

**Two means (Welch's t)** for continuous metrics with unequal variance; it does not assume equal spread and is the safe default.

**Paired test** when the same units are measured twice — before/after on the same users, or the same benchmark on two builds. Pairing removes between-unit variance and can turn an impossible test into an easy one.

**Chi-square** for independence in a contingency table: are failures independent of browser?

**Non-parametric** (Mann–Whitney, bootstrap) when the distribution is skewed or the sample is small. Latency is the canonical case.

```python
# Welch's t, without scipy
def welch(a, b):
    ma, mb = mean(a), mean(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    se = math.sqrt(va / len(a) + vb / len(b))
    return (ma - mb) / se if se else 0.0
```

## A decision procedure

1. State the decision the data will inform, and what would change your mind.
2. Choose the metric and the smallest effect worth detecting.
3. Compute the sample size; check you can get it in a reasonable time.
4. Fix the duration and the analysis before looking.
5. Run it, then look once.
6. Report the effect, the interval, n, and the number of comparisons.
7. Decide, and write down the decision and its reasoning.

Steps 1–4 take an hour and prevent most of the mistakes in this chapter. Step 5 is the discipline that keeps the p-value meaningful.

:::practice "Run one test properly"
1. Take a metric you can measure. State the smallest effect worth detecting and why.
2. Compute the sample size for 80% power. Compare with the data you can realistically collect.
3. Simulate two samples under the null and compute the p-value. Repeat 1,000 times and check that about 5% are below 0.05.
4. Simulate an effect and measure power at your sample size. Compare with the calculation.
5. Run twenty null tests and count the "significant" ones. Explain the number.
6. Write a results paragraph with effect, interval, n and comparisons for a test you have run.
:::

:::resources
WATCH | Tests, errors, and decisions — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+tests+errors+decisions | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I compute power before the test, and I state the smallest effect I care about.
- I report effects and intervals, not p-values alone.
- I fix the sample size in advance and do not peek.
:::
