# FDE-240 — Answer book

Model answers for E40. Numbers are rounded for reading; the arithmetic shown is what earns the marks.

---

## Section A — Concepts

### A1

The sample space Ω is the set of all possible outcomes of an experiment. An event is a subset of Ω. For events A and B,

P(A ∪ B) = P(A) + P(B) − P(A ∩ B).

The intersection is subtracted because adding P(A) and P(B) counts every outcome in A ∩ B twice; subtracting it once restores each outcome to a single count.

### A2

Most traffic is legitimate: 98% of 1,000 transactions are 980 legitimate and 20 fraudulent. The test flags 10% of the 980 legitimate (98 false alarms) and 90% of the 20 fraudulent (18 true positives). So 98 of the 116 flags are false: the posterior probability of fraud is

P(fraud | flagged) = 0.9 · 0.02 / (0.9 · 0.02 + 0.1 · 0.98) = 0.018 / 0.116 ≈ **0.1552**.

About 15.5%, not 90%. The base rate dominates because the legitimate class is 49 times larger.

### A3

The sample mean x̄ is itself estimated from the data, so the deviations xᵢ − x̄ are slightly too small — they are constrained to sum to zero, leaving n − 1 degrees of freedom. Dividing by n − 1 makes the estimator unbiased: E[s²] = σ². Dividing by n underestimates the population variance on average, which makes standard errors and intervals too narrow.

### A4

Correct: if we repeated this sampling procedure many times, about 95% of the intervals constructed this way would contain the true mean checkout time. Incorrect: "there is a 95% probability that the true mean lies in (38.9, 45.1)." The true mean is a fixed number; it is either in this particular interval or not. The probability belongs to the procedure, not to this realised interval.

### A5

Cosine compares direction and ignores magnitude, so it is better when document length is noise — a short and a long article on the same topic should score as similar. Euclidean distance also penalises magnitude, so a long document drifts away from a short one even when the topic matches. Cosine hides magnitude when magnitude is the signal: a document that mentions a topic once and one that mentions it fifty times can have nearly identical cosine if the surrounding vocabulary is similar, which is wrong for intensity, frequency, or anomaly detection.

### A6

An eigenvector of A is a non-zero vector v whose direction is unchanged by A: Av = λv for some scalar eigenvalue λ. Most vectors are rotated by A; eigenvectors are the directions A merely stretches or flips. PCA looks for the directions in which the data varies most, and those directions are the eigenvectors of the covariance matrix; using the original axes would measure variance along arbitrary coordinate directions that mix the real sources of variation.

---

## Section B — Computation

### B1

X ~ Binomial(n = 12, p = 0.25).

P(X = 3) = C(12,3) · 0.25³ · 0.75⁹ = 220 · 0.015625 · 0.075085 ≈ **0.2581**.

Mean = np = 12 · 0.25 = **3**.
Variance = np(1 − p) = 12 · 0.25 · 0.75 = **2.25**.
Standard deviation = √2.25 = **1.5**.

### B2

λ = 4.

P(0) = e⁻⁴ ≈ **0.0183**.

P(≥ 2) = 1 − P(0) − P(1) = 1 − e⁻⁴ − 4e⁻⁴ = 1 − 5e⁻⁴ ≈ 1 − 0.0916 = **0.9084**.

### B3

SE = s/√n = 8/5 = **1.6 s**.
Margin = 1.96 · 1.6 = **3.136 s**.
95% CI = 42 ± 3.136 = **(38.864, 45.136)** seconds.

With n = 100 the SE is 8/10 = 0.8 s and the margin is 1.568 s: the interval **halves in width**, because width scales with 1/√n. Quadrupling the sample buys a factor of two in precision, not four.

### B4

p̂ = 18/20 = 0.9, z = 1.95996, z² = 3.8415.

