# The probability of failure, in the small

> "One in a million" happens 86 times a day at scale. The arithmetic of rare events is the difference between a risk you accepted and a risk you did not notice.

FDE-240 is the probability course. This chapter is the small, unavoidable part: the handful of calculations that turn "unlikely" into a number, so that a decision about retries, ids, caches and backups can be made rather than felt.

## The three rules

1. **Complement:** `P(not A) = 1 − P(A)`. Rare-event questions are almost always easier this way.
2. **Independence:** `P(A and B) = P(A)·P(B)` when independent. Two independent 1% failures: both fail 0.01%.
3. **Union with independence:** `P(A or B) = 1 − (1 − P(A))(1 − P(B))`.

The third is the one that gets misused. For n independent attempts each with failure probability p, the chance that **at least one** fails is

```
1 − (1 − p)ⁿ
```

which for small p is approximately `n·p`. That approximation is the daily-work version of the union bound, and it is the source of "we have 1,000 requests a day and each has a 1-in-10,000 chance of a bad response, so about 0.1 bad responses a day".

## At-least-once, and the retry trap

A request with a 1% failure rate retried three times fails only if all three fail: `0.01³ = 10⁻⁶`. That looks like a fix, and for idempotent reads it is. For writes it converts a 1% error rate into duplicate orders, which is a worse problem — which is why the retry rule is "retry only idempotent operations, or make the operation idempotent with a key".

The probability maths is trivial; the interesting part is that `P(failure)` is not the only quantity. The correct question is `P(failure or duplicate)`, and the second term grows with retries.

## The birthday bound, with numbers

`P(no collision among n items in m slots) ≈ exp(−n²/(2m))`. For 50%, `n ≈ 1.177√m`.

| Width | Slots m | 50% collision at n ≈ | At 1,000 ids/day |
|---|---|---|---|
| 32-bit | 4.3 × 10⁹ | 77,000 | 77 days |
| 48-bit | 2.8 × 10¹⁴ | 20 million | 54 years |
| 64-bit | 1.8 × 10¹⁹ | 5.4 billion | 15,000 years |
| 128-bit | 3.4 × 10³⁸ | 2.2 × 10¹⁹ | effectively never |

This is why 32-bit random ids are a bug and 64-bit ones are not, and why truncating a UUID to 64 bits is a decision with a number attached rather than a style choice. Note also that 50% is not the right threshold for a production id: you want the probability over the system's lifetime to be negligible. At 10⁹ ids, a 64-bit space has collision probability about `10^18 / (2·1.8·10^19) ≈ 2.7%` — which is why some systems use 128 bits even though "64 is enough".

## Reliability in series and parallel

If a request needs three services in series, each 99.9% available, the end-to-end availability is `0.999³ = 99.7%` — about 26 hours of downtime a year instead of 9. If two replicas are in parallel with independent failure, availability is `1 − 0.001² = 99.9999%`, but only if the failover works and the failures are independent (a shared database is a common cause of correlated failure).

The formula is `1 − Π(1 − aᵢ)` for parallel and `Π aᵢ` for series, and the engineering lesson is that the number of serial dependencies is the dominant term. "Add a service" costs availability unless it is parallel and redundant.

## Expected cost, and the average that hides the tail

`E[X] = Σ x·P(x)`. A cache with a 90% hit rate and a 100 ms miss costs `0.9·1 + 0.1·100 ≈ 10.9 ms` average — but the p99 is the miss, at 100 ms, and the user experience is the tail. Averages are for capacity planning; percentiles are for user experience. Confusing them is how a system with a good average feels slow.

Two useful expectations:

- **Expected number of trials until success** with probability p is `1/p`. A 1-in-50 event takes 50 attempts on average, not 50 guarantees.
- **Expected number of hash probes** for a successful lookup with load factor α under chaining is about `1 + α/2`; under linear probing, `½(1 + 1/(1−α))`, which explodes as α → 1.

## Sampling error, briefly

A sample of n from a population has a standard error for a proportion of `√(p(1−p)/n)`. For p = 0.5 and n = 100, that is 5 percentage points; for n = 1,000, 1.6. So "the sample said 50%, the true value is 50% ± 10% at 95% confidence" (roughly 2 standard errors) — and a 2-point difference between two 100-sample surveys is noise.

This is the calculation behind "we asked ten users and they all wanted it". Ten users give a 95% interval from about 72% to 100%, which is compatible with almost any true preference. The maths does not say the survey is useless; it says the confidence must be stated.

:::box "Four numbers worth knowing by heart"
- `1 − (1 − p)ⁿ ≈ np` for small p — the at-least-once rule.
- 50% birthday collision at `1.177√m`.
- Availability in series multiplies; in parallel, failure probabilities multiply.
- Standard error of a proportion is `√(p(1−p)/n)`; 95% is about ±2 of those.
:::

:::practice "Put a number on it"
1. A job has a 0.5% chance of failing per run and runs daily. What is the chance of at least one failure in a year? With retries (independent) twice?
2. Your ids are 40-bit random. How many ids before a 1% chance of any collision? Use `n²/(2m) ≈ 0.01`.
3. Three services in series at 99.95%, 99.9% and 99.99%: what is the end-to-end availability, and how many minutes down per month?
4. A cache has a 95% hit rate, 2 ms hits and 200 ms misses. What is the average latency, and what would a user at p99 see?
5. A survey of 30 users finds 80% want a feature. Give the 95% interval and say what conclusion is actually supported.
:::

Rare events are not rare at scale; they are the normal case. The sums in this chapter are two lines each, and they turn a guess into a decision that can be reviewed.

:::resources
WATCH | The probability of failure, in the small — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+probability+failure+small | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
