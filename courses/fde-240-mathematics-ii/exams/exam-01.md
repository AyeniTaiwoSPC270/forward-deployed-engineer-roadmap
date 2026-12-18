# FDE-240 — Mathematics II

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. A is short answers, B is computation, C is diagnosis from evidence, D is proof and design. No computer, no notes. A basic calculator is allowed; show the arithmetic.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Define sample space and event. State the addition rule for two events and explain, in one sentence, why the intersection is subtracted.

**A2.** A fraud model flags 90% of fraud and 10% of legitimate transactions. Fraud is 2% of traffic. A transaction is flagged. Without calculating the exact posterior, explain why it is probably legitimate — then compute it.

**A3.** Why does sample variance divide by n − 1 rather than n? Give the one-line reason and state what goes wrong when you divide by n.

**A4.** A 95% confidence interval for mean checkout time is (38.9 s, 45.1 s). Write the correct interpretation in one sentence and one common incorrect interpretation, and say why the incorrect one is wrong.

**A5.** You have two document embeddings. Explain when cosine similarity is a better choice than Euclidean distance, and give one case where cosine similarity hides a difference that matters.

**A6.** What is an eigenvector of a matrix, in plain language? Give one reason PCA is built on eigenvectors rather than on the original axes.

---

## Section B — Computation (25 marks)

Show your working. Answers to four decimal places unless stated.

**B1.** (5 marks) A checkout has a 25% failure rate per attempt, independently. In 12 attempts, compute P(exactly 3 failures), the mean, the variance, and the standard deviation of the number of failures.

**B2.** (4 marks) Requests arrive as a Poisson process at 4 per hour. Compute P(0 requests in an hour) and P(at least 2 requests in an hour).

**B3.** (5 marks) A sample of 25 sessions has mean 42 s and sample standard deviation 8 s. Compute the standard error and the 95% normal-theory confidence interval for the mean. Then state what happens to the interval width if the sample were 100 sessions with the same standard deviation.

**B4.** (5 marks) A test passes 18 of 20 runs. Compute the 95% Wilson interval. State one reason this interval is preferable to p̂ ± 1.96·√(p̂(1−p̂)/n) here.

**B5.** (6 marks) For `A = [[2, 1], [5, 3]]` and `b = [4, 11]`: compute det(A), A⁻¹, and the solution of Ax = b. Verify the solution by substitution.

---

## Section C — Diagnosis (25 marks)

For each case state the most likely cause, the next observation you would make, and the fix. Marks are for reasoning, not vocabulary.

**C1.** (5 marks) A dashboard reports a fraud model at "90% accuracy" and the team wants to ship it. Fraud is 2% of traffic. The model flags 90% of fraud and 10% of legitimate transactions. A product manager says 90% is an A. What number should be on the dashboard instead, and what does it turn out to be?

**C2.** (5 marks) An A/B test on button colour reports a 0.2% lift in conversion with a 95% interval of (0.05%, 0.35%), from 4 million users. The team wants a full rollout. Diagnose what is and is not established, name the next observation, and state the decision rule you would use.

**C3.** (5 marks) A service models requests per minute as Poisson with λ = 30. Over 60 minutes the observed counts have mean 30 and variance 126. The on-call engineer says "the mean is right, so the model is fine". Diagnose the problem and its operational consequence, and name the fix.

**C4.** (5 marks) A regression on two features — `requests_per_minute` and `requests_per_second` — produces coefficients of +8,400 and −504,000 with a good R². A reviewer calls it "a great model". Diagnose what happened, what evidence in the fitting step would have shown it, and the fix.

**C5.** (5 marks) Gradient descent on unstandardized features (one feature ranges 0–1, another 0–100,000) with learning rate 0.5 diverges: the loss after five steps is about 1×10¹⁹. Diagnose why, name the first observation you would make, and give two fixes.

---

## Section D — Proof and design (25 marks)

**D1.** (10 marks) For events A and B in a sample space:
(a) Prove P(A ∪ B) = P(A) + P(B) − P(A ∩ B) by partitioning A ∪ B into disjoint pieces.
(b) For a discrete random variable with mean μ, prove Var(X) = E[X²] − μ².

**D2.** (8 marks) For data (xᵢ, yᵢ), derive the least-squares slope

  β₁ = Σ(xᵢ − x̄)(yᵢ − ȳ) / Σ(xᵢ − x̄)²

by minimising SSE(β₀, β₁) = Σ(yᵢ − β₀ − β₁xᵢ)². State the two assumptions you used, and say what the fitted line does when x has no variance.

**D3.** (7 marks) You are asked to test whether a checkout change raises conversion from a 4.0% baseline. The team wants to detect a rise to 4.4%. Using the planning approximation n ≈ 16·p(1−p)/δ² per arm, compute the sample size per arm, name the metric and one guardrail metric, and state the stopping rule and how you will report the result. One sentence on why "peek at the dashboard daily and stop when significant" is not allowed.

---

*End of paper. Total 100 marks. Pass 70.*