Denominator = 1 + z²/n = 1 + 3.8415/20 = 1.19208.
Centre = (p̂ + z²/(2n)) / denominator = (0.9 + 0.09604)/1.19208 = 0.83555.
Half-width = z · √(p̂(1−p̂)/n + z²/(4n²)) / denominator
= 1.95996 · √(0.0045 + 0.002401)/1.19208
= 1.95996 · 0.08307/1.19208 ≈ 0.13658.

Wilson 95% CI ≈ **(0.6990, 0.9721)**.

The textbook interval gives 0.9 ± 1.96·√(0.09/20) = 0.9 ± 0.1316, i.e. (0.768, 1.032) — an upper bound above 1, which is impossible. Wilson stays inside [0, 1] and behaves sensibly near 0 and 1, where the normal approximation to the binomial is poor.

### B5

det(A) = 2·3 − 1·5 = 6 − 5 = **1**.

A⁻¹ = (1/det) · [[3, −1], [−5, 2]] = **[[3, −1], [−5, 2]]**.

x = A⁻¹b = [3·4 + (−1)·11, −5·4 + 2·11] = [12 − 11, −20 + 22] = **[1, 2]**.

Check: 2·1 + 1·2 = 4 ✓; 5·1 + 3·2 = 11 ✓.

---

## Section C — Diagnosis

### C1

**Cause.** The reported metric is accuracy on a class-imbalanced problem. Always predicting "legitimate" already scores 98%; the model's 90% is worse than that trivial baseline on accuracy, and the flag has low precision.

**Next observation.** Compute the confusion matrix at the shipped threshold: precision = TP/(TP+FP) = 0.018/0.116 ≈ **15.5%**, plus recall (90%) and the false-positive volume per day.

**Fix.** Report precision, recall, and the false-positive count at the operating threshold; choose the threshold from the cost of a missed fraud versus a blocked customer, not from accuracy. If the model cannot beat 98% accuracy, it has no demonstrated value.

### C2

**Cause.** With 4 million users the standard error is tiny, so a real but operationally trivial 0.2% relative lift becomes statistically significant. Significance answers "is the effect non-zero?", not "is it worth shipping?".

**Next observation.** The absolute lift and its interval on the decision metric (0.05%–0.35% is the interval for the lift itself); guardrail metrics — revenue per user, support contacts, refunds, page latency; and whether the effect persists after the novelty period.

**Fix.** Pre-register a minimum detectable effect that is worth the engineering cost. Ship only if the lower bound of the interval clears that threshold and guardrails are neutral or better. Otherwise keep the control and record the result.

### C3

**Cause.** Overdispersion. Poisson requires variance = mean; here the variance-to-mean ratio is 126/30 = **4.2**. Requests arrive in bursts, so a Poisson model underestimates the tail badly. The mean can be right while the distribution is wrong.

**Next observation.** Plot counts over time and the index of dispersion across hours; check for burst clusters, retries, and deploy-time spikes. Compare the observed 95th percentile with the Poisson 95th percentile.

**Fix.** Use a negative binomial (or an empirical/bursty arrival model) for capacity and timeout calculations, provision to the measured p95/p99 rather than λ, and add rate limiting or queueing analysis for bursts. Re-check dispersion after the fix.

### C4

**Cause.** Perfect collinearity: `requests_per_second = requests_per_minute / 60`, so the two columns are linearly dependent. XᵀX is singular (or numerically near-singular); the coefficients are not identified. The fit can trade +8,400 on one feature against −504,000 on the other and still predict well — 8,400/504,000 = 1/60, exactly the redundancy. Large cancelling coefficients are a symptom, not a discovery.

**Next observation.** The determinant or condition number of XᵀX, the standard errors of the coefficients (enormous), and the correlation between columns (≈ 1.0). Refit with each feature alone and compare predictions.

**Fix.** Drop one of the redundant features; if both are conceptually needed, combine them into one rate feature. For near-collinearity that cannot be removed, use ridge regression and report that coefficients are shrunken and not individually interpretable.

### C5

**Cause.** The loss surface is a long, narrow valley: curvature along the 0–100,000 feature is enormous, along the 0–1 feature tiny. A single learning rate of 0.5 exceeds the stability limit 2/L for the steep direction, so each step overshoots, the loss grows, and the parameters oscillate to 10¹⁹.

