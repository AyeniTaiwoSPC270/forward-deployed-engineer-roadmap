# Marking guide — E40

100 marks · pass 70. Section A 25, B 25, C 25, D 25.

## Bands

| Band | Mark | Descriptor |
|---|---|---|
| Distinction | 85–100 | Correct arithmetic, stated assumptions, and the "so what" for a client. Diagnoses name the failing assumption, not just the symptom. |
| Merit | 70–84 | Mostly correct; one computational slip that does not change the conclusion, or one diagnosis missing its next observation. |
| Pass | 55–69 | Method visible but errors propagate; definitions roughly right; fixes generic ("use a better model"). |
| Fail | below 55 | Formula quoted without applying it; confusion between accuracy and precision; no interval interpretation. |

## Section A

- **A1** 2 marks for the definitions, 2 for the rule, 1 for why the intersection is subtracted. Deduct if they write P(A) + P(B) with no condition.
- **A2** 2 for the base-rate reasoning in words, 3 for the computation to 0.155. A correct method with 0.9 as the answer scores 2 — that is the error being tested.
- **A3** 2 for degrees of freedom / mean estimated from data, 1 for unbiasedness, 2 for the consequence (intervals too narrow). "Because n − 1 is the formula" scores 0.
- **A4** 2 for the correct frequentist statement, 2 for a genuinely incorrect alternative, 1 for why. The common wrong answer is "95% probability the true mean is in this interval".
- **A5** 2 for when cosine wins, 2 for what it hides, 1 for a concrete example. Accept "magnitude is signal" phrasing.
- **A6** 3 for the eigenvector definition (direction unchanged, only scaled), 2 for the PCA reason (variance along covariance eigenvectors).

## Section B

Award method marks even when arithmetic slips; carry the error through consistently and penalise once.

- **B1** 2 for the pmf value 0.2581, 1 each for mean 3, variance 2.25, sd 1.5. Missing C(12,3) caps at 2.
- **B2** 1 for P(0) = 0.0183, 2 for P(1) = 0.0733, 1 for the complement giving 0.9084. Deduct 1 if they compute P(≥2) by summing to 12 but make an arithmetic error.
- **B3** 1 for SE 1.6, 2 for the interval (38.86, 45.14), 2 for the halving explanation with the 1/√n reason. No reason, 1 mark.
- **B4** 2 for the interval (0.699, 0.972), 2 for the impossibility above 1 in the textbook interval, 1 for Wilson's better edge behaviour. Accept (0.70, 0.97).
- **B5** 1 for det = 1, 2 for the inverse, 2 for the solution [1, 2], 1 for verification. Wrong inverse with correct method earns 2.

## Section C

Each case is 5: 2 cause, 1 next observation, 2 fix. A generic fix ("monitor better") earns at most 1.

- **C1** Must identify class imbalance and give precision ≈ 15.5% (or the 98 false alarms out of 116 flags). Naming precision without the number: 1.
- **C2** Must separate statistical from practical significance. A fix that only says "run longer" misses the point; the issue is the decision threshold, not the sample size. Guardrail metric named: +1.
- **C3** Must compute the dispersion ratio 4.2 and name overdispersion. "Variance is high" without the Poisson mean=variance assumption: 1. Fix must change the model or the provisioning target (negative binomial, p95/p99), not just "add servers".
- **C4** Must identify the exact redundancy (per-second = per-minute/60) or perfect collinearity. "Multicollinearity" alone without the evidence (condition number, huge SEs) earns 2. Fix: drop/combine, or ridge with the caveat.
- **C5** Must name feature scale / curvature and the stability limit. Fix must include standardisation and a smaller rate; adaptive optimiser is a bonus, not a substitute.

## Section D

- **D1(a)** 5: partition into three disjoint pieces (2), express A and B as disjoint unions (2), substitute and conclude (1). A Venn-diagram-only argument with no algebra caps at 3.
- **D1(b)** 5: expand the square (1), linearity of expectation (2), substitute E[X] = μ and simplify (2).
- **D2** 8: β₀ from ∂/∂β₀ (2), substitution (2), derivative and solving for β₁ (2), assumptions (1), zero-variance case (1). A memorised formula with no derivation scores 2.
- **D3** 7: sample size 38,400 with arithmetic (3), primary and guardrail metric (1), stopping/reporting rule (2), peeking explanation (1). Accept 38,000–39,000 with the formula shown. Using δ = 0.044 instead of 0.004 is a conceptual error: cap at 3.

## Oral defence (separate 15%)

Pick one: derive the least-squares slope; derive the variance identity; explain why the Wilson interval exists; explain what the bootstrap assumes. Five minutes, no notes, whiteboard allowed. Full marks require a correct derivation and one answer to "where does this break?".

## Academic integrity

The exam is closed book. A candidate who reproduces a memorised answer without being able to derive it orally is capped at 60 for the course. Lab code may be discussed, but the submitted module must be typed by the candidate and defensible line by line.