**Next observation.** Per-feature gradient magnitudes and the condition number of XᵀX; a plot of loss per epoch (it rises instead of falling). Confirm by checking the largest eigenvalue of the Hessian ≈ 2·λmax(XᵀX)/n.

**Fix.** Standardise features (zero mean, unit variance) so curvatures are comparable; reduce the learning rate below 2/L; optionally use an adaptive optimiser or momentum. Verify with a decreasing loss curve and a gradient norm near zero.

---

## Section D — Proof and design

### D1(a)

Partition A ∪ B into three disjoint pieces:

- A ∩ Bᶜ (in A only)
- A ∩ B (in both)
- Aᶜ ∩ B (in B only)

These are disjoint and their union is A ∪ B, so

P(A ∪ B) = P(A ∩ Bᶜ) + P(A ∩ B) + P(Aᶜ ∩ B).

Now A = (A ∩ Bᶜ) ∪ (A ∩ B), disjoint, so P(A ∩ Bᶜ) = P(A) − P(A ∩ B). Similarly P(Aᶜ ∩ B) = P(B) − P(A ∩ B). Substituting:

P(A ∪ B) = [P(A) − P(A ∩ B)] + P(A ∩ B) + [P(B) − P(A ∩ B)]
= P(A) + P(B) − P(A ∩ B). ∎

### D1(b)

Let μ = E[X]. By definition of variance,

Var(X) = E[(X − μ)²]
= E[X² − 2μX + μ²]
= E[X²] − 2μE[X] + μ²   (linearity of expectation; μ is a constant)
= E[X²] − 2μ·μ + μ²
= E[X²] − μ². ∎

### D2

SSE(β₀, β₁) = Σ(yᵢ − β₀ − β₁xᵢ)².

Differentiate with respect to β₀ and set to zero:

−2Σ(yᵢ − β₀ − β₁xᵢ) = 0
⇒ nβ₀ + β₁Σxᵢ = Σyᵢ
⇒ β₀ = ȳ − β₁x̄.

Substitute β₀ into SSE and differentiate with respect to β₁:

−2Σxᵢ(yᵢ − ȳ + β₁x̄ − β₁xᵢ) = 0.

Using Σ(yᵢ − ȳ) = 0 and Σxᵢ(xᵢ − x̄) = Σ(xᵢ − x̄)²:

Σ(xᵢ − x̄)(yᵢ − ȳ) − β₁Σ(xᵢ − x̄)² = 0
⇒ β₁ = Σ(xᵢ − x̄)(yᵢ − ȳ) / Σ(xᵢ − x̄)². ∎

Assumptions used: the relationship is linear in the parameters, and the errors have mean zero (equivalently, the model is correctly specified so the normal equations identify the best linear fit). For inference you additionally need independent errors and constant variance, but the algebra above does not. If x has no variance the denominator is zero: all points lie on a vertical line, no unique slope exists, and the only sensible fit is the horizontal line at ȳ.

### D3

Baseline p = 0.04, target 0.044, so δ = 0.004.

n ≈ 16 · p(1 − p)/δ² = 16 · 0.04 · 0.96 / 0.000016
= 16 · 0.0384 / 0.000016
= 0.6144 / 0.000016
= **38,400 per arm**.

**Primary metric.** Conversion rate (purchase completed / eligible session), defined before the test.
**Guardrail.** Revenue per session (or refund rate and page latency) — a lift in conversion caused by hiding shipping costs is not a win.
**Stopping rule.** Fix the sample size and the analysis date in advance; analyse once, at 38,400 per arm, using a two-proportion test and a 95% interval on the absolute lift. Ship only if the lower bound clears the agreed practical threshold and guardrails do not degrade.
**Why no peeking.** Repeated looks inflate the false-positive rate: with enough checks, noise will cross the significance line eventually. If early stopping is genuinely needed, pre-register an alpha-spending plan or use a sequential test.
